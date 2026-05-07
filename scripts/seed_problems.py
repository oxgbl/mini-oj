"""Seed script to populate the database with sample problems and test cases.

Run with: cd backend && python -m scripts.seed_problems
"""

import asyncio
from sqlalchemy import select
from app.database import engine, async_session, Base
from app.models.user import User
from app.models.problem import Problem
from app.models.tag import Tag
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
        "description": "Given an array of integers `nums` and an integer `target`, return indices of the two numbers such that they add up to `target`.\n\nYou may assume that each input would have **exactly one solution**, and you may not use the same element twice.\n\n**Example 1:**\n```\nInput: nums = [2,7,11,15], target = 9\nOutput: [0,1]\n```\n\n**Constraints:**\n- 2 <= nums.length <= 10^4\n- -10^9 <= nums[i] <= 10^9",
        "input_desc": "First line: n (array size). Second line: n integers. Third line: target.",
        "output_desc": "Two indices separated by space.",
        "sample_input": "4\n2 7 11 15\n9",
        "sample_output": "0 1",
        "hint": "Use a hash map to store seen numbers.",
        "tags": ["array", "hash-table"],
        "test_cases": [
            ("4\n2 7 11 15\n9", "0 1"),
            ("3\n3 2 4\n6", "1 2"),
            ("2\n3 3\n6", "0 1"),
        ],
    },
    {
        "slug": "palindrome-number",
        "title": "9. Palindrome Number",
        "difficulty": 1,
        "description": "Given an integer `x`, return `true` if `x` is a palindrome, and `false` otherwise.\n\n**Example 1:**\n```\nInput: x = 121\nOutput: true\n```\n\n**Constraints:**\n- -2^31 <= x <= 2^31 - 1",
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
        ],
    },
    {
        "slug": "valid-parentheses",
        "title": "20. Valid Parentheses",
        "difficulty": 1,
        "description": "Given a string `s` containing just the characters '(', ')', '{', '}', '[' and ']', determine if the input string is valid.\n\nAn input string is valid if:\n1. Open brackets must be closed by the same type of brackets.\n2. Open brackets must be closed in the correct order.\n\n**Example:**\n```\nInput: s = \"()[]{}\"\nOutput: true\n```\n\n**Constraints:**\n- 1 <= s.length <= 10^4",
        "input_desc": "A string of parentheses.",
        "output_desc": "true or false",
        "sample_input": "()[]{}",
        "sample_output": "true",
        "hint": "Use a stack.",
        "tags": ["string", "stack"],
        "test_cases": [
            ("()", "true"),
            ("()[]{}", "true"),
            ("(]", "false"),
            ("([)]", "false"),
            ("{[]}", "true"),
        ],
    },
    {
        "slug": "fibonacci-number",
        "title": "509. Fibonacci Number",
        "difficulty": 1,
        "description": "The Fibonacci numbers form a sequence such that each number is the sum of the two preceding ones, starting from 0 and 1.\n\n```\nF(0) = 0, F(1) = 1\nF(n) = F(n - 1) + F(n - 2), for n > 1\n```\n\nGiven `n`, calculate F(n).\n\n**Example:**\n```\nInput: n = 4\nOutput: 3\n```\n\n**Constraints:**\n- 0 <= n <= 30",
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
        ],
    },
    {
        "slug": "a-plus-b",
        "title": "A + B Problem",
        "difficulty": 1,
        "description": "Given two integers A and B, output A + B.\n\n**Example:**\n```\nInput: 1 2\nOutput: 3\n```\n\n**Constraints:**\n- -1000 <= A, B <= 1000",
        "input_desc": "Two integers separated by space.",
        "output_desc": "The sum of A and B.",
        "sample_input": "1 2",
        "sample_output": "3",
        "hint": "The simplest problem to test your environment.",
        "tags": ["math"],
        "test_cases": [
            ("1 2", "3"),
            ("-1 1", "0"),
            ("100 200", "300"),
            ("0 0", "0"),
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
