from pydantic import BaseModel


class TagResponse(BaseModel):
    id: int
    name: str
    slug: str

    model_config = {"from_attributes": True}


class TestCaseResponse(BaseModel):
    id: int
    input_data: str
    expected_output: str
    is_sample: bool
    sort_order: int
    score: int

    model_config = {"from_attributes": True}


class TestCaseCreate(BaseModel):
    input_data: str
    expected_output: str
    is_sample: bool = False
    sort_order: int = 0
    score: int = 10


class ProblemCreate(BaseModel):
    title: str
    slug: str
    description: str
    input_desc: str
    output_desc: str
    sample_input: str
    sample_output: str
    hint: str | None = None
    difficulty: int
    time_limit_ms: int = 1000
    memory_limit_mb: int = 256
    is_published: bool = False
    tag_ids: list[int] = []


class ProblemUpdate(BaseModel):
    title: str | None = None
    slug: str | None = None
    description: str | None = None
    input_desc: str | None = None
    output_desc: str | None = None
    sample_input: str | None = None
    sample_output: str | None = None
    hint: str | None = None
    difficulty: int | None = None
    time_limit_ms: int | None = None
    memory_limit_mb: int | None = None
    is_published: bool | None = None
    tag_ids: list[int] | None = None


class ProblemListItem(BaseModel):
    id: int
    slug: str
    title: str
    difficulty: int
    total_accepted: int
    total_submitted: int
    tags: list[TagResponse]
    is_published: bool

    model_config = {"from_attributes": True}


class ProblemDetail(BaseModel):
    id: int
    slug: str
    title: str
    description: str
    input_desc: str
    output_desc: str
    sample_input: str
    sample_output: str
    hint: str | None
    difficulty: int
    time_limit_ms: int
    memory_limit_mb: int
    total_accepted: int
    total_submitted: int
    tags: list[TagResponse]
    is_published: bool

    model_config = {"from_attributes": True}


class TagCreate(BaseModel):
    name: str
    slug: str
