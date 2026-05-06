from fastapi import APIRouter

from app.api import auth, problems, submissions, tags, leaderboard

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(problems.router, prefix="/problems", tags=["problems"])
api_router.include_router(submissions.router, prefix="/submissions", tags=["submissions"])
api_router.include_router(tags.router, prefix="/tags", tags=["tags"])
api_router.include_router(leaderboard.router, prefix="/leaderboard", tags=["leaderboard"])
