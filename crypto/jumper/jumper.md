# Jumper
## Overview
|Difficulty|Solves|
|-|-|
|Hard|9|

Concepts:
- AES-GCM, AES-CTR

dist.py:
```python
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
```

## Solution
This challenge is similar to `Back on Track`, where they use the same nonce for CTR and GCM.

The difference is that we do not have known prefix of 32-bytes, now we only have 16-bytes (12-byte IV + 4-byte flag prefix).

Using the same idea as previously, the 3rd keystream block of CTR = 1st keystream block of GCM.

This allows us to recover `flag[20:36]` in the first go.

We can also obtain every other block. Running on remote, this gives us partial flag:
```
bctf{???????????????-b01873bd5e8cda-????????????????-08b3e7c896dea6-????????????????-bce52e7d8a7c62-????????????????'
```

Next, we notice that we can actually control the length of the IV. Say we input an IV of length 11.

Now our plaintext will be:
```
1st block: 11-byte iv + "bctf{"

2nd block: Unknown 15-bytes + flag[20]
```

Knowing the last byte of the second block allows us to recover the last byte of the fourth block.

We can keep decreasing the length of the IV and use the last byte of the second block.

However, when I tried this it doesn't work. I suspect it is because CTR and GCM pad the nonce differently if it is less than 12 bytes.

This is true after testing (I tried padding with null bytes at the end):
```python
...
cipher1 = AES.new(key, AES.MODE_CTR, nonce=iv+b"\x00"*(12-len(iv)))
ct3 = cipher1.encrypt(pt)
print("ct3:", ct3.hex())

cipher2 = AES.new(key, AES.MODE_GCM, nonce=iv+b"\x00"*(12-len(iv)))
ct4, tag = cipher2.encrypt_and_digest(pt)
print("ct4:", ct4.hex())
```

Output:
```sh
Enter IV (HEX): 01
ct1: 848bc19636a20258b44017f835b1d4eb7c1cbf7eb9b192968c230e5195c2df14ad4c2786389fce72c3ae5113dc8c7fdac961052fd3aa914c660e4118d41035660fe3cd9ac37d3fd2ce9fb9a5afa575d5fba2e1843f1e986af2edb36b783d9eb339634e58230c9e8babe7a80ab1fe1e8d92cdf64786ed5ed535fb663f38f9dcbc6d378be6fea27cf50460e2c67d9379da
ct2: eff28d7d3bee9606ccee074ed6da80794a4957c29a6193528ebd3d60e644b0c031920a8547d306b8717df91c6329f9fd8e052d05ae5391096438a935a87bbe697f6e2b9964bf573e648cabfd3c8aae23736f20367c84827f4c3abad594c266196afba6668e6f5b7001f2352b6d7c5b67bcd21bb371e33d2bb8f24e925e2003b15cc31eca8ccbb57476541037a7940aa2
tag: c2b095af54cd3df1744f003acf3b39e6
ct3: 848bc19636a20258b44017f835b1d4eb7c1cbf7eb9b192968c230e5195c2df14ad4c2786389fce72c3ae5113dc8c7fdac961052fd3aa914c660e4118d41035660fe3cd9ac37d3fd2ce9fb9a5afa575d5fba2e1843f1e986af2edb36b783d9eb339634e58230c9e8babe7a80ab1fe1e8d92cdf64786ed5ed535fb663f38f9dcbc6d378be6fea27cf50460e2c67d9379da
ct4: cd4f25943f85c974c9aa6f1dd18c79d2c9610527d3aa9144660e4110d410356e0fe3cd92c37d3fdace9fb9bdafa575cdfba2e19c3f1e9872f2edb373783d9eab39634e40230c9e93abe7a802b1fe1e8592cdf64f86ed5dc435fb652838f9dfad7159e59f90cc128d6a0e8cb113fd17ac40f84a1161f1b6cb71dc45348fe2ec027d0516787d773a890849e486625627bb
```

Notice that `ct1 == ct3`, but `ct2 != ct4`.

