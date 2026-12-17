# Poltergeist
## Overview
|Difficulty|Solves|
|-|-|
|Easy|48|

Concepts:
- Elliptic Curve
- Simultaneous equations

chall.py:
```python
# Ghost Curve:
# y^2 = x^3 + ??? x + ?? (mod p)
p = 2**512 - 569        # prime modulus

# Some points on this phantom/ghost curve are
# F = (1, y) where y^2 == FLAG in big endian
# P = (1337, 5677354430001392676838406772558437678773424545357995372914951027122497370439260354690690999318230638537508735025082103403124090783605419426131561485423875)
# Q = (133713371337, 5951210342571451265496903119671241226505399674579450372388509293377891513365238105521564901694899853454267126019224271938139557678568202189664334461607088)
```

## Solution
We have an elliptic curve challenge and 2 points `(x1,y1)`, `(x2,y2)` with the 2 unknown parameters of the curve. 

We can try to solve for `a` and `b`.

Solve script:
```python
p = 2**512 - 569        # prime modulus
x_1 = 1337
y_1 = 5677354430001392676838406772558437678773424545357995372914951027122497370439260354690690999318230638537508735025082103403124090783605419426131561485423875
x_2 = 133713371337
y_2 = 5951210342571451265496903119671241226505399674579450372388509293377891513365238105521564901694899853454267126019224271938139557678568202189664334461607088


a = (((y_1^2-x_1^3) - (y_2^2-x_2^3)) * pow(x_1-x_2, -1, p)) % p

b = (y_1^2-x_1^3 - x_1*a) % p

# evaluate y
flag = 1 + a + b

from Crypto.Util.number import long_to_bytes
print(long_to_bytes(flag))
```

We get the flag: `bctf{ev3n-1nvis1bl3_ph4nt0ms_c4n_be-f0und...with-Orbs}`


Math:

```math
x_1a + b = y_1^2-x_1^3
```

```math
x_2a + b = y_2^2-x_2^3
```

```math
(x_1-x_2)a = (y_1^2-x_1^3) - (y_2^2-x_2^3)
```

```math
a = ((y_1^2-x_1^3) - (y_2^2-x_2^3)) * (x_1-x_2)^{-1} \bmod p
```

```math
b = y_1^2-x_1^3 - x_1a \bmod p
```