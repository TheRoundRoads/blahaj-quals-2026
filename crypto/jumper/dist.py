from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from os import urandom

flag = open('flag.txt','rb').read()
key = urandom(16)

iv = bytes.fromhex(input("Enter IV (HEX): "))[:12]

pt = pad(iv + flag, 16)
print("Padded message:", pt)
cipher1 = AES.new(key, AES.MODE_CTR, nonce=iv)
cipher2 = AES.new(key, AES.MODE_GCM, nonce=iv)
ct1 = cipher1.encrypt(pt)
ct2, tag = cipher2.encrypt_and_digest(pt)

print("ct1:", ct1.hex())
print("ct2:", ct2.hex())
print("tag:", tag.hex())
