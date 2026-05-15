import sys


def franustring(n: int) -> str:
    s = ""
    while len(s) < n:
        p = len(s) + 1
        s += f"({p + 1})" if (p + 1) % 10 == 0 else str(p % 10)
    return s[:n]


if __name__ == "__main__":
    print(franustring(int(sys.argv[1])))
