# Back on track
## Overview
|Difficulty|Solves|
|-|-|
|Medium|53|

Concepts:
- AES-GCM, AES-CTR

dist.py:
```python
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
```

## Solution
For this challenge we are given 2 ciphertexts, one encrypted with CTR and the other with GCM using the same key.

Notice that the length of iv + PREFIX is exactly 32 bytes, which is 2 AES blocks so that's quite sus.

Referring to [this article](https://stackoverflow.com/questions/64565666/different-generated-ciphertext-from-aes-ctr-aes-gcm), there is this snippet:
```python
aes1 = AES.new(key,AES.MODE_CTR,nonce=bytes.fromhex('000000000000000000000000000000'))
print("AES-CTR Result, Counter 0: "+str(binascii.hexlify(aes1.encrypt(msg))))
print("AES-CTR Result, Counter 1: "+str(binascii.hexlify(aes1.encrypt(msg))))
print("AES-CTR Result, Counter 2: "+str(binascii.hexlify(aes1.encrypt(msg)))+"\n")

aes1 = AES.new(key, AES.MODE_GCM, nonce=bytes.fromhex('000000000000000000000000'))
print("AES-GCM Result, Counter 0: "+str(binascii.hexlify(aes1.encrypt(msg))))

==>

AES-CTR Result, Counter 0: b'4a85984511e5ca3f03297d84c69584c4'
AES-CTR Result, Counter 1: b'24c82c75b5546a77d20c9868503767b4'
AES-CTR Result, Counter 2: b'c8f656193e3bb5b6117d49e3c6799864'  <===

AES-GCM Result, Counter 0: b'c8f656193e3bb5b6117d49e3c6799864'  <===
```

It shows that the CTR block 2 blocks ahead is the same as the first GCM block.

Solve script:
```python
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
```


Password: `Pgc52u4lJT3V8O44IG7nBIMAC`

Submitting the password on the website gives us the flag: `bctf{d1ff3r3nt-m0d3s?But-s4m3_pr1m1t1v3}`