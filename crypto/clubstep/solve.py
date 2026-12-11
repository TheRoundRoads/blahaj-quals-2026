from sage.all import *
from pwn import *
import random

context.log_level = "debug"

sla = lambda a, b: io.sendlineafter(a, b)
sa = lambda a, b: io.sendafter(a, b)
sl = lambda a: io.sendline(a)
s = lambda a: io.send(a)
rl = lambda: io.recvline()
ru = lambda a: io.recvuntil(a)
rn = lambda a: io.recvn(a)
uu32 = lambda data: u32(data.ljust(4, b'\x00'))
uu64 = lambda data: u64(data.ljust(8, b'\x00'))

io = process(["python", "chall.py"])

token = b">> "
p = 2742667185589301331244683871536024854642012681552310934493888300192000138919535605569698769309689422134512227324606178905935588879414851553575250986064247976567130591774823088343815953382254815147160965490948808212873380564043119792243772436063699003481622942522601660986390173048280705009112264726426804738019

def Club(gx, gy):
    sla(token, b"1")
    sla(token, f"{gx},{gy}".encode())
    ru(b"Response:")
    return int(rl().decode())

def Step(gx):
    sla(token, b"2")
    sla(token, f"{gx}".encode())
    ru(b"Response:")
    return int(rl().decode())

def ClubStep(z, x, y):
    sla(token, b"3")
    sla(token, f"{z},{x},{y}".encode())
    ru(b"Response:")
    return int(rl().decode())

g = int(rl().decode().split("=")[1])
q = int(rl().decode().split("=")[1])
h = int(rl().decode().split("=")[1])

# Part 1: obtain E(a), E(b)
x2 = Club(h, h)
x2_plus_1 = (h*g) % p
_ = ClubStep(x2_plus_1, h, g)

minus_1 = Step(g)
x2_minus_1 = (h*minus_1) % p
_ = ClubStep(x2_minus_1, h, minus_1)

denom_x2_plus_1 = Step(x2_plus_1)
a_encoded = Club(x2_minus_1, denom_x2_plus_1)

two_x = Club(h, pow(g, 2, p))
b_encoded = Club(two_x, denom_x2_plus_1)

info(f"[+] {a_encoded=}")
info(f"[+] {b_encoded=}")

# Part 2: Pohlig-Hellman using generator point
R = PolynomialRing(GF(q), "T")
T = R.gen()

F = GF(q**2, name="i", modulus=T**2 + 1)
i = F.gen()  # i**2 == -1 in F

# get generator
found = False
while not found:
    z = random.randrange(0, q-1)+random.randrange(0, q-1)*i
    u = z**(q-1)

    found = True
    N = q + 1
    for fac, _ in factor(N):
        if u**(N//fac) == 1:
            found = False
            break

print("Found generator:", u)

def get_coeffs(element):
    f = element.polynomial()
    real, img = f[0], f[1]
    return real, img

def square_and_multiply(base_a, base_b, power):
    result = (g, 1)

    while power:
        if power & 1 == 1:
            result = multiply(result, base)
            




def pohlig_hellman(generator, a_encoded, b_encoded, order):
    for fac, exp in factor(order):
        # compute w^(N/r) = (u^(N/r))^x_0, where x_0 = k mod r
        raise_both_powers = order // fac



# Part 3: calculate x from a, b

io.interactive()