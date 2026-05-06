"""Seed script to populate the database with sample problems and test cases.

Run with: python -m scripts.seed_problems
"""

import asyncio
from sqlalchemy import select
from app.database import engine, async_session, Base
from app.models.user import User
from app.models.problem import Problem
from app.models.tag import Tag, problem_tags
from app.models.testcase import TestCase
from app.core.security import hash_password


SAMPLE_TAGS = [
    ("Array", "array"),
    ("String", "string"),
    ("Hash Table", "hash-table"),
    ("Dynamic Programming", "dp"),
    ("Math", "math"),
    ("Sorting", "sorting"),
    ("Binary Search", "binary-search"),
    ("Two Pointers", "two-pointers"),
    ("Stack", "stack"),
    ("Linked List", "linked-list"),
]

SAMPLE_PROBLEMS = [
    {
        "slug": "two-sum",
        "title": "1. Two Sum",
        "difficulty": 1,
        "description": """Given an array of integers `nums` and an integer `target`, return indices of the two numbers such that they add up to `target`.

You may assume that each input would have **exactly one solution**, and you may not use the same element twice.

You can return the answer in any order.

**Example 1:**
```
Input: nums = [2,7,11,15], target = 9
Output: [0,1]
Explanation: Because nums[0] + nums[1] == 9, we return [0, 1].
```

**Example 2:**
```
Input: nums = [3,2,4], target = 6
Output: [1,2]
```

**Constraints:**
- 2 <= nums.length <= 10^4
- -10^9 <= nums[i] <= 10^9
- -10^9 <= target <= 10^9""",
        "input_desc": "First line: array of integers. Second line: target integer.",
        "output_desc": "Two indices separated by space.",
        "sample_input": "4\n2 7 11 15\n9",
        "sample_output": "0 1",
        "hint": "Use a hash map to store seen numbers.",
        "tags": ["array", "hash-table"],
        "test_cases": [
            ("4\n2 7 11 15\n9", "0 1"),
            ("3\n3 2 4\n6", "1 2"),
            ("2\n3 3\n6", "0 1"),
            ("5\n1 5 3 7 2\n9", "1 3"),
        ],
    },
    {
        "slug": "reverse-integer",
        "title": "7. Reverse Integer",
        "difficulty": 2,
        "description": """Given a signed 32-bit integer `x`, return `x` with its digits reversed. If reversing `x` causes the value to go outside the signed 32-bit integer range [-2^31, 2^31 - 1], then return 0.

**Example 1:**
```
Input: x = 123
Output: 321
```

**Example 2:**
```
Input: x = -123
Output: -321
```

**Constraints:**
- -2^31 <= x <= 2^31 - 1""",
        "input_desc": "A single integer x.",
        "output_desc": "The reversed integer.",
        "sample_input": "123",
        "sample_output": "321",
        "hint": "Be careful about integer overflow.",
        "tags": ["math"],
        "test_cases": [
            ("123", "321"),
            ("-123", "-321"),
            ("120", "21"),
            ("0", "0"),
            ("1534236469", "0"),
        ],
    },
    {
        "slug": "palindrome-number",
        "title": "9. Palindrome Number",
        "difficulty": 1,
        "description": """Given an integer `x`, return `true` if `x` is a palindrome, and `false` otherwise.

**Example 1:**
```
Input: x = 121
Output: true
```

**Example 2:**
```
Input: x = -121
Output: false
```

**Constraints:**
- -2^31 <= x <= 2^31 - 1""",
        "input_desc": "A single integer x.",
        "output_desc": "true or false",
        "sample_input": "121",
        "sample_output": "true",
        "hint": "Negative numbers are not palindromes.",
        "tags": ["math"],
        "test_cases": [
            ("121", "true"),
            ("-121", "false"),
            ("10", "false"),
            ("0", "true"),
            ("12321", "true"),
        ],
    },
    {
        "slug": "valid-parentheses",
        "title": "20. Valid Parentheses",
        "difficulty": 1,
        "description": """Given a string `s` containing just the characters '(', ')', '{', '}', '[' and ']', determine if the input string is valid.

An input string is valid if:
1. Open brackets must be closed by the same type of brackets.
2. Open brackets must be closed in the correct order.
3. Every close bracket has a corresponding open bracket of the same type.

**Example 1:**
```
Input: s = "()"
Output: true
```

**Example 2:**
```
Input: s = "()[]{}"
Output: true
```

**Example 3:**
```
Input: s = "(]"
Output: false
```

**Constraints:**
- 1 <= s.length <= 10^4
- s consists of parentheses only '()[]{}'""",
        "input_desc": "A string of parentheses.",
        "output_desc": "true or false",
        "sample_input": "()",
        "sample_output": "true",
        "hint": "Use a stack.",
        "tags": ["string", "stack"],
        "test_cases": [
            ("()", "true"),
            ("()[]{}", "true"),
            ("(]", "false"),
            ("([)]", "false"),
            ("{[]}", "true"),
            ("", "true"),
            (")", "false"),
        ],
    },
    {
        "slug": "fibonacci-number",
        "title": "509. Fibonacci Number",
        "difficulty": 1,
        "description": """The Fibonacci numbers, commonly denoted F(n), form a sequence called the Fibonacci sequence, such that each number is the sum of the two preceding ones, starting from 0 and 1.

```
F(0) = 0, F(1) = 1
F(n) = F(n - 1) + F(n - 2), for n > 1
```

Given `n`, calculate F(n).

**Example:**
```
Input: n = 4
Output: 3
Explanation: F(4) = F(3) + F(2) = 2 + 1 = 3
```

**Constraints:**
- 0 <= n <= 30""",
        "input_desc": "A single integer n.",
        "output_desc": "The nth Fibonacci number.",
        "sample_input": "4",
        "sample_output": "3",
        "hint": "Try both recursive and iterative approaches.",
        "tags": ["dp", "math"],
        "test_cases": [
            ("0", "0"),
            ("1", "1"),
            ("2", "1"),
            ("4", "3"),
            ("10", "55"),
            ("30", "832040"),
        ],
    },
]


