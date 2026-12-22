"""Generate one vector per cycle, including the expected registered output."""
from random import Random

MASK = (1 << 32) - 1
rng = Random(0xA132)
pending = 0
count = 0
hits = [0] * 8
shifts = set()


def cycle(op, a, b, rst=0):
    global pending, count
    expected = 0 if rst else pending
    print(f"{rst:x}{op:x}{a:08x}{b:08x}{expected:08x}")
    count += 1
    if rst:
        pending = 0
        return
    hits[op] += 1
    if op == 5:
        shifts.add(b % 32)
    alu = [a+b, a-b, a & b, a | b, a ^ b, a * (2 ** (b % 32)), 0, 0]
    pending = alu[op] & MASK


cycle(0, 0, 0, rst=1)
cycle(0, MASK, 1)
cycle(1, 0, 1)
cycle(0, 0x7fffffff, 1)
cycle(1, 0x80000000, 1)
cycle(2, 0xaaaaaaaa, 0x55555555)
cycle(3, 0xaaaaaaaa, 0x55555555)
cycle(4, 0x80000001, 1)
cycle(5, 1, 31)
cycle(6, MASK, MASK)
cycle(7, 1, 2)
cycle(0, 15, 3)
cycle(1, 5, 2, rst=1)  # discard 18 and ignore the current subtraction
cycle(0, 2, 3)
for n in range(32):
    cycle(5, 0x813579bd, 0xffffffe0 | n)
corners = [0, 1, 0x7fffffff, 0x80000000, MASK, 0xaaaaaaaa, 0x55555555]
for op in range(8):
    for a in corners:
        for b in corners:
            cycle(op, a, b)
for _ in range(10000):
    cycle(rng.randrange(8), rng.getrandbits(32), rng.getrandbits(32))
cycle(7, 0, 0)  # drain the last randomized result
assert all(hits) and len(shifts) == 32
with open("build/count.vh", "w") as f:
    f.write(f"localparam integer N = {count};\n")
