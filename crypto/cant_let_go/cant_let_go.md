Script:
```python
As = [__import__('random').randrange(0, 3489660928) for _ in range(2500)]
ct = [__import__('random').getrandbits(32) ^ int.from_bytes(FLAG[i:i+4]) for i in range(0, len(FLAG),4)]
```

The script generates 2500 random numbers, then uses `len(flag)` more numbers as a xor key to encrypt the flag.

Since python uses PRNG, we need to use something like [randcrack](https://github.com/tna0y/Python-random-module-cracker) to predict the next random numbers that will be generated to get the XOR key.

But for randcrack they expect the inputs to be exactly `random.randrange(0,4294967294)`, whereas the challenge does `random.randrange(0,3489660928)`

https://hackmd.io/@nhatviet/HkpszFqAp