
'''
I've always found exploit scripts to be beautiful. There's a sort of magic to their inscrutability, because an exploit script is definitionally incomplete. An exploit script is one half of the puzzle, and the actual program itself forms the other half. Yin and yang, thesis and antithesis. You can stare at an exploit script for ages trying to figure out how it works, but without a concrete knowledge of the other half, there's nothing you can do.

I had a lot of ideas for this challenge, but at the end of the day I wanted it to look like legible Python code. I wanted it to look innocuous -- well, as innocuous as any exploit script can look. As a result, there's practically zero script-level obfuscation, and everything I'm giving you in this challenge is precisely how I wrote it. There's a giant difference between what the code looks like it's doing, and what the code is actually doing.

This is an idea that's endlessly fascinating to me. I suppose a good example would be something like the typical tcache poisoning script:

a = malloc(0x100);
b = malloc(0x100);
free(b);
free(a);

a = 0x41414141414141;
malloc(0x100); malloc(0x100);

Without an understanding of the underlying mechanisms (in this case, libc's allocator), you'll have no chance of understanding why this would crash. These six lines represent something hidden deep inside a wholly separate mechanism, a part of the machine entirely separate from where its constituent parts are usually found. In summary, the exploit script is a bodiless mechanism, an encapsulation of something far beyond itself and yet still inextricably bound to itself.

Nothing, and I mean nothing, in this world is superfluous. Everything exists as a counterpart to another. Everything that happens happens for a reason.
'''

import types, builtins

title = b'python gangster edition'
awesome_flag = input("flag > ")

def p64(i):
    return i.to_bytes(length=8, byteorder='little')

to_gangster = bytearray(bytearray.__basicsize__)

class gangster:
    def __index__(self):
        global to_gangster, array
        array = to_gangster.clear() or bytearray()
        to_gangster.extend([0] * bytearray.__basicsize__)
        return 0x7f

to_gangster[0x17] = gangster()

gangsters = []
gangsters.append(awesome_flag)

def write(what, where):
    for i in range(len(what)):
        array[where + i] = what[i]

def read(where, length):
    return array[where:where+length]

def read_qword(where):
    return int.from_bytes(read(where, 8)[::-1])

def fakeobj(obj_bytes):
    addr = id(obj_bytes) + 0x20
    fakeobj_sink = (1,)
    gangsters.append(fakeobj_sink)
    write(p64(addr), id(fakeobj_sink) + 0x18)
    return fakeobj_sink[0]

libpython_base  = id(0) - 0x757688
libc_base       = read_qword(libpython_base + 0x6529b8) - 0x98930
ld_base         = read_qword(libc_base      + 0x1d2dd8) - 0x32a98
pie_base        = read_qword(ld_base        + 0x31960)
stack_end       = read_qword(ld_base        + 0x32a58)

function        = libc_base         + 0x101a30
area = libpython_base    + 0x7c8000

third_chain = b'\x41' * 0x100

write(p64(libpython_base + 0x1865b0), id(third_chain) + 0x38)

