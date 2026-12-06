FLAG = b"test_flag123"
print(f'As = {[__import__('random').randrange(0, (1<<31)^(1<<30)^(1<<28)) for _ in range(2500)]}')
print(f'ct = {[__import__('random').getrandbits(32) ^ int.from_bytes(FLAG[i:i+4]) for i in range(0, len(FLAG),4)]}')