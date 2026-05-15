#!/usr/bin/env python3
"""Test harness for franustring implementations.

Given a command that takes an integer N and prints the franustring of
length N to stdout, validates the output against the franustring spec
across a battery of N values.
"""

from __future__ import annotations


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
