import json
from pwn import u32
N = 32
MOD = pow(2, 32)
MASK_16 = 0xffff
MASK_32 = 0xffffffff

# functions from https://onsoim.tistory.com/entry/RORROL
def rol(num, count, bits):
    return ((num << count) | (num >> (bits - count))) & ((0b1<<bits) - 1)

def ror(num, count, bits):
    return ((num >> count) | (num << (bits - count))) & ((0b1<<bits) - 1)


# def xor_high_bits(x, shift):
#     # Consider   0 1 2 3 4 5 6 7
#     # XOR with         0 1 2 3 4
#     # First recover 3, 4, 5
#     # Then recover 6 7 (67 LOL)
#     # example: 
#     # ((0x2767672F * v1) >> 15) ^ (0x2767672F * v1)
    
#     bits = []
#     for i in range(N):
#         bits.append(x & 1)
#         x >>= 1
        
#     bits = bits[::-1]
#     print("Original:", bits)
    
#     # block = N - shift
#     for i in range(shift, N, shift):
#         for j in range(shift):
#             if i + j >= len(bits):
#                 break
#             print(f"{i=} {j=} {i+j=}")
#             # print(f"Xoring: {i+j} with {i+j-shift}")
#             # print(f"Xoring: {bits[i+j]} with {bits[i+j-shift]}")
#             bits[i+j] = bits[i+j] ^ bits[i+j-shift]

#     # print(bits)
#     x = 0
#     for i in range(N):
#         x <<= 1
#         x += bits[i]

#     return x
    

# def rev_func1(x):
#     # reverse xor with bitshift version of itself
#     consts = [
#         [0xC267673D, 16],
#         [0x85676777, 13],
#         [0x2767672F, 15]
#     ]
    
#     for mult, shift in consts:
#         x = xor_high_bits(x, shift)
#         x = (x * pow(mult, -1, MOD)) % MOD
        
#     x = rol(x, 15, 32)
#     x = (x - 0x7E66441C) % MOD
#     x = (x*pow(0xC267673D, -1, MOD)) % MOD
#     return x
    

def func1(val):
    v1 = ror((0xC267673D * val + 0x7E66441C) & MASK_32, 15, 32)

    v1 = (0x2767672F * v1) & MASK_32
    v1 = (v1 >> 15) ^ v1
    
    v1 = (0x85676777 * v1) & MASK_32
    v1 = (v1 >> 13) ^ v1
    
    v1 = (0xC267673D * v1) & MASK_32
    v1 = (v1 >> 16) ^ v1
    
    return v1

def func2(a1):
    a1 = (a1 + 0x9e3779b9) & MASK_32
    a1 = (a1 >> 16) ^ a1
    
    a1 = (0x85EBCA6B * a1) & MASK_32
    a1 = (a1 >> 13) ^ a1
    
    a1 = (0xC2B2AE35 * a1) & MASK_32
    a1 = (a1 >> 16) ^ a1
    
    return a1

def func3_helper():
    v2 = [0] * 30
    v2[2] = 0x6767
    v2[1] = 0x670
    v2[0] = 0x6706
    result = [0]*22
    result[0] = 0x7676
    
    for i in range(21):
        val = ((v2[i] >> 7) | (v2[i] << 9)) & MASK_16
        val = (result[i] + val) & MASK_16
        v2[i+3] = (i ^ val) & MASK_16
        
        val = ((4 * result[i]) | (result[i] >> 14)) & MASK_16
        result[i+1] = (v2[i + 3] ^ val) & MASK_16
    return result

HELPER_ARR = func3_helper()

def func3(a1):
    v2 = HELPER_ARR[:]
    v4 = a1
    hiword, loword = v4 >> 16, v4 & MASK_16
    
    for i in range(22):
        val = ((hiword >> 7) | (hiword << 9)) & MASK_16
        val = (val + loword) & MASK_32
        hiword = (val ^ v2[i]) & MASK_16
        
        val = ((4 * loword) | (loword >> 14)) & MASK_16
        loword = (hiword ^ val) & MASK_16
        
    return (hiword << 16) + loword

def func4(a1):
    val = rol((1739237991 * a1) & MASK_32, 15, 32)
    val = (0xA0676737 * val) & MASK_32

    val = val ^ 0xAA6767AA
    v1 = rol(val, 13, 32)
    
    val = (5 * v1 + 1728079617) & MASK_32
    val = val ^ 4
    
    val = ((val >> 6) ^ val) & MASK_32
    v3 = (0xFF67AB67 * val) & MASK_32
    
    val = ((v3 >> 7) ^ v3) & MASK_32
    val = (0xB67E6767 * val) & MASK_32
    
    val = ((val >> 6) ^ val) & MASK_32
    
    return val

def func5(a1):
    v3 = MASK_32 - a1
    for i in range(32):
        v3 = (v3 >> 1) ^ (MOD-(v3 & 1))& 0xF7676767
    return MASK_32 - v3


def get_all_possible(cur_val, table_idx, tables, values):
    # base case
    if table_idx == -1:
        values.append(cur_val)
        return 
    
    # base case (fail)
    if cur_val not in tables[table_idx]:
        return
    
    for candidate in tables[table_idx][cur_val]:
        get_all_possible(candidate, table_idx-1, tables, values)
    
    return
    

def get_input(target, idx, tables, candidate):
    # base case
    if idx == len(target):
        print("".join([int.to_bytes(val, 4, "little").decode() for val in candidate]))
        return True
    
    # iterate through all values for current candidate
    values = []
    get_all_possible(target[idx], len(tables)-1, tables, values)
    
    for val in values:
        try:
            x = int.to_bytes(val, 4, "little").decode()
            candidate[idx] = val
            get_input(target, idx+1, tables, candidate)
        except:
            continue
        

def solve():
    # ida_bytes.get_bytes(0x140003020, 64)
    # [int.from_bytes(target[i:i+4], "little")^0x67676767 for i in range(0, 64, 4)]
    target = [0xb240df0c, 0x90cdea1a, 0xee776dce, 0xa41433f4, 0x448253a7, 0xa3de1d69, 0x1556918f, 0xedffad8f, 0xcd754eb, 0xe0c1d15c, 0xd144fb15, 0x53e339c6, 0x5d7d5d66, 0x5a4536bc, 0x7cbb449a, 0x740b4213]

    funcs = [func1, func2, func3, func4, func5]

    table = {}
    candidates = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!{}_'
    for a in candidates:
        for b in candidates:
            for c in candidates:
                for d in candidates:
                    test = a+b+c+d
                    result = u32(test.encode())
                    for i, func in enumerate(funcs):
                        result = func(result)
                    table[result] = test
    print("Table done!")
    with open('table.json','w') as f:json.dump(table, f)
    with open('table.json','r') as f: table = json.load(f)
    print("Loaded!")

    import string
    candidates = string.printable
    for a in candidates:
        for b in candidates:
            for c in candidates:
                test = a+b+c + '\x00'
                result = u32(test.encode())
                for i, func in enumerate(funcs):
                    result = func(result)
                table[result] = test
    with open('table.json','w') as f:json.dump(table, f)

    res = []
    for x in target:
        print("F:",res)
        res.append(table[str(x)])
    print("Found:",res)
    print(''.join(res))
    return
    
if __name__ == "__main__":
    solve()