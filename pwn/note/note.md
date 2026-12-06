# Note

Check libc version:
```sh
$ strings libc.so.6 | grep "GNU"
GLIBC_ABI_GNU2_TLS
GNU C Library (Debian GLIBC 2.41-12+deb13u5) stable release version 2.41.
Compiled by GNU CC version 14.2.0.
```

Check binary protections:
```sh
$ checksec --file note      
[*] '/home/kali/ctf/blahaj-quals-2026/pwn/note/note'
    Arch:       amd64-64-little
    RELRO:      Partial RELRO
    Stack:      No canary found
    NX:         NX enabled
    PIE:        PIE enabled
    RUNPATH:    b'.'
    Stripped:   No
```

Running the program:
```sh
$ ./note   
Note v1.0
1. Store Note
2. Delete Note
3. View Note
Type anything else to exit.
> 1

What would you like to store in the note?
> hi

Written!
Think you can screw with the top chunk? House of Force? Chud heap payload vs unstoppable guard chunk haha try again
Note v1.0
1. Store Note
2. Delete Note
3. View Note
Type anything else to exit.
> 3

Reading your carefuly safekept note...
How much do you want to read?
> 8

You stored:
hi

Read!
Note v1.0
1. Store Note
2. Delete Note
3. View Note
Type anything else to exit.
> 2

Erasing your note from our mind...
Note v1.0
1. Store Note
2. Delete Note
3. View Note
Type anything else to exit.
> 2

Erasing your note from our mind...
double free or corruption (!prev)
zsh: IOT instruction  ./note
```

Seems like we are only dealing with one chunk.

Also there is no edit note functionality.

Looking at the functions:

Store not:
```c
int store_note()
{
  note = (char *)malloc(0x600uLL);
  printf("\nWhat would you like to store in the note?\n> ");
  fgets(note, 0x600, stdin);
  puts("\nWritten!");
  malloc(0x20uLL);
  return puts(
           "Think you can screw with the top chunk? House of Force? Chud heap payload vs unstoppable guard chunk haha try again");
}
```

Read note:
```c
int read_note()
{
  int n; // eax
  char s[16]; // [rsp+0h] [rbp-110h] BYREF
  char dest[256]; // [rsp+10h] [rbp-100h] BYREF

  puts("\nReading your carefuly safekept note...");
  printf("How much do you want to read?\n> ");
  fgets(s, 16, stdin);
  n = atoi(s);
  memcpy(dest, note, n);
  puts("\nYou stored:");
  printf("%s", dest);
  return puts("\nRead!");
}
```

Delete note:
```c
void delete_note()
{
  puts("\nErasing your note from our mind...");
  free(note);
}
```

There is no check in delete and free, meaning we can double free / read the freed chunk.