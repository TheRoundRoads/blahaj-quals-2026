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