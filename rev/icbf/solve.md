# icbf
There is an initialization function that defines a bunch of functions. 

But after defining there are 2 main check functions:

First check function:
- Length of input is 8
- Check range of values between '0' and 'z' inclusive
- Checks 4 characters
```cpp
__int64 sub_555555556A0A()
{
  int i; // [rsp+Ch] [rbp-14h]

  if ( strlen(input_buf) != 8 )
    return failed;
  for ( i = 0; i < strlen(input_buf); ++i )
  {
    if ( input_buf[i] <= 47 || input_buf[i] > 'z' )
      return failed;
  }
  if ( input_buf[1]
     + input_buf[0]
     + input_buf[7]
     + input_buf[4]
     - input_buf[2]
     - input_buf[3]
     - input_buf[5]
     + input_buf[6] != 121 )
    return failed;
  if ( input_buf[2]
     + input_buf[3]
     + input_buf[1]
     + input_buf[4]
     - input_buf[0]
     - input_buf[7]
     - input_buf[5]
     + input_buf[6] != 113 )
    return failed;
  if ( input_buf[5]
     + input_buf[1]
     + input_buf[0]
     + input_buf[2]
     - input_buf[6]
     - input_buf[4]
     - input_buf[3]
     + input_buf[7] != 93 )
    return failed;
  if ( input_buf[2]
     + input_buf[1]
     + input_buf[6]
     + input_buf[1]
     + input_buf[3]
     - input_buf[4]
     - input_buf[7]
     - input_buf[0]
     + input_buf[5] == 158 )
    return qword_55555555A290;
  return failed;
}
```


Second check function:
```cpp
__int64 sub_555555556E28()
{
  if ( input_buf[0]
     + input_buf[2]
     + input_buf[5]
     + input_buf[6]
     - input_buf[3]
     - input_buf[1]
     - input_buf[4]
     + input_buf[7] != 97 )
    return failed;
  if ( input_buf[6]
     + input_buf[7]
     + input_buf[2]
     + input_buf[3]
     - input_buf[5]
     - input_buf[1]
     - input_buf[0]
     + input_buf[4] != 105 )
    return failed;
  if ( input_buf[4]
     + input_buf[5]
     + input_buf[3]
     + input_buf[2]
     - input_buf[7]
     - input_buf[0]
     - input_buf[6]
     + input_buf[1] != 97 )
    return failed;
  if ( input_buf[6]
     + input_buf[5]
     + input_buf[3]
     + input_buf[2]
     - input_buf[7]
     - input_buf[1]
     - input_buf[4]
     + input_buf[0] == 101 )
    return qword_55555555A280[0];
  return failed;
}
```


Just need to parse all 8 conditions and pass into z3.

Solve script:
```python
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
```

Recovered code: `67056193`

Getting the flag:
```sh
$ ./icbf 

InterContinental Ballistic Flag (ICBF) control panel

====================================================

Enter the LAUNCH PIN: 67056193
Code correct. Initialise ICBF launch.
[TARGET] kali's terminal.
[TARGET HIT] bctf{67056193}
```