from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from os import urandom

PREFIX = b'HEREISYOURPASSWORD: '
message = b'?????????????????????????'
key = urandom(16)
iv = b'IV' * 6

pt = pad(iv + PREFIX + message, 16)
cipher1 = AES.new(key, AES.MODE_CTR, nonce=iv)
cipher2 = AES.new(key, AES.MODE_GCM, nonce=iv)
ct1 = cipher1.encrypt(pt)
ct2, tag = cipher2.encrypt_and_digest(pt)

print("ct1:", ct1.hex())
print("ct2:", ct2.hex())
print("tag:", tag.hex())
"""
ct1: aea456996ef24c4b05d47b4f4fde98394f2e54246871ceea09883b8abefbb4ad5046e8fa6b3aac486e5c8e1838cacfd88ff8f443f41c046654a9e3e2be172fac
ct2: 4977c2991019d1726d5ef41848c0a9a98fec9a62e307196644fdb3aaeb54128b9c25c23b761f90dd47d79e8cd0e701443c68fdc80f733f02289b9ad75fda7aa4
tag: 141ba2a0dfa3a66c73e0cb83ae2842a5
"""
