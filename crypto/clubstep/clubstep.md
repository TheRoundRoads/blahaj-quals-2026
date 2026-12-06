# Clubstep
This challenge has to do with discrete log problem.

The script keeps a database of 

There are 4 functions provided:

Club:
- `(g^x, g^y)` --> `g^(xy)`
- Requires at least one of `g^x` or `g^y` in `db`
- Uses database `db` to calculate `g^(xy)`
- If both `x` and `y` are known, adds database entry for `g^(xy)`

Step:
- `(g^x)` --> `(g^(x^-1))`
- Requires `g^x` in `db`
- Computes the modular inverse of `x`
- Computes the public key of that `(g^(x^-1))`
- Adds it to the database

Clubstep:
- `(g^z, g^x, g^y)` --> `None`
- Requires both `g^x` and `g^y` in `db`
- Requires `g^z == g^(x+y) % p`
- Adds database entry for `g^z`

Flag:
- Input: `x`
- Check if `pow(g, x, p) == h`