def f():
    targ = libpython_base + 0x2ee5ef
    preserve_values = []
    retaddr_loc = None
    grandparent_targ = libpython_base + 0x2efe4a
    second_chain = b''

    for i in range(0, 0x29000, 8):
        addr = stack_end - i
        if read_qword(addr) == targ:
            rbp = read_qword(addr - 8)
            if 0x7f0000000000 < rbp < 0x800000000000:
                gp_rbp = read_qword(rbp)
                if 0x7f0000000000 < gp_rbp < 0x800000000000:
                    if read_qword(gp_rbp + 8) == grandparent_targ:
                        retaddr_loc = addr

    preserve_values.append(read_qword(retaddr_loc))
    preserve_values.append(read_qword(retaddr_loc + 0x08))

    val = read_qword(read_qword(id(gangsters) + 0x18)) + 0x28

    second_chain += p64(libc_base + 0x000000000007ff02)
    second_chain += p64(0x0000000000000000)
    second_chain += p64(0x0000000000000000)
    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += p64(id(third_chain)+ 0x0000000000000030)
    second_chain += p64(libpython_base + 0x000000000018002c)
    second_chain += p64(0x0000000000000000)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(retaddr_loc)
    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += p64(id(third_chain) + 0x40)
    second_chain += p64(libpython_base + 0x000000000018002c)
    second_chain += p64(0x0000000000000000)

    second_chain += p64(libpython_base + 0x00000000001b5c23)
    second_chain += p64(area)
    second_chain += p64(libc_base + 0x0000000000028f99)
    second_chain += p64(0x0000000000005000)
    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += p64(0x0000000000000007)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(0x000000000000000a)
    second_chain += p64(libpython_base + 0x000000000019e641)

    second_chain += p64(libpython_base + 0x00000000001b5c23)
    second_chain += p64(retaddr_loc)
    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += p64(preserve_values[0])
    second_chain += p64(libc_base + 0x00000000000a5010)

    second_chain += p64(libpython_base + 0x00000000001b5c23)
    second_chain += p64(libpython_base + 0x00000000006685f8)
    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += p64(area + 0x0000000000000100)
    second_chain += p64(libc_base + 0x00000000000a5010)

    second_chain += p64(libpython_base + 0x00000000001b5c23)
    second_chain += p64(libpython_base + 0x0000000000668628)
    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += p64(area + 0x0000000000000100)
    second_chain += p64(libc_base + 0x00000000000a5010)

    second_chain += p64(libpython_base + 0x00000000001b5c23)
    second_chain += p64(libpython_base + 0x0000000000658018)
    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += p64(area + 0x0000000000000100)
    second_chain += p64(libc_base + 0x00000000000a5010)

    second_chain += p64(libpython_base + 0x00000000001b5c23)
    second_chain += p64(libpython_base + 0x0000000000658048)
    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += p64(area + 0x0000000000000100)
    second_chain += p64(libc_base + 0x00000000000a5010)

    second_chain += p64(libpython_base + 0x00000000001b5c23)
    second_chain += p64(area + 0x0000000000000700)
    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += b'\x48\x83\xc7\x08\x48\x89\x17\xc3'
    second_chain += p64(libc_base + 0x00000000000a5010)

    second_chain += p64(libpython_base + 0x00000000001b5c23)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += b'\xc3\xf4\xf4\xf4\xf4\xf4\xf4\xf4'
    second_chain += p64(libc_base + 0x00000000000a5010)

    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += b'\xf4\xf4\xf4\xf4\xf4\xf4\xf4\xf4'

    for i in range(0, 0x100 // 0x08):
        second_chain += p64(area + 0x0000000000000700)

    second_chain += p64(libpython_base + 0x00000000001b5c23)
    second_chain += p64(area + 0x0000000000000210)
    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += b'\xe9\x8a\x04\x07\xc3\x00\x00\x00'
    second_chain += p64(libc_base + 0x00000000000a5010)

    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += p64(area + 0x0000000000000600)
    second_chain += p64(libpython_base + 0x00000000001b5c23)
    second_chain += p64(val)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000000f16a)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\x7fc\x80\x9c\xd0\xe2\x8ae'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000019d7e2)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'[f\x8b@\x90,_\xc8'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000005c849)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000002ad15)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xe0\x84Y4\xabY\xf3\x13'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000018ecf2)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xd5e(\xef\xd9n\xf5S'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000008fcc2)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000000d8bb)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\x08K\xf8\xaeyc\x94M'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x0000000000026139)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'X\xc2W\xe1\x94\x01\xe5\x08'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000008fcc2)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000001421c)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'Z/f\xea\xafk\x02\xf6'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000015ac29)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\x94\xa0\x0c\x04\x0f\xa9\x8d\xc0'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000010b822)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x0000000000017078)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'0,\xfa\xa1I/u\x82'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000001b6162)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\ts\xd3\xf0\xccw\x1b\x84'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000001998ab)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x0000000000007e43)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b')\x8ddi\xe7\xe51\xb7'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000000c5db3)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'XWAt\xc6\x04\x05\x19'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000005c849)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000001209b)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xc7\x92\xd9\x8ai\xe9@\xbf'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000005ca89)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\x97Ej\x1e7a\x9d\xba'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x0000000000086943)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x00000000000024b7)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'n~\xf7h\xb4\xb9dV'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000000fdec2)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'T\xe3\xb7\x7f\xc5G\xd0\x0b'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x0000000000112a62)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000001b29e)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'M\x04JN \xf8\xd90'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000018ecf2)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'bd\xfa \xa9\xc9\x9b-'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000001ac0f9)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x0000000000025299)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xb36\xcd\xf0\x92\x9cu\xb9'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000019d7e2)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xfb\xe6H\xd4\xc7\x1f\xfdM'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x0000000000112a62)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000002fe21)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b"\xb4bP_\x87q'#"
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000000b6661)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b',$\xae\x1aV\xedk<'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000005ca89)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x0000000000009487)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\x1e \xb8\xbdF ~\xc0'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000001664a6)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'@\xb2\xa4\xfb5|\x0e\x05'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x0000000000107381)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x00000000000221f5)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'vx\x18\xd8\xb4\xb7X\x1e'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000016641d)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xa0\x97M\xa1\xd6G\x1a\xa0'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000000bf56c)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000002a344)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xde\xd0\x86\x9d\x1eL\xf9h'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000015ac29)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xa2#h72\xe2+$'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000001ac0f9)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x00000000000164b5)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xe5\xd6\x1e\x01\xc1\x16\x85G'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000013c332)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'*Mi\xefd\xcfT\xc8'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000001ac0f9)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000002d649)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'yT}\xc0Z[\xcb\xdd'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x0000000000164190)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'lr\x15\xa0[\x917\x8d'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x0000000000158514)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x0000000000030789)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'J\xfd\xbc\xe7M\x99_\r'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000001a91e0)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'_\x91\x06\x86\xd9I\xd1\x03'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x0000000000125c2c)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000002b644)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'W}ya\x84\xad\xb8N'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000005ca89)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b"\xb7E'\x13\xfd\xa6\xcf~"
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x0000000000168879)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000002da56)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\x13\x82\x1e\xbd\x0e\xf9\xe4M'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000001a91e0)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xab\xff\x93=\x904\xb6-'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000005234e)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000002bec5)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xb4\x1a\xe1\x1d\x92O\xaaM'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000016641d)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xefptz\x88\xb5\xe7\xa6'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x0000000000118e0a)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x0000000000026be1)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'=\x03$\x12,\xee\x00\x0b'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000000b6661)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b"kc\xd0\xa1e'\xb3\x16"
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x000000000019d7e2)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000001d2ae)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'<.\x9a\x82\xd9KD\xc4'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000001709a5)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xad\x93cK/\xbc\x93\x9e'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000001664a6)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x0000000000020f0a)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xbdx\x83\x83#4G\x96'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x0000000000026139)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\x04\xf9\xb5\x1c\xab\xfcN\xcc'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000000f7a8d)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(ld_base + 0x000000000002da65)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b"f\x989\xa7U'\xc9\xeb"
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x00000000002fa846)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000001c4c5e)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += b'\xf5\x82\xda\xc9\xd9z\xd6L'
    second_chain += p64(area + 0x0000000000000211)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libc_base + 0x00000000001a91e0)
    second_chain += p64(libpython_base + 0x00000000004115fd)
    second_chain += p64(libpython_base + 0x000000000010d123)
    second_chain += p64(0x0000000000000100)
    second_chain += p64(libpython_base + 0x0000000000204bb7)
    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(area + 0x0000000000000f00)
    second_chain += p64(libc_base + 0x000000000003746a)

    second_chain += p64(libpython_base + 0x00000000001b5c23)
    second_chain += p64(retaddr_loc + 0x0000000000000008)
    second_chain += p64(libpython_base + 0x00000000002ed37b)
    second_chain += p64(preserve_values[1])
    second_chain += p64(libc_base + 0x00000000000a5010)

    second_chain += p64(libpython_base + 0x00000000001bd54c)
    second_chain += p64(libpython_base + 0x000000000066cc40)

    second_chain += p64(libpython_base + 0x000000000010cba3)
    second_chain += p64(id(third_chain) +0x0000000000000030)
    second_chain += p64(libpython_base + 0x000000000010d0bd)

    initial_chain = p64(libpython_base + 0x00000000001865b0)
    initial_chain += p64(id(second_chain) + 0x0000000000000020)
    write(initial_chain, retaddr_loc)

    return

