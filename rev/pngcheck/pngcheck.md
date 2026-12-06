# Pngcheck

Analyzing the code:
```c
    uint32_t v0 = x[0];
    if (v0 != 137) return 1;

    uint32_t v1 = x[1];
    v1 = (v1 + 252u * x[0]) & 0xffu;
    if (v1 != 44) return 1;

    uint32_t v2 = x[2];
    v2 = (v2 + 157u * x[0]) & 0xffu;
    v2 = (v2 + 189u * x[1]) & 0xffu;
    if (v2 != 99) return 1;

    uint32_t v3 = x[3];
    v3 = (v3 + 152u * x[1]) & 0xffu;
    v3 = (v3 + 181u * x[0]) & 0xffu;
    v3 = (v3 + 84u * x[2]) & 0xffu;
    if (v3 != 60) return 1;
...
```

Basically we have a bunch of conditions, we see there is an initial condition `x[0] == 137`, then subsequently it is all using the previous values to get the new value.

Just need a python parser:
```python
def parse_line(line):
    # Example:
    # v2 = (v2 + 157u * x[0]) & 0xffu;
    # extract multiplier and index

    mult, other = line.split("*")
    mult = int(mult.split("+")[1].strip(" u"))

    idx = int(other.split("[")[1].split("]")[0])
    return mult, idx

contents = open("checker.c", "r").read().splitlines()

sol = []

cur = 16
idx = -1
cur_sum = 0

while cur < len(contents):
    line = contents[cur]

    # new variable
    if "uint32_t" in line:
        idx += 1
        cur_sum = 0
    elif "& 0xff" in line:
        mult, idx = parse_line(line)
        cur_sum += mult*sol[idx]
    elif "if" in line:
        # get result
        result = int(line.split("!=")[1].split(")")[0])
        sol.append((result - cur_sum) & 0xff)
        # print("Current sol:", sol)
        # input()

    cur += 1

open("out.png", "wb").write(bytes(sol))
```

We get the output image:
![Flag](out.png)

Use [online tool](https://www.imagetotext.info/) to get the text:
`blahaj{easy_one_for_you_guys_please_try_the_other_challenges_too_first_i_was_afraid_i_was_petrified_thinking_i_could_live_without_you_by_my_side_and_after_spending_nights_thinking_how_you_did_me_wrong_i_grew_strong_and_i_learned_how_to_get_along}`

But the flag format is `bctf` so change the front:
`bctf{easy_one_for_you_guys_please_try_the_other_challenges_too_first_i_was_afraid_i_was_petrified_thinking_i_could_live_without_you_by_my_side_and_after_spending_nights_thinking_how_you_did_me_wrong_i_grew_strong_and_i_learned_how_to_get_along}`

