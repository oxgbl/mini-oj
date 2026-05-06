from pydantic import BaseModel


class SubmissionCreate(BaseModel):
    problem_id: int
    language: str
    source_code: str


class SubmissionResponse(BaseModel):
    id: str
    problem_id: int
    language: str
    status: str
    compile_output: str | None
    runtime_output: str | None
    exec_time_ms: int | None
    memory_used_kb: int | None
    test_cases_passed: int
    test_cases_total: int
    score: int
    error_message: str | None
    created_at: str
    judged_at: str | None

    model_config = {"from_attributes": True}


class SubmissionListItem(BaseModel):
    id: str
    problem_id: int
    language: str
    status: str
    exec_time_ms: int | None
    memory_used_kb: int | None
    test_cases_passed: int
    test_cases_total: int
    score: int
    created_at: str

    model_config = {"from_attributes": True}
