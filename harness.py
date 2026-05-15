#!/usr/bin/env python3
"""Test harness for franustring implementations.

Given a command that takes an integer N and prints the franustring of
length N to stdout, validates the output against the franustring spec
across a battery of N values.
"""

from __future__ import annotations

import subprocess


def reference(n: int) -> str:
    """Return the spec-correct franustring of length n.

    Used only to render the expected: line on failure. The
    authoritative correctness check is validate().
    """
    if n < 0:
        raise ValueError(f"n must be non-negative, got {n}")
    chars: list[str] = []
    p = 1
    while p <= n:
        if (p + 1) % 10 == 0:
            # Milestone marker begins at p (= N - 1 for milestone N = p + 1).
            marker = f"({p + 1})"
            for c in marker:
                if p > n:
                    break
                chars.append(c)
                p += 1
        else:
            chars.append(str(p % 10))
            p += 1
    return "".join(chars)


def validate(output: str, n: int) -> str | None:
    """Return None if output is the franustring of length n, else a reason.

    Walks output left-to-right tracking the 1-indexed position p of
    the next expected character. At each step decides whether p is
    inside a milestone marker or at a normal digit position, and
    compares the actual character against the expected one.
    """
    if len(output) != n:
        return f"length mismatch: expected {n}, got {len(output)}"

    p = 1
    i = 0
    while i < n:
        if (p + 1) % 10 == 0:
            # Marker for milestone N = p + 1 starts here.
            marker = f"({p + 1})"
            for c in marker:
                if i >= n:
                    return None  # truncated marker; rest of spec satisfied
                if output[i] != c:
                    return (f"position {p}: expected {c!r}, "
                            f"got {output[i]!r} (inside marker {marker!r})")
                i += 1
                p += 1
        else:
            expected = str(p % 10)
            if output[i] != expected:
                return (f"position {p}: expected {expected!r}, "
                        f"got {output[i]!r}")
            i += 1
            p += 1
    return None


BOUNDARY_CASES: list[int] = [
    0, 1, 2, 5, 9, 10, 11, 19, 20, 21,
    99, 100, 101, 999, 1000,
]
SWEEP_MAX: int = 200


class UsageError(Exception):
    """Raised when argv does not match the expected harness CLI."""


def parse_argv(argv: list[str]) -> list[str]:
    """Return the command-and-args list following `--`.

    argv is the full sys.argv (argv[0] is the script name).
    Raises UsageError if `--` is missing or nothing follows it.
    """
    if "--" not in argv[1:]:
        raise UsageError("missing '--' separator")
    sep = argv.index("--", 1)
    cmd = argv[sep + 1:]
    if not cmd:
        raise UsageError("no command after '--'")
    return cmd


def build_cases() -> list[int]:
    """Return the deterministic list of n-values to test, no duplicates.

    Boundary list first, then the 0..SWEEP_MAX sweep with any value
    already in the boundary list filtered out.
    """
    boundary_set = set(BOUNDARY_CASES)
    sweep = [n for n in range(SWEEP_MAX + 1) if n not in boundary_set]
    return list(BOUNDARY_CASES) + sweep


def run_case(cmd: list[str], n: int) -> tuple[str, int, str]:
    """Invoke `cmd + [str(n)]` and return (stdout, exit_code, stderr).

    Stdin is closed. Stdout has exactly one trailing newline stripped
    if present. Stderr is returned verbatim.
    """
    result = subprocess.run(
        cmd + [str(n)],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
    )
    stdout = result.stdout
    if stdout.endswith("\n"):
        stdout = stdout[:-1]
    return stdout, result.returncode, result.stderr
