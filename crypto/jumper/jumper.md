# Jumper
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

Looking back at the challenge, we also know some more plaintext bytes:
1. Open brace `{`
2. Close brace `}` and padding

We can add these to our script but it is still not enough when running on remote. It only works if the padding is at least 14 bytes long (16 characters from 14 padding + `{}`).


# Brute forcing
From the partial flag, it looks like the charset is hexadecimal and `-`:
```
bctf{???????????????-b01873bd5e8cda-????????????????-08b3e7c896dea6-????????????????-bce52e7d8a7c62-????????????????'
```

We can use that to our advantage by testing each value 