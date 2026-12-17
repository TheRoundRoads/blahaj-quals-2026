# Solution
## Overview
|Difficulty|Solves|
|-|-|
|Easy|15|

Concepts:
- LCG
- ElGamal encryption

chall.py:
```python
from Crypto.Util.number import getStrongPrime, getRandomInteger, bytes_to_long, long_to_bytes
from random import choice

class EL:
    def __init__(self):
        self.a = 123456789
        self.b = getRandomInteger(512)
        self.g, self.q = 2, getStrongPrime(512)
        self.x, self.y = getRandomInteger(512), getRandomInteger(512)
        self.h = pow(self.g, self.x, self.q)
        self.dict = {}
    
    def _next(self):
        self.y = (self.a * self.y + self.b) % (self.q-1)

    def pub(self):
        return (self.q, self.g, self.h)
    
    def encrypt(self, m):
        self._next()
        q, g, h = self.pub()
        c1 = pow(g, self.y, q)
        c2 = m * pow(h, self.y, q) % q
        self.dict[c2] = m
        return (c1, c2)
    
    def decrypt(self, ct):
        c1, c2 = ct
        if c2 in self.dict:
            return self.dict[c2]
        q, g, _ = self.pub()
        self._next()
        if pow(g, self.y, q) != c1:
            return 297733869394
        s = pow(c1, self.x, q)
        m = c2 * pow(s, -1, q) % q
        return m
    
    def get_ephemeral_key(self):
        q, g, h = self.pub()
        self.y = getRandomInteger(10)
        y1 = pow(g, self.y, q)
        y2 = pow(h, self.y, q)
        return (self.y, y1, y2)

MESSAGES = (
    b"The song Electroman Adventures was created by Waterflame",
    b"Did you know this level is the only one to have its difficulty raised? It used to be Harder, then it became an Insane!",
    b"This might be a hot take but Electroman Adventures 2 is a cooler song",
    b"icantbelievewarriwroteanXXXXXXXchallandnameditelectromanadventuresjustbecausetheysharedthesamefirsttwoletters",
    b"oh hey! This uses a dictionary. Like Clubstep! You should try it out :]"
)
MENU = "===================\n1: Encrypt message\n2: Decrypt message\n3: Get Ephemeral Key\n===================\n>> "
def main():
    AdventureCryptosystem = EL()
    while True:
        c = int(input(MENU))
        if c == 1:
            m = bytes_to_long(choice(MESSAGES))
            c1, c2 = AdventureCryptosystem.encrypt(m)
            print(f"{c1 = }")
            print(f"{c2 = }")
        elif c == 2:
            c1 = int(input("c1: "))
            c2 = int(input("c2: "))
            m = long_to_bytes(AdventureCryptosystem.decrypt((c1, c2)))
            print("Message:", m.decode())
            if m == b"Hi can I has flag":
                print("Of course! Here's the flag:", open('flag.txt', 'r').read())
        elif c == 3:
            keys = AdventureCryptosystem.get_ephemeral_key()
            print("Ephemeral key =", keys)
            for _ in range(100000):
                AdventureCryptosystem._next()
        else:
            break

if __name__ == "__main__":
    main()
```

## Solution
For this challenge we have an encryption and decryption oracle. The goal is to send an encrypted message that decrypts to `b"Hi can I has flag"`.

Looking at the `_next` function, looks like LCG:
```python
    def _next(self):
        self.y = (self.a * self.y + self.b) % (self.q-1)
```
But this is just to generate the state.

The main "hard" problem looks like DLP.

Suppose Alice has keys `x, g^x`, Bob has keys `y, g^y`

Encrypt:
```
h = g^x \bmod q \\ 
c_1 = g^y \bmod q \\
c_2 = mh^y = mg^{xy} \bmod q
```

For the encryption function:
1. Update the Bob's private key using LCG
2. Compute Bob's public key `c1`
3. Bob encrypts `m` by multiplying with shared secret `pow(g, x*y,q)`

Decrypt:
```math
s = c_1^x = g^{xy} \bmod q \\ 
m = c_2s^{-1} \bmod q
```

1. Bob sends public key `g^y` and ciphertext `c2`
2. Alice computes shared secret `c1^y = g^xy`
3. Alice decrypts message using multiplicative inverse of shared secret

