import sys

n = int(sys.argv[1])
chars = []
p = 1
while p <= n:
    if (p + 1) % 10 == 0:
        for c in f"({p + 1})":
            if p > n:
                break
            chars.append(c)
            p += 1
    else:
        chars.append(str(p % 10))
        p += 1
print("".join(chars))
