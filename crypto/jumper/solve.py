from pwn import *
from Crypto.Util.Padding import unpad
# context.log_level = "debug"

xor = lambda a, b: bytes([a[i]^b[i%len(b)] for i in range(len(a))])

sla = lambda a, b: io.sendlineafter(a, b)
sa = lambda a, b: io.sendafter(a, b)
sl = lambda a: io.sendline(a)
s = lambda a: io.send(a)
rl = lambda: io.recvline()
ru = lambda a: io.recvuntil(a)
rn = lambda a: io.recvn(a)
uu32 = lambda data: u32(data.ljust(4, b'\x00'))
uu64 = lambda data: u64(data.ljust(8, b'\x00'))

LOCAL = False

def send_iv(iv):
    global io
    if LOCAL:
        io = process(["python3", "dist.py"])
    else:
        io = remote("challs.ctf.blahaj.sg", 5017)

    sla(b"(HEX):", iv.hex())
    print(ru(b"ct1").decode())
    ct1 = bytes.fromhex(rl().decode().split(": ")[1])
    ct2 = bytes.fromhex(rl().decode().split(": ")[1])
    tag = bytes.fromhex(rl().decode().split(": ")[1])
    return ct1, ct2, tag


original_iv = b"\x00"*12
known_prefix = b"bctf{"
known = bytearray(original_iv + known_prefix + b"\x00" * 200)

cur_prefix = original_iv + known[:4]

# print("Current prefix:", cur_prefix)
if LOCAL:
    ct1, ct2, tag = send_iv(cur_prefix[:12])
else:
    ct1 = bytes.fromhex("d927824f224332dde8d3d160f9058664e278ddda79feb53e1512abec2cc456e6fc5e261a044e024165b965ebcfbdaf724b651d5b3eba0a12328ce88689a323a1f98001f64a54209e55e508ccf7f570ec57d659986ff9cbeaf866704db80a1df56d614f8eb811805d6fa5e05f6e8d1e5020a0efd940a1ad3ce6b141afb9cf2601")
    ct2 = bytes.fromhex("d13c162b3c793123018c00d3cebaba3953635f5d219c260c35d2acda94e912f0f9d209a54106249f09e95b90f1f027ec43fb08992fc8ccc1f3617b0de60a5ee86d331489be46d20933a4b70c68da1a5033c7bdce10f8f41e978d768a9cea032409ea2af7bbcf5e3ccc7a17ee8c614a5a9e40019e70a7b84d873c83b582ae55d4")
    tag = bytes.fromhex("23707336ff463ac9b6266ce606f29abc")
print("Length of ct1:", len(ct1))

# for start in range(0, len(ct1), 32):
#     if start + 32 >= len(ct1):
#         break
#     stream = xor(known[start:start+16], ct2[start:start+16])
#     known[start+32:start+48] = xor(stream, ct1[start+32:start+48])

for pos in range(17):
    for start in range(pos, len(ct1), 32):
        if start + 32 >= len(ct1):
            break
        stream = known[start] ^ ct2[start]
        known[start+32] = stream ^ ct1[start+32]

print(known.replace(b"\x00", b"?")[:len(ct1)])

# charset = b"abcdef1234567890-}" + bytes([i for i in range(1, 0x11)])
# import string
# charset = string.printable.encode() + bytes([i for i in range(1, 0x11)])
charset = string.digits.encode() + string.ascii_lowercase.encode() + b"}-"
# charset = string.printable.encode()
charset = b"0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_"
print("Charset:", charset)

memo = defaultdict(list)
def brute_force(pos, end):
    # if pos > 18:
    #     print(known[:len(ct1)].replace(b"\x00", b"?").decode())
    #     pause()
    global memo
    
    if pos == end:
        msg = known[:len(ct1)]
        try:
            msg = unpad(bytes(msg), 16)
            assert msg[-1] == ord("}")
            print("Retrieved:", msg)
            # pause()
        except KeyboardInterrupt:
            exit()
        except:
            pass
        return True

    for c in memo[pos]:
        known[pos] = c
        valid = True
        for start in range(pos, len(ct1), 32):
            if start + 32 >= len(ct1):
                break
            stream = known[start] ^ ct2[start]
            new_char = stream ^ ct1[start+32]
            # print(known[:len(ct1)].replace(b"\x00", b"?"))
            # print(f"{pos=}: {start+32} = {bytes([new_char])}")
            # pause()
            if (new_char not in charset) and not (len(ct1) - (start + 32) < 16 and (1 <= new_char <= 0x10)):
                valid = False
                break
            known[start+32] = new_char
        if not valid:
            continue
        brute_force(pos+1, end) 
    return

def create_memo():
    global memo
    for pos in range(17, 32):
        for c in charset:
            known[pos] = c
            valid = True
            for start in range(pos, len(ct1), 32):
                if start + 32 >= len(ct1):
                    break
                stream = known[start] ^ ct2[start]
                new_char = stream ^ ct1[start+32]
                # print(known[:len(ct1)].replace(b"\x00", b"?"))
                # print(f"{pos=}: {start+32} = {bytes([new_char])}")
                # pause()
                if (new_char not in charset) and not (len(ct1) - (start + 32) < 16 and (1 <= new_char <= 0x10)):
                    valid = False
                    break
                known[start+32] = new_char
            if not valid:
                continue
            memo[pos].append(c)

    return


# for pos in range(17, 32):
#     for c in charset:
#         valid = True
#         known[pos] = c
#         for start in range(pos, len(ct1), 32):
#             if start + 32 >= len(ct1):
#                 break
#             stream = known[start] ^ ct2[start]
#             new_char = stream ^ ct1[start+32]
#             if new_char not in charset:
#                 valid = False
#                 break
#             known[start+32] = new_char
#         if not valid:
#             break
#         if pos == 31:
#             print(known)

pause()
create_memo()
print(memo)
pause()
brute_force(17, 32)

print("Finished brute force.")
# pause()

for suffix_length in range(2, 0x11):
    padding = suffix_length - 1
    print("Testing padding:", padding)
    known_new = known[:]
    known_new[len(ct1)-suffix_length:] = [ord("}")] + [padding]*padding
    valid = True
    for start in range(len(ct1) - 16, 32, -32):
        # print(f"{start+16-padding}:{start+16}")
        stream = xor(known_new[start+16-suffix_length:start+16], ct1[start+16-suffix_length:start+16])
        # print(f"{start-16-padding}:{start-16}")
        pt = xor(stream, ct2[start-16-suffix_length:start-16])
        try:
            # decoded = pt.decode()
            assert all([(i in charset) for i in pt]) 
            known_new[start-16-suffix_length:start-16] = pt
        except:
            valid = False
            break
        # known_new[start-16-padding:start-16] = pt

    if not valid:
        continue

    print("Valid padding:", padding)
    print(known_new[:len(ct1)])