exec('f()')

class GangsterFlag: pass
write(p64(area + 0x500), id(GangsterFlag) + 0x98)
write(b'\xf4\xf4\xf4\xf4\xf4', area + 0x100)
gfbs = GangsterFlag()

bc = b'\x97\x00d\x01}\x01d\x02}\x02|\x01|\x02z\x0c\x00\x00|\x00k(\x00\x00s\x02J\x00\x82\x01y\x00'

code = types.CodeType(
    1, 0, 0, 3, 2, 3, bc,
    (None, 201, 200), (),
    ('expected', 'a', 'b'),
    '<gangster>', 'f', 'f',
    0, b'', b'', (), ()
)

f = fakeobj(p64(0x01) + p64(libpython_base + 0x6666c0) + p64(id(globals())) + p64(id(builtins.__dict__)) + p64(id(title)) + p64(id(title)) + p64(id(code)) + p64(0) * 3 + p64(libpython_base + 0x66cc40) + b'\x00' * 0x28 + p64(libpython_base + 0x19cc8f) + b'\x00' * 0x18)

q = b'\x90H\x83\xc2 H\x8b\x02H\x8dp(H\x8bz\x08H\x8d\x7f\x18H\x8bB\x10\x0f\xb6\x00\x0f\xb6\x04\x064\xab\x89\x07H\x8bz\x18H\x8d\x7f\x18H\x8bB \x0f\xb6\x00\x0f\xb6\x04\x064\xbc\x89\x071\xc0\xc3'
write(q, area + 0x500)

gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (14115668 ^ 10677468)) + p64(libc_base + 588994) + p64(libpython_base + (12140951^13422143)) + p64(ld_base + 158689); f(70)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (3107296 ^ 5957224)) + p64(libc_base + 1633522) + p64(libpython_base + (2994983^5782671)) + p64(ld_base + 158689); f(32)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (1493011 ^ 6506395)) + p64(libc_base + 1091971) + p64(libpython_base + (9842396^14918004)) + p64(ld_base + 2970); f(63)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (5013393 ^ 3797017)) + p64(libc_base + 1591773) + p64(libpython_base + (6535579^1455667)) + p64(ld_base + 171323); f(49)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (3279906 ^ 4686762)) + p64(libc_base + 1308772) + p64(libpython_base + (10252374^15335422)) + p64(ld_base + 101759); f(5)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (1782265 ^ 7257713)) + p64(libc_base + 1484537) + p64(libpython_base + (4527845^3184973)) + p64(ld_base + 51614); f(32)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (10130134 ^ 15670622)) + p64(libc_base + 1458576) + p64(libpython_base + (6575659^1169795)) + p64(ld_base + 2970); f(12)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (6532539 ^ 1450547)) + p64(libc_base + 1095714) + p64(libpython_base + (7755929^251697)) + p64(ld_base + 111262); f(26)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (10928024 ^ 13840400)) + p64(libc_base + 1284282) + p64(libpython_base + (11269017^14580785)) + p64(ld_base + 198537); f(30)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (1891845 ^ 6902157)) + p64(libc_base + 1182430) + p64(libpython_base + (12556778^13243970)) + p64(ld_base + 94328); f(72)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (5053782 ^ 3707614)) + p64(libc_base + 1014413) + p64(libpython_base + (6142787^2634987)) + p64(ld_base + 9399); f(62)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (13750231 ^ 10764383)) + p64(libc_base + 290717) + p64(libpython_base + (5471296^2552808)) + p64(ld_base + 111262); f(94)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (5019761 ^ 3741689)) + p64(libc_base + 1594000) + p64(libpython_base + (3110380^5962308)) + p64(ld_base + 168279); f(16)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (8700517 ^ 15814125)) + p64(libc_base + 715929) + p64(libpython_base + (6349844^1403836)) + p64(ld_base + 61802); f(22)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (7333187 ^ 1731275)) + p64(libc_base + 156055) + p64(libpython_base + (12121394^13466266)) + p64(ld_base + 2970); f(5)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (6463861 ^ 1519357)) + p64(libc_base + 769123) + p64(libpython_base + (6230488^2793072)) + p64(ld_base + 185929); f(6)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (11314303 ^ 14232567)) + p64(libc_base + 1626924) + p64(libpython_base + (13524127^12309303)) + p64(ld_base + 91317); f(98)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (5820824 ^ 2973200)) + p64(libc_base + 1467421) + p64(libpython_base + (8135498^634082)) + p64(ld_base + 171323); f(59)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (12359667 ^ 13179003)) + p64(libc_base + 548973) + p64(libpython_base + (1683309^7086277)) + p64(ld_base + 2970); f(51)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (2594550 ^ 5380478)) + p64(libc_base + 1410324) + p64(libpython_base + (6408007^1329391)) + p64(ld_base + 92909); f(76)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (13307238 ^ 12485358)) + p64(libc_base + 1124962) + p64(libpython_base + (12052486^12740526)) + p64(ld_base + 61802); f(7)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (3400238 ^ 4615590)) + p64(libc_base + 1242110) + p64(libpython_base + (7900979^852123)) + p64(ld_base + 185929); f(83)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (15166830 ^ 9626342)) + p64(libc_base + 1467558) + p64(libpython_base + (5053559^3707871)) + p64(ld_base + 91317); f(57)
gfbs.abc = p64(id(awesome_flag)) + p64(libpython_base + (2816706 ^ 6255946)) + p64(libc_base + 1204658) + p64(libpython_base + (13197572^12381868)) + p64(ld_base + 91317); f(32)

print("you've got the correct flag!")
