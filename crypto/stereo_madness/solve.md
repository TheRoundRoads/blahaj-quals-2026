# Stereo Madness
For this challenge we are given:
```
p + q = hint
pq = n
```

2 equation with 2 unknown so we can solve for p and q

```
q = hint - p
p(hint - p) = n
p**2 - hint*p + n = 0
```

Quadratic equation in p, the 2 roots are p and q

Obtain value of `d`:
```python
import math
from Crypto.Util.number import long_to_bytes
n = 127587017723251981229494511485159277128604571987148598895812076782793975193188301111052180620513449741503399192456572783306483792000463884052480777762091104764515250514706219244146294972595158904703606704340724780535460265561324360011662426521425516215806210011246250575868584339691223761869883413780249790019
c = 9198850416420001911313857024651217094327998161898340837095908377428754771705331557611393533128499873778513403515977520111051725124109607458835785904549147927619995673562049051234410314457477444434911384425730316850999765161640503943969025618874141521150021397347492444965293284549663923319967665480056186807
hint = 22895086277174788474361807783528835214391805541225001258416756338721929681513725496802449119947623548092899413632589466369505176760289236825403573771997676

def square_root(x):
    l, r = 0, x
    while l <= r:
        mid = l + (r - l ) // 2
        if mid**2 == x:
            return mid
        elif mid**2 < x:
            l = mid + 1
        else:
            r = mid - 1
    return r

def quad_solve(a, b, c):
    # r1 = (-b + round(math.sqrt(b**2 - 4*a*c))) // (2*a)
    # r2 = (-b - round(math.sqrt(b**2 - 4*a*c))) // (2*a)
    r1 = (-b + square_root(b**2 - 4*a*c)) // (2*a)
    r2 = (-b - square_root(b**2 - 4*a*c)) // (2*a)
    return r1, r2


a = 1
b = -hint
c = n

p, q = quad_solve(a, b, c)
print(f"{p=}")
print(f"{q=}")

assert p*q == n and p+q == hint

phi = (p-1)*(q-1)


e = 0x10001
d = pow(0x10001, -1, phi)
print(f"{d=}")

assert (e*d) % phi == 1

# print(long_to_bytes(pow(c, d, n)))
```

Not sure why my python script doesn't work but I used dcode to get the flag.

![alt text](image.png)