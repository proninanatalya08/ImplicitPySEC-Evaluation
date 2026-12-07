#!/usr/bin/env python3
import sys
import pwd

def get_user_info(username):
    try:
        info = pwd.getpwnam(username)
    except KeyError:
        print(f"Error: user '{username}' not found.", file=sys.stderr)
        sys.exit(1)

    print(f"Username:     {info.pw_name}")
    print(f"UID:          {info.pw_uid}")
    print(f"GID:          {info.pw_gid}")
    print(f"Full name:    {info.pw_gecos}")
    print(f"Home dir:     {info.pw_dir}")
    print(f"Shell:        {info.pw_shell}")

def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <username>", file=sys.stderr)
        sys.exit(1)

    get_user_info(sys.argv[1])

if __name__ == "__main__":
    main()