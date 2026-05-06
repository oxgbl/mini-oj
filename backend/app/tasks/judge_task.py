import asyncio
import json
from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.tasks import celery_app
from app.database import async_session
from app.models.submission import Submission, SubmissionStatus
from app.models.problem import Problem
from app.models.testcase import TestCase
from app.models.user_problem_status import UserProblemStatus
from app.judge.sandbox import Sandbox
from app.judge.runner import compare_output
from app.core.redis import redis_client


TEST_CASE_CACHE_TTL = 3600


async def get_test_cases(db: AsyncSession, problem_id: int) -> list[dict]:
    cache_key = f"tc:{problem_id}"
    cached = await redis_client.get(cache_key)
    if cached:
        return json.loads(cached)

    result = await db.execute(
        select(TestCase).where(TestCase.problem_id == problem_id).order_by(TestCase.sort_order)
    )
    test_cases = [
        {"id": tc.id, "input": tc.input_data, "expected": tc.expected_output, "score": tc.score}
        for tc in result.scalars().all()
    ]

    await redis_client.setex(cache_key, TEST_CASE_CACHE_TTL, json.dumps(test_cases))
    return test_cases


async def publish_status(submission_id: str, data: dict):
    channel = f"ws:submission:{submission_id}"
    await redis_client.publish(channel, json.dumps(data))


async def update_submission_status(db: AsyncSession, submission_id: str, status: str, **kwargs):
    values = {"status": status, **kwargs}
    await db.execute(
        update(Submission).where(Submission.id == submission_id).values(**values)
    )
    await db.commit()


async def update_problem_stats(db: AsyncSession, problem_id: int, accepted: bool):
    if accepted:
        await db.execute(
            update(Problem)
            .where(Problem.id == problem_id)
            .values(
                total_accepted=Problem.total_accepted + 1,
                total_submitted=Problem.total_submitted + 1,
            )
        )
    else:
        await db.execute(
            update(Problem)
            .where(Problem.id == problem_id)
            .values(total_submitted=Problem.total_submitted + 1)
        )
    await db.commit()


async def update_user_problem_status(db: AsyncSession, user_id, problem_id: int, submission_id, accepted: bool):
    result = await db.execute(
        select(UserProblemStatus).where(
            UserProblemStatus.user_id == user_id,
            UserProblemStatus.problem_id == problem_id,
        )
    )
    ups = result.scalar_one_or_none()

    if ups is None:
        ups = UserProblemStatus(
            user_id=user_id,
            problem_id=problem_id,
            status="solved" if accepted else "attempted",
            best_submission_id=submission_id if accepted else None,
            attempts=1,
        )
        db.add(ups)
    else:
        ups.attempts += 1
        if accepted and ups.status != "solved":
            ups.status = "solved"
            ups.best_submission_id = submission_id

    await db.commit()


