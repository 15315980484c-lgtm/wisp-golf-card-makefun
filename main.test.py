#!/usr/bin/env python3
import os, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import main

def run(code, inp=""):
    r = subprocess.run([sys.executable, "-c", code], input=inp,
                       capture_output=True, text=True, timeout=10)
    assert r.returncode == 0, (code, r.stderr)
    return r.stdout

# Byte counts on the card match the real solution strings.
assert main.HOLES == [(n, len(c.encode())) for n, c in main.SOLUTIONS]
assert main.TOTAL == sum(n for _, n in main.HOLES)
assert len(main.HOLES) == 5

# Solutions actually solve their classic tasks.
sol = dict(main.SOLUTIONS)
fizz = run(sol["FIZZBUZZ"]).splitlines()
assert len(fizz) == 100 and fizz[0] == "1" and fizz[2] == "Fizz"
assert fizz[4] == "Buzz" and fizz[14] == "FizzBuzz" and fizz[99] == "Buzz"
assert run(sol["SUM"], "1 2 3 4\n").strip() == "10"
assert run(sol["PALINDROME"], "racecar\n").strip() == "True"
assert run(sol["PALINDROME"], "hello\n").strip() == "False"
assert run(sol["REVERSE LINES"], "a\nb\nc\n") == "c\nb\na\n"
assert run(sol["RLE"], "aaabbc\n").strip() == "3a2b1c"

# Entry PNG: gate size/dimensions.
with tempfile.TemporaryDirectory() as d:
    out = os.path.join(d, "entry.png")
    subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "main.py"), out],
                   check=True, timeout=60)
    data = open(out, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (1024, 1024), (w, h)
    assert len(data) <= 1024 * 1024, len(data)
    print(f"OK {w}x{h} {len(data)} bytes holes={main.HOLES} total={main.TOTAL}")
