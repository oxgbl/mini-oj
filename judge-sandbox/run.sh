#!/bin/bash
set -e

LANG="$1"
TIME_LIMIT="$2"
MEM_LIMIT="$3"

SOURCE_FILE=""
if [ "$LANG" = "c" ]; then
    SOURCE_FILE="/home/judge/solution.c"
    COMPILER="gcc"
    COMPILE_CMD="$COMPILER -O2 -o /home/judge/solution $SOURCE_FILE -lm 2>&1"
else
    SOURCE_FILE="/home/judge/solution.cpp"
    COMPILER="g++"
    COMPILE_CMD="$COMPILER -O2 -std=c++17 -o /home/judge/solution $SOURCE_FILE -lm 2>&1"
fi

COMPILE_OUTPUT=$(eval $COMPILE_CMD 2>&1) || {
    echo "===COMPILE_ERROR==="
    echo "$COMPILE_OUTPUT"
    exit 1
}

ulimit -v $MEM_LIMIT 2>/dev/null
timeout "$TIME_LIMIT" /home/judge/solution
EXIT_CODE=$?

if [ $EXIT_CODE -eq 124 ]; then
    exit 3
elif [ $EXIT_CODE -eq 137 ]; then
    exit 4
elif [ $EXIT_CODE -ne 0 ]; then
    exit 2
fi