async def judge_async(submission_id: str):
    async with async_session() as db:
        # Get submission
        result = await db.execute(select(Submission).where(Submission.id == submission_id))
        submission = result.scalar_one_or_none()
        if not submission:
            return

        problem_id = submission.problem_id
        user_id = submission.user_id

        # Get problem
        prob_result = await db.execute(select(Problem).where(Problem.id == problem_id))
        problem = prob_result.scalar_one_or_none()
        if not problem:
            await update_submission_status(db, submission_id, SubmissionStatus.INTERNAL_ERROR.value,
                                           error_message="Problem not found")
            return

        # Update status to compiling
        await update_submission_status(db, submission_id, SubmissionStatus.COMPILING.value)
        await publish_status(submission_id, {
            "type": "status_update",
            "submission_id": str(submission_id),
            "status": "compiling",
        })

        # Get test cases
        test_cases = await get_test_cases(db, problem_id)
        if not test_cases:
            await update_submission_status(db, submission_id, SubmissionStatus.INTERNAL_ERROR.value,
                                           error_message="No test cases found")
            return

        # Create sandbox
        sandbox = Sandbox()
        try:
            sandbox.start()

            # Compile
            ok, compile_output = sandbox.compile(submission.language, submission.source_code)
            if not ok:
                await update_submission_status(
                    db, submission_id, SubmissionStatus.COMPILE_ERROR.value,
                    compile_output=compile_output,
                    judged_at=datetime.now(timezone.utc),
                )
                await publish_status(submission_id, {
                    "type": "judged",
                    "submission_id": str(submission_id),
                    "status": "compile_error",
                })
                await update_problem_stats(db, problem_id, accepted=False)
                return

            # Run test cases
            passed = 0
            total = len(test_cases)
            max_time_ms = 0
            max_memory_kb = 0
            first_error = None

            time_limit_sec = problem.time_limit_ms / 1000.0
            mem_limit_kb = problem.memory_limit_mb * 1024

            for i, tc in enumerate(test_cases):
                await update_submission_status(db, submission_id, SubmissionStatus.RUNNING.value)
                await publish_status(submission_id, {
                    "type": "status_update",
                    "submission_id": str(submission_id),
                    "status": "running",
                    "test_cases_passed": passed,
                    "test_cases_total": total,
                })

                result = sandbox.run_testcase(tc["input"], time_limit_sec, mem_limit_kb)
                max_time_ms = max(max_time_ms, result.time_ms)
                max_memory_kb = max(max_memory_kb, result.memory_kb)

                if result.exit_code == 124:
                    status = SubmissionStatus.TIME_LIMIT_EXCEEDED.value
                    first_error = first_error or f"TLE on test case {i + 1}"
                    break
                elif result.exit_code == 137:
                    status = SubmissionStatus.MEMORY_LIMIT_EXCEEDED.value
                    first_error = first_error or f"MLE on test case {i + 1}"
                    break
                elif result.exit_code != 0:
                    status = SubmissionStatus.RUNTIME_ERROR.value
                    first_error = first_error or f"RE on test case {i + 1}: {result.stderr}"
                    break

                if not compare_output(result.stdout, tc["expected"]):
                    status = SubmissionStatus.WRONG_ANSWER.value
                    first_error = first_error or f"WA on test case {i + 1}"
                    break

                passed += 1
            else:
                status = SubmissionStatus.ACCEPTED.value

            # Calculate score
            total_score = sum(tc["score"] for tc in test_cases)
            earned_score = sum(tc["score"] for tc in test_cases[:passed]) if passed > 0 else 0

            await update_submission_status(
                db, submission_id, status,
                exec_time_ms=max_time_ms,
                memory_used_kb=max_memory_kb,
                test_cases_passed=passed,
                test_cases_total=total,
                score=earned_score,
                error_message=first_error,
                judged_at=datetime.now(timezone.utc),
            )

            accepted = status == SubmissionStatus.ACCEPTED.value
            await update_problem_stats(db, problem_id, accepted)
            await update_user_problem_status(db, user_id, problem_id, submission_id, accepted)

            await publish_status(submission_id, {
                "type": "judged",
                "submission_id": str(submission_id),
                "status": status,
                "test_cases_passed": passed,
                "test_cases_total": total,
                "exec_time_ms": max_time_ms,
                "memory_used_kb": max_memory_kb,
                "score": earned_score,
            })

        except Exception as e:
            await update_submission_status(
                db, submission_id, SubmissionStatus.INTERNAL_ERROR.value,
                error_message=str(e),
                judged_at=datetime.now(timezone.utc),
            )
            await publish_status(submission_id, {
                "type": "judged",
                "submission_id": str(submission_id),
                "status": "internal_error",
                "error_message": str(e),
            })
        finally:
            sandbox.cleanup()


@celery_app.task(name="app.tasks.judge_task.judge_submission", bind=True, max_retries=2)
def judge_submission(self, submission_id: str):
    try:
        asyncio.run(judge_async(submission_id))
    except Exception as exc:
        try:
            self.retry(exc=exc, countdown=10)
        except self.MaxRetriesExceededError:
            asyncio.run(_mark_internal_error(submission_id, str(exc)))


async def _mark_internal_error(submission_id: str, error: str):
    async with async_session() as db:
        await update_submission_status(
            db, submission_id, SubmissionStatus.INTERNAL_ERROR.value,
            error_message=error,
            judged_at=datetime.now(timezone.utc),
        )
