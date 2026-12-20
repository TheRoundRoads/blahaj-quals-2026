
from sage.all import *
from pwn import *
import random

context.log_level = "info"

sla = lambda a, b: io.sendlineafter(a, b)
rl = lambda: io.recvline()
ru = lambda a: io.recvuntil(a)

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
    sla(token, str(gx).encode())
    ru(b"Response:")
    return int(rl().decode())

def ClubStep(z, x, y):
    sla(token, b"3")
    sla(token, f"{z},{x},{y}".encode())
    ru(b"Response:")
    return int(rl().decode())

def Flag(x):
    sla(token, b"4")
    sla(token, str(x).encode())
    ru(b"Response:")
    return rl().decode().strip()


g = int(rl().decode().split("=")[1])
q = int(rl().decode().split("=")[1])
h = int(rl().decode().split("=")[1])

# ============================================================
# Part 1: Recover E(a) and E(b)
# ============================================================

# Encoded arithmetic:
# E(v) = g^v mod p
#
# Club(E(a), E(b))     = E(ab)
# ClubStep(E(a+b), ...) = E(a+b)

def enc_add(a, b):
    z = a * b % p
    assert ClubStep(z, a, b) == 1
    return z

def enc_const(n):
    """Return E(n), constructing n using repeated addition."""
    n = int(n) % q

    result = 1  # E(0)
    base = g    # E(1)

    while n:
        if n & 1:
            result = enc_add(result, base)

        n >>= 1
        if n:
            base = enc_add(base, base)

    return result


# Construct E(-1), rather than using Step(g).
minus_one = enc_const(q - 1)

# E(x^2)
x2 = Club(h, h)

# E(x^2 + 1)
x2_plus_1 = enc_add(x2, g)

# E(x^2 - 1)
x2_minus_1 = enc_add(x2, minus_one)

# E(1 / (x^2 + 1))
denom_inv = Step(x2_plus_1)

# E(a) = E((x^2 - 1) / (x^2 + 1))
a_encoded = Club(x2_minus_1, denom_inv)

# E(2)
two = enc_add(g, g)

# E(2x)
two_x = Club(h, two)

# E(b) = E(2x / (x^2 + 1))
b_encoded = Club(two_x, denom_inv)

info(f"[+] a_encoded = {a_encoded}")
info(f"[+] b_encoded = {b_encoded}")


# ============================================================
# Part 2: Construct F_(q^2) and a generator of norm-one group
# ============================================================

R = PolynomialRing(GF(q), "T")
T = R.gen()

F = GF(q**2, name="i", modulus=T**2 + 1)
i = F.gen()

N = q + 1

# Find an element of exact order N.
while True:
    z = F.random_element()
    if z == 0:
        continue

    u = z**(q - 1)

    if u**N != 1:
        continue

    if all(u**(N // int(r)) != 1 for r, e in factor(N)):
        break

info(f"[+] Generator found: {u}")
info(f"[+] Factorisation of N: {factor(N)}")


def get_coeffs(element):
    """Return the two coefficients of element = a + bi."""
    poly = element.polynomial()
    return int(poly[0]), int(poly[1])


# ============================================================
# Part 3: Arithmetic over encoded coefficients
# ============================================================

# An encoded field element (a + bi) is represented as:
# (E(a), E(b))

NEG_ONE = minus_one


def enc_mul(a, b):
    """E(a) * E(b) = E(ab)."""
    return Club(a, b)


def enc_neg(a):
    """E(a) -> E(-a)."""
    return enc_mul(a, NEG_ONE)


def enc_sub(a, b):
    """E(a) - E(b) = E(a-b)."""
    return enc_add(a, enc_neg(b))


def field_mul(x, y):
    """
    Multiply two encoded elements:

    x = (E(a), E(b))
    y = (E(c), E(d))

    Result = (E(ac-bd), E(ad+bc))
    """
    a, b = x
    c, d = y

    ac = enc_mul(a, c)
    bd = enc_mul(b, d)
    ad = enc_mul(a, d)
    bc = enc_mul(b, c)

    real = enc_sub(ac, bd)
    imag = enc_add(ad, bc)

    return (real, imag)


def field_pow(base, exponent):
    """Exponentiation using repeated squaring."""
    result = (g, 1)  # E(1) + E(0)i

    exponent = int(exponent)
    assert exponent >= 0

    while exponent:
        if exponent & 1:
            result = field_mul(result, base)

        exponent >>= 1

        if exponent:
            base = field_mul(base, base)

    return result


def encode_field(element):
    """
    Convert an ordinary Sage field element into
    its encoded coefficient representation.
    """
    a, b = get_coeffs(element)
    return (enc_const(a), enc_const(b))


def matches(encoded, element):
    """Compare an encoded element with a normal Sage element."""
    a, b = get_coeffs(element)

    return (
        encoded[0] == pow(g, a, p)
        and encoded[1] == pow(g, b, p)
    )


# ============================================================
# Part 4: Pohlig-Hellman
# ============================================================

def pohlig_hellman(generator, target, order):
    """
    Solve target = generator^k.

    Both generator and target belong to the norm-one
    subgroup of F_(q^2)^*, whose order is 'order'.

    target is represented using encoded coefficients.
    generator is an ordinary Sage field element.
    """

    residues = []
    moduli = []

    for r, e in factor(order):
        r = int(r)
        e = int(e)

        info(f"[*] Solving modulo {r}^{e}")

        # Element of order r.
        gamma = generator**(order // r)

        # Residual initially equals target.
        # After each digit, remove its contribution.
        residual = target

        k_part = 0

        for j in range(e):

            # target_j = (target * generator^(-k_part))
            #            ^ (order / r^(j+1))
            #
            # Its discrete log base gamma is the
            # next base-r digit of k.

            exponent = order // (r**(j + 1))

            target_j = field_pow(residual, exponent)

            # Solve gamma^digit = target_j.
            candidate = generator**0
            digit = None

            for d in range(r):
                if matches(target_j, candidate):
                    digit = d
                    break

                candidate *= gamma

            if digit is None:
                raise ValueError(
                    f"Could not find digit modulo {r}"
                )

            info(f"    digit k_{j} = {digit}")

            k_part += digit * (r**j)

            # Remove this digit:
            # residual <- residual * generator^(-digit*r^j)

            if digit != 0:
                correction = generator**(
                    -(digit * (r**j))
                )

                correction_encoded = encode_field(correction)

                residual = field_mul(
                    residual,
                    correction_encoded
                )

        residues.append(k_part)
        moduli.append(r**e)

        info(f"    k mod {r**e} = {k_part}")

    # Combine all prime-power residues.
    k = int(crt(residues, moduli))

    return k


# Construct the encoded generator u.
u_encoded = encode_field(u)

# The target w = a + bi is already represented by
# its encoded coefficients.
w_encoded = (a_encoded, b_encoded)

k = pohlig_hellman(u, w_encoded, N)

info(f"[+] Recovered k = {k}")


# ============================================================
# Part 5: Recover a, b and calculate x
# ============================================================

# Now that k is known, reconstruct w normally in Sage.
w = u**k

a, b = get_coeffs(w)

info(f"[+] Recovered a = {a}")
info(f"[+] Recovered b = {b}")

# x = b / (1-a) mod q
x = int(GF(q)(b) / (1 - GF(q)(a)))

info(f"[+] Recovered x = {x}")

# Verify against the original encoded coefficients.
assert pow(g, a, p) == a_encoded
assert pow(g, b, p) == b_encoded

# Submit the recovered x.
flag = Flag(x)
success(f"[+] Flag: {flag}")

io.close()