async def seed():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as db:
        # Create admin user
        existing = await db.execute(select(User).where(User.username == "admin"))
        if not existing.scalar_one_or_none():
            admin = User(
                username="admin",
                email="admin@minioj.com",
                hashed_password=hash_password("admin123"),
                role="admin",
            )
            db.add(admin)
            await db.flush()
        else:
            admin = (await db.execute(select(User).where(User.username == "admin"))).scalar_one()

        # Create tags
        tag_map = {}
        for name, slug in SAMPLE_TAGS:
            existing = await db.execute(select(Tag).where(Tag.slug == slug))
            tag = existing.scalar_one_or_none()
            if not tag:
                tag = Tag(name=name, slug=slug)
                db.add(tag)
                await db.flush()
            tag_map[slug] = tag

        # Create problems
        for prob_data in SAMPLE_PROBLEMS:
            existing = await db.execute(select(Problem).where(Problem.slug == prob_data["slug"]))
            if existing.scalar_one_or_none():
                continue

            problem = Problem(
                slug=prob_data["slug"],
                title=prob_data["title"],
                description=prob_data["description"],
                input_desc=prob_data["input_desc"],
                output_desc=prob_data["output_desc"],
                sample_input=prob_data["sample_input"],
                sample_output=prob_data["sample_output"],
                hint=prob_data.get("hint"),
                difficulty=prob_data["difficulty"],
                is_published=True,
                author_id=admin.id,
            )

            for tag_slug in prob_data["tags"]:
                if tag_slug in tag_map:
                    problem.tags.append(tag_map[tag_slug])

            db.add(problem)
            await db.flush()

            for i, (inp, out) in enumerate(prob_data["test_cases"]):
                tc = TestCase(
                    problem_id=problem.id,
                    input_data=inp,
                    expected_output=out,
                    is_sample=(i == 0),
                    sort_order=i,
                    score=10,
                )
                db.add(tc)

        await db.commit()
        print("Seed data created successfully!")


if __name__ == "__main__":
    asyncio.run(seed())
