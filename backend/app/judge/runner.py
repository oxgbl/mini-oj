def normalize_output(s: str) -> str:
    """Strip trailing whitespace from each line and trailing blank lines."""
    lines = s.split("\n")
    lines = [line.rstrip() for line in lines]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def compare_output(actual: str, expected: str) -> bool:
    return normalize_output(actual) == normalize_output(expected)
