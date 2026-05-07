from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session
from app.models.submission import Submission, SubmissionStatus
from app.models.problem import Problem
from app.models.testcase import TestCase
from app.models.user_problem_status import UserProblemStatus
from app.judge.sandbox import Sandbox
from app.judge.runner import compare_output


async def judge_submission(db: AsyncSession, submission_id: str):
    """Synchronous judge: compile, run all test cases, update DB."""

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
        submission.status = SubmissionStatus.INTERNAL_ERROR.value
        submission.error_message = "Problem not found"
        return

    # Get test cases
    tc_result = await db.execute(
        select(TestCase).where(TestCase.problem_id == problem_id).order_by(TestCase.sort_order)
    )
    test_cases = list(tc_result.scalars().all())
    if not test_cases:
        submission.status = SubmissionStatus.INTERNAL_ERROR.value
        submission.error_message = "No test cases found"
        return

    # Update status to compiling
    submission.status = SubmissionStatus.COMPILING.value
    await db.flush()

    # Create sandbox and compile
    sandbox = Sandbox()
    try:
        ok, compile_output = sandbox.compile(submission.language, submission.source_code)
        if not ok:
            submission.status = SubmissionStatus.COMPILE_ERROR.value
            submission.compile_output = compile_output
            submission.judged_at = datetime.now(timezone.utc).isoformat()
            submission.test_cases_total = len(test_cases)
            await _update_problem_stats(db, problem_id, accepted=False)
            return

        # Run test cases
        passed = 0
        total = len(test_cases)
        max_time_ms = 0
        first_error = None

        time_limit_sec = problem.time_limit_ms / 1000.0
        mem_limit_mb = problem.memory_limit_mb

        submission.status = SubmissionStatus.RUNNING.value
        await db.flush()

        for i, tc in enumerate(test_cases):
            result = sandbox.run_testcase(tc.input_data, time_limit_sec, mem_limit_mb)
            max_time_ms = max(max_time_ms, result.time_ms)

            if result.exit_code == 124:
                submission.status = SubmissionStatus.TIME_LIMIT_EXCEEDED.value
                first_error = f"TLE on test case {i + 1}"
                break
            elif result.exit_code != 0:
                submission.status = SubmissionStatus.RUNTIME_ERROR.value
                first_error = f"RE on test case {i + 1}: {result.stderr}"
                break

            if not compare_output(result.stdout, tc.expected_output):
                submission.status = SubmissionStatus.WRONG_ANSWER.value
                first_error = f"WA on test case {i + 1}"
                break

            passed += 1
        else:
            submission.status = SubmissionStatus.ACCEPTED.value

        # Calculate score
        earned_score = sum(tc.score for tc in test_cases[:passed]) if passed > 0 else 0

        submission.exec_time_ms = max_time_ms
        submission.test_cases_passed = passed
        submission.test_cases_total = total
        submission.score = earned_score
        submission.error_message = first_error
        submission.judged_at = datetime.now(timezone.utc).isoformat()

        accepted = submission.status == SubmissionStatus.ACCEPTED.value
        await _update_problem_stats(db, problem_id, accepted)
        await _update_user_problem_status(db, user_id, problem_id, submission_id, accepted)

    except Exception as e:
        submission.status = SubmissionStatus.INTERNAL_ERROR.value
        submission.error_message = str(e)
        submission.judged_at = datetime.now(timezone.utc).isoformat()
    finally:
        sandbox.cleanup()


async def _update_problem_stats(db: AsyncSession, problem_id: int, accepted: bool):
    result = await db.execute(select(Problem).where(Problem.id == problem_id))
    problem = result.scalar_one_or_none()
    if problem:
        problem.total_submitted += 1
        if accepted:
            problem.total_accepted += 1


async def _update_user_problem_status(db: AsyncSession, user_id: str, problem_id: int, submission_id: str, accepted: bool):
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
