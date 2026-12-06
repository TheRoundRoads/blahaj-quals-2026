from Crypto.Util.Padding import unpad
xor = lambda a, b: bytes([a[i]^b[i%len(b)] for i in range(len(a))])
ct1 = "aea456996ef24c4b05d47b4f4fde98394f2e54246871ceea09883b8abefbb4ad5046e8fa6b3aac486e5c8e1838cacfd88ff8f443f41c046654a9e3e2be172fac"
ct2 = "4977c2991019d1726d5ef41848c0a9a98fec9a62e307196644fdb3aaeb54128b9c25c23b761f90dd47d79e8cd0e701443c68fdc80f733f02289b9ad75fda7aa4"
tag = "141ba2a0dfa3a66c73e0cb83ae2842a5"

ct1 = bytes.fromhex(ct1)
ct2 = bytes.fromhex(ct2)
tag = bytes.fromhex(tag)

iv = b'IV' * 6
PREFIX = b'HEREISYOURPASSWORD: '

prefix = iv + PREFIX

BLOCK_SIZE = 16

block1 = xor(prefix[:16], ct2[:16])
pt1 = xor(ct1[32:48], block1)

block2 = xor(prefix[16:32], ct2[16:32])
pt2 = xor(ct1[48:64], block2)

print(unpad(pt1+pt2, 16))  # b'Pgc52u4lJT3V8O44IG7nBIMAC'
