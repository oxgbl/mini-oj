export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  size: number
  pages: number
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface UserResponse {
  id: string
  username: string
  email: string
  role: string
  avatar_url: string | null
  bio: string | null
}

export interface TagResponse {
  id: number
  name: string
  slug: string
}

export interface ProblemListItem {
  id: number
  slug: string
  title: string
  difficulty: number
  total_accepted: number
  total_submitted: number
  tags: TagResponse[]
  is_published: boolean
}

export interface ProblemDetail {
  id: number
  slug: string
  title: string
  description: string
  input_desc: string
  output_desc: string
  sample_input: string
  sample_output: string
  hint: string | null
  difficulty: number
  time_limit_ms: number
  memory_limit_mb: number
  total_accepted: number
  total_submitted: number
  tags: TagResponse[]
  is_published: boolean
}

export interface SubmissionResponse {
  id: string
  problem_id: number
  language: string
  status: string
  compile_output: string | null
  runtime_output: string | null
  exec_time_ms: number | null
  memory_used_kb: number | null
  test_cases_passed: number
  test_cases_total: number
  score: number
  error_message: string | null
  created_at: string
  judged_at: string | null
}

export interface SubmissionListItem {
  id: string
  problem_id: number
  language: string
  status: string
  exec_time_ms: number | null
  memory_used_kb: number | null
  test_cases_passed: number
  test_cases_total: number
  score: number
  created_at: string
}

export interface LeaderboardEntry {
  rank: number
  user_id: string
  username: string
  avatar_url: string | null
  solved_count: number
}
