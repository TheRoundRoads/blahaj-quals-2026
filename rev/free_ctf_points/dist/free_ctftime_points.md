# Free ctftime points
Looking at the files there is very little functionality, likely the main functionality is in the .pyc file.

If we try to decompile using pycdc we get this error:
```sh
$ pycdc helper.cpython-312.pyc > helper.py
Unsupported opcode: MAKE_CELL (225)
```

Searching online, we can find [this writeup](https://blog.0wl.sg/docs/y2025/oct/flare-on_chall_6_chain_of_demands_writeup/) saying how to resolve the issue.

Following the instructions, we add the `case` statements in `ASTree.cpp`.

Then the decompilation yields:
```python
import gzip
ct = '64a9e112cb33fc77e...'

dec = lambda k, d: pass# WARNING: Decompyle incomplete

exec(gzip.decompress(dec(b'evilgang', bytes.fromhex(ct))).decode())

```

Likely `dec` is just xor (hopefully), so we can rewrite the script:
```python

import gzip
ct = '64a9e112cb33fc77e...'

dec = lambda k, d: bytes([d[i] ^ k[i%len(k)] for i in range(len(d))])

print(gzip.decompress(dec(b'evilgang', bytes.fromhex(ct))).decode())
```

However we get bad magic error when trying to gzip decompress.

Next we can try using `pycdas` and see if it works:
```
                        2       MAKE_CELL                       0: S
                        4       MAKE_CELL                       1: i
                        6       MAKE_CELL                       2: j
                        8       MAKE_CELL                       4: t
```

I see these variables `S, i, j, t` and also a `range(256)`, so I just guessed its RC4, and it decrypts correctly!
```sh
$ python ./dist/__pycache__/helper.py
...
if check:
    print(f"{GREEN}[!]{RESET} apologies, PWN master... it seems you clearly have the correct flag, {GREEN}{BOLD}{flag}{RESET}")

import sys; sys.exit(1)
```

Get the script:
```python
import time

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
MAGENTA = "\033[95m"
BOLD = "\033[1m"
RESET = "\033[0m"

print(f"{MAGENTA}==========================================================={RESET}")

print(RED + BOLD + """ 888888ba  dP   dP   dP 888888ba   88888888b 888888ba  dP dP 
 88    `8b 88   88   88 88    `8b  88        88    `8b 88 88 
a88aaaa8P' 88  .8P  .8P 88     88 a88aaaa    88     88 88 88 
 88        88  d8'  d8' 88     88  88        88     88 dP dP 
 88        88.d8P8.d8P  88     88  88        88    .8P       
 dP        8888' Y88'   dP     dP  88888888P 8888888P  oo oo """ + RESET)

print(f"{MAGENTA}==========================================================={RESET}")


time.sleep(0.5); print(f"{YELLOW}[!]{RESET} you have been pwned by {RED}{BOLD}EVIL GANG{RESET}.")
time.sleep(0.5); print(f"{YELLOW}[!]{RESET} we are {RED}{BOLD}EVIL GANG{RESET}. we are {RED}{BOLD}LEGION{RESET}.")
time.sleep(0.5); print(f"{YELLOW}[!]{RESET} in order to decrypt your {BOLD}FILES{RESET}... submit the {CYAN}{BOLD}SPECIAL FLAG{RESET}...")
time.sleep(0.5); print(f"{YELLOW}[!]{RESET} which only {GREEN}{BOLD}REAL ELITE HACKERS{RESET} have.")
time.sleep(0.5); flag = input(f"{CYAN}{BOLD}flag > {RESET}").encode()

check = len(flag) == 60

if check:
    consts = b'#&\x00\x19\x14\r5\x1fo\x063W...'
    for i in range(0, len(consts), 3):
        i1, i2, x = consts[i], consts[i+1], consts[i+2]
        if flag[i1] ^ flag[i2] != x:
            check = False

if not check:
    print(f"{RED}{BOLD}[XXXXXXXXXX] Your flag is WRONG. Prepare to get PWNED now!!!!!!!!{RESET}")

if check:
    print(f"{GREEN}[!]{RESET} apologies, PWN master... it seems you clearly have the correct flag, {GREEN}{BOLD}{flag}{RESET}")

import sys; sys.exit(1)

```

Basically it expects length 60 flag, and some XOR conditions. We can pass these constraints into z3.

Solve script:
```python
import string
charset = string.ascii_letters + string.digits + "{_}"

from z3 import *

flag = [BitVec(f"x{i}", 8) for i in range(60)]
solver = Solver()

consts = b'#&\x00\x19\x14\r5\x1fo\x063W\x14...'

for i in range(0, len(consts), 3):
    i1, i2, x = consts[i], consts[i+1], consts[i+2]
    solver.add(flag[i1] ^ flag[i2] == x)

solutions = []

while solver.check() == sat:
    model = solver.model()
    data = bytes([model.eval(flag[i]).as_long() for i in range(60)])
    # print(data)
    
    try:
        s = data.decode()
        if s.startswith("bctf") and all([c in charset for c in s]):
            print("Found solution:", repr(s))
    except UnicodeDecodeError:
        pass

    solver.add(
        Or(*[
            flag[i] != model.eval(flag[i])
            for i in range(16)
        ])
    )

```