There is one additional function `get_ephemeral_key`, which gives us the value of `y` (Bob's private key), Bob's public key, and the shared secret.

We can retrieve $q$ using $y$ and $c_1$:
```math
c_1 = 2^k \bmod q \\ 
2^y - c_1 = kq
```

Then just need to factor $kq$ to get q (assuming $k \neq 0$).

Looking at the decrypt function again, even if we have `y`, we will still fail, because we don't have `b`. So we need some way to retrieve `b` also.

After much analysis, I realised it's probably not possible to get `b`, because `b` will always be stuck in the exponent of any expression, reducing it to DLP (which is infeasible).

But we don't actually need to retrieve the value of `b`, we just need `g^b`.
1. Send encrypt once to get $c_1=g^y, c_2=g^{xy}$
2. Send encrypt again to get $c_{11}=g^{ay+b} = g^b(c_1)^a, c_{22}=m \cdot s$
3. Obtain $g^b=c_{11}((c_1)^a)^{-1}$

Using $g^b$ and the previous $c_1$, we will always be able to generate the next $c_1$:
```math
c_i = (g^b) \times (c_{i-1}) ^ a
```

Next we need to generate the correct $c_2$. We can directly multiply the shared secret with our chosen plaintext.

Using the `decrypt` function, we can retrieve the original message used. Then calculate the shared secret $s = c_2m^{-1} \bmod q$

Then, rerun the ephemeral keys program again until we get an identical value of $y$. This is needed to get back to the same state, and then multiply $c_2=sm_0$, where $m_0$ is our target message `Hi can I has flag`.

For some reason the message received from the server is different from the hardcoded ones, but I guess it doesn't matter.

Flag: `bctf{i5+th1s_br34k1nG-f0rw4rd_Secr3cy??}`

Solve script:
```python

from pwn import *
from sage.all import *
from Crypto.Util.number import getStrongPrime, getRandomInteger, bytes_to_long, long_to_bytes

# context.log_level = "debug"

sla = lambda a, b: io.sendlineafter(a, b)
sa = lambda a, b: io.sendafter(a, b)
sl = lambda a: io.sendline(a)
s = lambda a: io.send(a)
rl = lambda: io.recvline()
ru = lambda a: io.recvuntil(a)
rn = lambda a: io.recvn(a)
uu32 = lambda data: u32(data.ljust(4, b'\x00'))
uu64 = lambda data: u64(data.ljust(8, b'\x00'))

LOCAL = False

MESSAGES = (
    b"The song Electroman Adventures was created by Waterflame",
    b"Did you know this level is the only one to have its difficulty raised? It used to be Harder, then it became an Insane!",
    b"This might be a hot take but Electroman Adventures 2 is a cooler song",
    b"icantbelievewarriwroteanXXXXXXXchallandnameditelectromanadventuresjustbecausetheysharedthesamefirsttwoletters",
    b"oh hey! This uses a dictionary. Like Clubstep! You should try it out :]"
)

def send_encrypt():
    sla(b">>", b"1")
    c1 = int(rl().decode().split("= ")[1])
    c2 = int(rl().decode().split("= ")[1])
    return c1, c2

def send_decrypt(c1, c2):
    sla(b">>", b"2")
    sla(b":", str(c1).encode())
    sla(b":", str(c2).encode())
    ru(b"Message: ")
    return rl().strip(b"\n")

def get_key():
    sla(b">>", b"3")
    y, y1, y2 = eval(rl().decode().split("= ")[1])
    return y, y1, y2

def send_target(shared_secret, q, c1):
    global io
    target = b"Hi can I has flag"
    m0 = bytes_to_long(target)
    final_c2 = (shared_secret*m0) % q

    send_decrypt(c1, final_c2)

    io.interactive()
    exit()

def solve():
    global io
    if not LOCAL:
        io = remote("challs.ctf.blahaj.sg", 5014)
        # settle pow
        print(io.recv().decode())

        sl(input("Enter solution: ").encode())
        sla(b"team token:", b"Qm4G9lJoDbOsXvlLJ7xK70JhAH63MKaOBEh4-AAMDkcrm0VQu4cTCZ4ZPqBc7zRGjsfkHnb-wQE_xyS8VRoSeNwBrGJRmG9pPdOiFAXpUoQNoXiVUmvbkl62vARc")

    else:
        io = process(["python3", "chall.py"])

    MAX_BIT_LENGTH = 50

    a = 123456789
    tries = 0
    while True:
        original_y, c1, _ = get_key()
        diff = 2**original_y - c1
        tries += 1
        if tries % 50 == 0:
            print("Tries taken:", tries)
        if diff != 0 and diff.bit_length() < 512 + MAX_BIT_LENGTH:
            break

    print("Obtained diff:", diff)
    factors = ZZ(diff).factor()
    print(factors)
    q = factors[-1][0]
    # exit()

    assert is_prime(q)
    print(f"{q=}")


    # get g^b
    c1, c2 = send_encrypt()
    c11, c22 = send_encrypt()

    gb = (c11*pow(pow(c1, a, q), -1, q)) % q

    # get message
    message = send_decrypt(c11, c22)
    if message not in MESSAGES:  # for some reason its different
        print("Received message:", message)
    m = bytes_to_long(message)
    shared_secret = (c22*pow(m, -1, q)) % q

    memo = {}
    memo[original_y] = shared_secret

    # send key until get same y 
    tries = 0
    while True:
        y, y1, y2 = get_key()
        c1, c2 = send_encrypt()
        if y in memo:
            shared_secret = memo[y]
            c11 = (gb*pow(c1, a, q))% q
            send_target(shared_secret, q, c11)
            break

        c11, c22 = send_encrypt()

        # gb = (c11*pow(pow(c1, a, q), -1, q)) % q

        # get message
        message = send_decrypt(c11, c22)
        if message not in MESSAGES:  # for some reason its different
            print("Received message:", message)
        m = bytes_to_long(message)
        shared_secret = (c22*pow(m, -1, q)) % q

        memo[y] = shared_secret
        tries += 1
        if tries % 50 == 0:
            print("Tries taken:", tries)

if __name__ == "__main__":
    while True:
        try:
            solve()
        except EOFError:
            continue
```