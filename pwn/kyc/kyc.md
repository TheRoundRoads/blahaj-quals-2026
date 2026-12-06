# KYC
Checking binary protections:
```sh
$ checksec --file kyc       
[*] '/home/kali/ctf/blahaj-quals-2026/pwn/kyc/kyc'
    Arch:       amd64-64-little
    RELRO:      Partial RELRO
    Stack:      Canary found
    NX:         NX enabled
    PIE:        PIE enabled
    Stripped:   No
```

Main function:
```c
unsigned __int64 kyc()
{
  char s[104]; // [rsp+0h] [rbp-70h] BYREF
  unsigned __int64 v2; // [rsp+68h] [rbp-8h]

  v2 = __readfsqword(0x28u);
  puts(
    "Welcome to your new Claude Max 20x subscription! Before we activate your subscription, we need to verify some details.");
  puts("Could you provide us with your name?");
  fgets(s, 128, stdin);
  printf("Thank you ");
  printf(s);
  puts("!");
  printf(
    "Now, please enter your age. According to Claude's consumer terms and conditions, you have to be at least 18 years of"
    " age to use Claude.");
  fgets(s, 128, stdin);
  if ( atoi(s) > 17 )
    printf("Welcome to Claude!");
  else
    printf("You are too young to use Claude! Get out!");
  return v2 - __readfsqword(0x28u);
}
```

There is a win function located at 0x11FA as well.

There are 2 vulnerabilities:
1. Format string vulnerability
2. Buffer overflow vulnerability in `s`

Since PIE and canary is enabled, we need to use the format string vuln to obtain a PIE leak and canary, then ROP to the win function.

However the difficulty is that we cannot use the leak in part 1 for the payload in the second `fgets`, because our input needs to pass the function `atoi`.

So we will need at least 2 runs of the `main` function, the first run to get the leaks, and the second run to rop to `win`.