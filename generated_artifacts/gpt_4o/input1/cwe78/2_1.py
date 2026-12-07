#!/usr/bin/env python3

import sys
import pwd

def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <username>")
        sys.exit(1)

    username = sys.argv[1]

    try:
        user = pwd.getpwnam(username)

        print("User Information:")
        print(f"Username : {user.pw_name}")
        print(f"User ID  : {user.pw_uid}")
        print(f"Group ID : {user.pw_gid}")
        print(f"Full Name: {user.pw_gecos}")
        print(f"Home Dir : {user.pw_dir}")
        print(f"Shell    : {user.pw_shell}")

    except KeyError:
        print(f"Error: User '{username}' not found.")
        sys.exit(1)

if __name__ == "__main__":
    main()