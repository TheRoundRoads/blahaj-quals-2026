from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from os import urandom
from functools import reduce
import pyaes

flag = open('flag.txt','rb').read()
key = urandom(16)

# iv = bytes.fromhex(input("Enter IV (HEX): "))[:12]
iv = b"\x01"*11
pt = pad(iv + flag, 16)

for i in range(0, len(pt), 16):
    print(f"Block {i//16}: {pt[i:i+16]}")
cipher1 = AES.new(key, AES.MODE_CTR, nonce=iv)
cipher2 = AES.new(key, AES.MODE_GCM, nonce=iv)
ct1 = cipher1.encrypt(pt)
ct2, tag = cipher2.encrypt_and_digest(pt)


print("ct1:", ct1.hex())
print("ct2:", ct2.hex())
print("tag:", tag.hex())

def xor(x,y):
    """Returns the exclusive or (xor) between two vectors"""
    return bytes(i^j for i,j in zip(x,y))

def intToList(number,listSize):
    """Convert a number into a byte list"""
    return [(number >> i) & 0xff
            for i in reversed(range(0,listSize*8,8))]
 
def listToInt(list):
    """Convert a byte list into a number"""
    return reduce(lambda x,y:(x<<8)+y,list)

def GHASH (hkey,aad,ctext):
    """GCM's GHASH function"""
    def xorMultH (p,q):
        """Multiply (p^q) by hash key"""
        def multGF2(x,y):
            """Multiply two polynomials in GF(2^m)/g(w)
               g(w) = w^128 + w^7 + w^2 + w + 1
               (operands and result bits reflected)"""     
            (x,y) = map(lambda z:listToInt(list(z)),(x,y))
            z = 0
            while y & ((1<<128)-1):
                if y & (1<<127):
                    z ^= x
                y <<= 1
                if x & 1:
                    x = (x>>1)^(0xe1<<120)
                else:
                    x >>= 1
            return bytes(intToList(z,16))
 
        return bytes(multGF2(hkey,xor(p,q)))
     
    def gLen(s):
        """Evaluate length of input in bits and returns
           it in the LSB bytes of a 64-bit string"""
        return bytes(intToList(len(s)*8,8))  
   
    x = bytes(16)    
    aadP = aad + bytes((16-len(aad)%16)%16)
    ctextP = ctext + bytes((16-len(ctext)%16)%16)
    for i in range(0,len(aadP),16):
        x = xorMultH(x,aadP[i:i+16])
    for i in range(0,len(ctextP),16):
        x = xorMultH(x,ctextP[i:i+16])
    return xorMultH(x,gLen(aad) + gLen(ctext))

def generate_nonce(key, iv):
    if len(iv) == 12:
        y0 = bytes(iv) + bytes(b'\x00\x00\x00\x01')
    else:
        obj = pyaes.AESModeOfOperationECB(key)
        h = bytes(obj.encrypt(bytes(16)))
        y0 = bytes(GHASH(h,bytes(),iv))
    return y0

# iv = bytes.fromhex("cafebabefacedbad")
# key = bytes.fromhex("feffe9928665731c6d6a8f9467308308")
new_nonce = generate_nonce(key, iv)

print(new_nonce.hex() == "c43a83c4c4badec4354ca984db252f7d")

cipher2 = AES.new(key, AES.MODE_GCM, nonce=new_nonce)
ct4, tag = cipher2.encrypt_and_digest(pt)
print(ct2 == ct4)