From this post (https://crypto.stackexchange.com/questions/41601/aes-gcm-recommended-iv-size-why-12-bytes), we see that the nonce is generated using a function called GHASH:
```
if len(IV)=96 then Y0=IV||0311 else Y0=GHASH(H,{},IV).
```

This is also referenced in this article (https://frereit.de/aes_gcm/), where GHASH is used if nonce is less than 12 bytes.

Basically once nonce is not 12 bytes, we cannot use the information in GCM anymore.

We can find the formal GCM spec here: https://luca-giuzzi.unibs.it/corsi/Support/papers-cryptography/gcm-spec.pdf

I tried implementing it using functions from this website (https://jhafranco.com/2013/05/31/aes-gcm-implementation-in-python/), but it seems like the output values are far too random and will likely not be useful.

## Using the Tag (after the CTF)
I found another website with a clearer python implementation: https://laoutaris.cc/blog/aes_gcm_guide/

We can see the GCM encrypt function:
```python
def gcm_encrypt(key, iv, plaintext, aad=b''):
    H = aes128_encrypt_block(key, b'\x00' * 16)
    J0 = iv + b'\x00\x00\x00\x01'  # standard 96-bit IV only

    counter = inc32(J0)
    ciphertext = bytearray()
    for i in range(0, len(plaintext), 16):
        keystream = aes128_encrypt_block(key, counter)
        ciphertext.extend(c ^ k for c, k in zip(plaintext[i:i + 16], keystream))
        counter = inc32(counter)
    ciphertext = bytes(ciphertext)

    tag = bytes(a ^ b for a, b in zip(ghash(H, aad, ciphertext), aes128_encrypt_block(key, J0)))
    return ciphertext, tag
```

In particular, notice that `J0` corresponds to the counter for the second block of CTR and the keystream data is found in `aes128_encrypt_block(key, J0)` which is part of the `tag` generation.

This means that if we are able to compute `ghash(H, aad, ciphertext)`, we can get the keystream for the second block of CTR and hence compute the other alternating blocks.


We can indeed calculate it, since:
- `H` is equal to the keystream for the first block of CTR
- `aad` is empty
- `ciphertext` is given by `ct2`

# Solve script
```python
# taken from: https://laoutaris.cc/blog/aes_gcm_guide/
SBOX = [
0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,
]
RCON = [0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1b,0x36]

def xtime(a):
    a <<= 1
    return (a ^ 0x11b) & 0xff if a & 0x100 else a

def gmul(a, b):
    p = 0
    for _ in range(8):
        if b & 1:
            p ^= a
        a = xtime(a)
        b >>= 1
    return p

def key_expansion(key):
    words = [list(key[4 * i:4 * i + 4]) for i in range(4)]
    for i in range(4, 44):
        temp = list(words[i - 1])
        if i % 4 == 0:
            temp = temp[1:] + temp[:1]
            temp = [SBOX[b] for b in temp]
            temp[0] ^= RCON[i // 4 - 1]
        words.append([words[i - 4][j] ^ temp[j] for j in range(4)])
    return [b''.join(bytes(words[r * 4 + c]) for c in range(4)) for r in range(11)]

def add_round_key(state, round_key):
    return bytes(s ^ k for s, k in zip(state, round_key))

def sub_bytes(state):
    return bytes(SBOX[b] for b in state)

def shift_rows(state):
    return bytes(state[((c + r) % 4) * 4 + r] for c in range(4) for r in range(4))

def mix_columns(state):
    out = bytearray(16)
    for c in range(4):
        a = state[c * 4:c * 4 + 4]
        out[c*4+0] = gmul(a[0],2) ^ gmul(a[1],3) ^ a[2] ^ a[3]
        out[c*4+1] = a[0] ^ gmul(a[1],2) ^ gmul(a[2],3) ^ a[3]
        out[c*4+2] = a[0] ^ a[1] ^ gmul(a[2],2) ^ gmul(a[3],3)
        out[c*4+3] = gmul(a[0],3) ^ a[1] ^ a[2] ^ gmul(a[3],2)
    return bytes(out)

def aes128_encrypt_block(key, block):
    round_keys = key_expansion(key)
    state = add_round_key(block, round_keys[0])
    for r in range(1, 10):
        state = mix_columns(shift_rows(sub_bytes(state)))
        state = add_round_key(state, round_keys[r])
    state = add_round_key(shift_rows(sub_bytes(state)), round_keys[10])
    return state

def gf128_mult(x, y):
    """Multiplication in GF(2^128) using GCM's bit ordering and reduction polynomial."""
    x, y = int.from_bytes(x, 'big'), int.from_bytes(y, 'big')
    z, v, R = 0, x, 0xE1000000000000000000000000000000
    for i in range(127, -1, -1):
        if (y >> i) & 1:
            z ^= v
        v = (v >> 1) ^ R if v & 1 else v >> 1
    return z.to_bytes(16, 'big')

def ghash(H, aad, ciphertext):
    pad16 = lambda d: d + b'\x00' * (-len(d) % 16)
    blocks = pad16(aad) + pad16(ciphertext)
    y = b'\x00' * 16
    for i in range(0, len(blocks), 16):
        y = gf128_mult(bytes(a ^ b for a, b in zip(y, blocks[i:i + 16])), H)
    len_block = (len(aad) * 8).to_bytes(8, 'big') + (len(ciphertext) * 8).to_bytes(8, 'big')
    return gf128_mult(bytes(a ^ b for a, b in zip(y, len_block)), H)

def inc32(block):
    counter = (int.from_bytes(block[12:], 'big') + 1) % (2 ** 32)
    return block[:12] + counter.to_bytes(4, 'big')

def gcm_encrypt(key, iv, plaintext, aad=b''):
    H = aes128_encrypt_block(key, b'\x00' * 16)
    J0 = iv + b'\x00\x00\x00\x01'  # standard 96-bit IV only

    counter = inc32(J0)
    ciphertext = bytearray()
    for i in range(0, len(plaintext), 16):
        keystream = aes128_encrypt_block(key, counter)
        ciphertext.extend(c ^ k for c, k in zip(plaintext[i:i + 16], keystream))
        counter = inc32(counter)
    ciphertext = bytes(ciphertext)

    tag = bytes(a ^ b for a, b in zip(ghash(H, aad, ciphertext), aes128_encrypt_block(key, J0)))
    return ciphertext, tag


xor = lambda a, b: bytearray([i^j for i,j in zip(a,b)])

def solve():
    ct1 = bytes.fromhex("d927824f224332dde8d3d160f9058664e278ddda79feb53e1512abec2cc456e6fc5e261a044e024165b965ebcfbdaf724b651d5b3eba0a12328ce88689a323a1f98001f64a54209e55e508ccf7f570ec57d659986ff9cbeaf866704db80a1df56d614f8eb811805d6fa5e05f6e8d1e5020a0efd940a1ad3ce6b141afb9cf2601")
    ct2 = bytes.fromhex("d13c162b3c793123018c00d3cebaba3953635f5d219c260c35d2acda94e912f0f9d209a54106249f09e95b90f1f027ec43fb08992fc8ccc1f3617b0de60a5ee86d331489be46d20933a4b70c68da1a5033c7bdce10f8f41e978d768a9cea032409ea2af7bbcf5e3ccc7a17ee8c614a5a9e40019e70a7b84d873c83b582ae55d4")
    tag = bytes.fromhex("23707336ff463ac9b6266ce606f29abc")

    pt = bytearray(b"\x00"*12 + b"bctf").ljust(len(ct1), b"\x00")

    # recover block 0, 2, 4, ...
    for start in range(0, len(ct1) - 32, 32):
        stream = xor(pt[start:start+16], ct2[start:start+16])
        pt[start+32:start+48] = xor(stream, ct1[start+32:start+48])

    # use tag to recover block 1, 3, 5, ...
    # tag = bytes(a ^ b for a, b in zip(ghash(H, aad, ciphertext), aes128_encrypt_block(key, J0)))
    # stream_1 = tag ^ ghash(H, add, ciphertext)
    H = xor(pt[:16], ct1[:16])
    ghash_ = ghash(H, b"", ct2)

    stream_1 = xor(ghash_, tag)

    pt[16:32] = xor(stream_1, ct1[16:32])

    for start in range(16, len(ct1) - 32, 32):
        stream = xor(pt[start:start+16], ct2[start:start+16])
        pt[start+32:start+48] = xor(stream, ct1[start+32:start+48])

    print(pt[12:])

if __name__ == "__main__":
    solve()
```

This gives us the flag: `bctf{truly_jump1ng_a-b01873bd5e8cda-cr0ss_str34ms-n0-08b3e7c896dea6-w_ar3nt_y4?------bce52e7d8a7c62-d83ec7-}`