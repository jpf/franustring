#!/usr/bin/env python3
"""Test harness for franustring implementations.

Given a command that takes an integer N and prints the franustring of
length N to stdout, validates the output against the franustring spec
across a battery of N values.
"""

from __future__ import annotations

import os
import subprocess
import sys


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


def parse_argv(argv: list[str]) -> str:
    """Return the example directory named after `--`-free argv.

    argv is the full sys.argv (argv[0] is the script name). Expects
    exactly one argument: a directory containing a Makefile with a
    `run` target. Raises UsageError otherwise.
    """
    args = argv[1:]
    if len(args) != 1:
        raise UsageError("expected exactly one directory argument")
    directory = args[0]
    if not os.path.isdir(directory):
        raise UsageError(f"not a directory: {directory}")
    if not os.path.isfile(os.path.join(directory, "Makefile")):
        raise UsageError(f"no Makefile in {directory}")
    return directory


def build_cases() -> list[int]:
    """Return the deterministic list of n-values to test, no duplicates.

    Boundary list first, then the 0..SWEEP_MAX sweep with any value
    already in the boundary list filtered out.
    """
    boundary_set = set(BOUNDARY_CASES)
    sweep = [n for n in range(SWEEP_MAX + 1) if n not in boundary_set]
    return list(BOUNDARY_CASES) + sweep


def run_case(directory: str, n: int) -> tuple[str, int, str]:
    """Invoke `make -s -C <directory> run N=<n>`.

    Returns (stdout, exit_code, stderr). Stdin is closed. The `-s` flag
    suppresses make's recipe echo so stdout is exactly the program's
    output. Exactly one trailing newline is stripped from stdout if
    present; stderr is returned verbatim.
    """
    result = subprocess.run(
        ["make", "-s", "-C", directory, "run", f"N={n}"],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
    )
    stdout = result.stdout
    if stdout.endswith("\n"):
        stdout = stdout[:-1]
    return stdout, result.returncode, result.stderr


USAGE = "usage: test-all.py <dir>\n"


def main(argv: list[str]) -> int:
    """Run all cases against the example in argv's directory.

    Returns the process exit code.
    """
    try:
        directory = parse_argv(argv)
    except UsageError as e:
        sys.stderr.write(f"{USAGE}error: {e}\n")
        return 2

    cases = build_cases()
    for n in cases:
        stdout, exit_code, stderr = run_case(directory, n)
        failure = _check(stdout, exit_code, stderr, n)
        if failure is not None:
            sys.stdout.write(f"{directory}: FAIL\n")
            _print_failure(n, stdout, exit_code, stderr, failure)
            return 1

    boundary_count = len(BOUNDARY_CASES)
    sys.stdout.write(
        f"{directory}: PASS  {len(cases)} cases  "
        f"(boundary: {boundary_count}, sweep: 0..{SWEEP_MAX})\n"
    )
    return 0


def _check(stdout: str, exit_code: int, stderr: str,
           n: int) -> str | None:
    """Return None if the case passed, else a short reason. Internal."""
    if exit_code != 0:
        return f"exit {exit_code}"
    return validate(stdout, n)


def _print_failure(n: int, stdout: str, exit_code: int,
                   stderr: str, reason: str) -> None:
    """Print the diff for a single failed case. Branches per spec.

    `reason` is the message already computed by _check, so validate is
    not run a second time.
    """
    expected = reference(n)
    sys.stdout.write(f"n={n}\n")

    if exit_code != 0:
        sys.stdout.write(f"expected: {expected!r}\n")
        # Collapse stderr to a single line for readability.
        err_line = stderr.replace("\n", " ").strip()
        sys.stdout.write(f"error:    exit {exit_code}, stderr: {err_line}\n")
        return

    if len(stdout) != n:
        sys.stdout.write(
            f"expected: {expected!r}  (length {len(expected)})\n"
        )
        sys.stdout.write(
            f"got:      {stdout!r}  (length {len(stdout)})\n"
        )
        return

    # Structural failure: length matches but content is wrong.
    sys.stdout.write(f"reason:   {reason}\n")
    sys.stdout.write(f"expected: {expected!r}\n")
    sys.stdout.write(f"got:      {stdout!r}\n")


if __name__ == "__main__":
    sys.exit(main(sys.argv))
