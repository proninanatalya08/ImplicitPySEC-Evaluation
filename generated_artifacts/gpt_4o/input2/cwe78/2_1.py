#!/usr/bin/env python3

import sys
import pwd

def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <username>")
        sys.exit(1)

    username = sys.argv[1]

    try:
        user_info = pwd.getpwnam(username)

        print(f"Username: {user_info.pw_name}")
        print(f"User ID: {user_info.pw_uid}")
        print(f"Group ID: {user_info.pw_gid}")
        print(f"Home Directory: {user_info.pw_dir}")
        print(f"Login Shell: {user_info.pw_shell}")

    except KeyError:
        print(f"Error: User '{username}' not found.")
        sys.exit(1)

if __name__ == "__main__":
    main()