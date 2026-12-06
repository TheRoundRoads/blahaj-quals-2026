from z3 import *
contents = open("checks.cpp", "r").read().splitlines()


def get_idx(row):
    return int(row.split("[")[1].split("]")[0])

def get_sign(row):
    if "-" in row:
        return -1
    return 1

conditions = []
cur_condition = []
for row in contents:
    if "if" in row:
        cur_condition = [0] * 9
        cur_condition[get_idx(row)] = get_sign(row)
    elif "input_buf" in row:
        cur_condition[get_idx(row)] += get_sign(row)
        if "!=" in row or "==" in row:
            cur_condition[8] = int(row.split("= ")[-1].split()[0])
            conditions.append(cur_condition)

flag = [Int(f"x{i}") for i in range(8)]
solver = Solver()

for i in range(8):
    solver.add(flag[i] >= ord("0"))
    solver.add(flag[i] <= ord("z"))

for condition in conditions:
    cur_sum = flag[0] * condition[0]
    for i in range(1, 8):
        cur_sum += flag[i] * condition[i]

    solver.add(cur_sum == condition[8])

# print(solver)

if solver.check() != sat:
    print("Unsolvable")
    exit()

model = solver.model()
cur_flag = bytes([model.eval(flag[i]).as_long() for i in range(8)])

print("Recovered:", cur_flag)