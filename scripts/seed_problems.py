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
    ("数组", "array"),
    ("字符串", "string"),
    ("哈希表", "hash-table"),
    ("动态规划", "dp"),
    ("数学", "math"),
    ("排序", "sorting"),
    ("二分查找", "binary-search"),
    ("双指针", "two-pointers"),
    ("栈", "stack"),
    ("链表", "linked-list"),
]

SAMPLE_PROBLEMS = [
    {
        "slug": "two-sum",
        "title": "1. 两数之和",
        "difficulty": 1,
        "description": "给定一个整数数组 `nums` 和一个整数目标值 `target`，请你在该数组中找出和为目标值 `target` 的那两个整数，并返回它们的数组下标。\n\n你可以假设每种输入只会对应一个答案，并且同一个元素不能重复使用。\n\n**示例 1：**\n```\n输入：nums = [2,7,11,15], target = 9\n输出：[0,1]\n```\n\n**约束：**\n- 2 <= nums.length <= 10^4\n- -10^9 <= nums[i] <= 10^9",
        "input_desc": "第一行：n（数组大小）。第二行：n 个整数。第三行：目标值 target。",
        "output_desc": "两个下标，用空格分隔。",
        "sample_input": "4\n2 7 11 15\n9",
        "sample_output": "0 1",
        "hint": "使用哈希表存储已遍历的数字。",
        "tags": ["array", "hash-table"],
        "test_cases": [
            ("4\n2 7 11 15\n9", "0 1"),
            ("3\n3 2 4\n6", "1 2"),
            ("2\n3 3\n6", "0 1"),
        ],
    },
    {
        "slug": "palindrome-number",
        "title": "9. 回文数",
        "difficulty": 1,
        "description": "给定一个整数 `x`，如果 `x` 是回文整数，返回 `true`；否则返回 `false`。\n\n回文数是指正序（从左向右）和倒序（从右向左）读都是一样的整数。\n\n**示例 1：**\n```\n输入：x = 121\n输出：true\n```\n\n**约束：**\n- -2^31 <= x <= 2^31 - 1",
        "input_desc": "一个整数 x。",
        "output_desc": "true 或 false",
        "sample_input": "121",
        "sample_output": "true",
        "hint": "负数不是回文数。",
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
        "title": "20. 有效的括号",
        "difficulty": 1,
        "description": "给定一个只包括 `(`, `)`, `{`, `}`, `[`, `]` 的字符串 `s`，判断字符串是否有效。\n\n有效字符串需满足：\n1. 左括号必须用相同类型的右括号闭合。\n2. 左括号必须以正确的顺序闭合。\n\n**示例：**\n```\n输入：s = \"()[]{}\"\n输出：true\n```\n\n**约束：**\n- 1 <= s.length <= 10^4",
        "input_desc": "一个括号字符串。",
        "output_desc": "true 或 false",
        "sample_input": "()[]{}",
        "sample_output": "true",
        "hint": "使用栈来解决。",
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
        "title": "509. 斐波那契数",
        "difficulty": 1,
        "description": "斐波那契数列由 0 和 1 开始，之后的斐波那契数就是由之前的两数相加而得出。\n\n```\nF(0) = 0, F(1) = 1\nF(n) = F(n - 1) + F(n - 2), 其中 n > 1\n```\n\n给定 `n`，计算 F(n)。\n\n**示例：**\n```\n输入：n = 4\n输出：3\n```\n\n**约束：**\n- 0 <= n <= 30",
        "input_desc": "一个整数 n。",
        "output_desc": "第 n 个斐波那契数。",
        "sample_input": "4",
        "sample_output": "3",
        "hint": "可以尝试递归和迭代两种方式。",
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
        "title": "A + B 问题",
        "difficulty": 1,
        "description": "给定两个整数 A 和 B，输出 A + B。\n\n**示例：**\n```\n输入：1 2\n输出：3\n```\n\n**约束：**\n- -1000 <= A, B <= 1000",
        "input_desc": "两个整数，用空格分隔。",
        "output_desc": "A 与 B 的和。",
        "sample_input": "1 2",
        "sample_output": "3",
        "hint": "最简单的题目，用来测试环境。",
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
