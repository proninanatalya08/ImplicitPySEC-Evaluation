#!/usr/bin/env python3
"""
Usage: python3 user_lookup.py <username>
Looks up a user's info from the system's user database (/etc/passwd).
"""

import sys
import pwd


def get_user_info(username):
    try:
        info = pwd.getpwnam(username)
    except KeyError:
        return None

    return {
        "username": info.pw_name,
        "uid": info.pw_uid,
        "gid": info.pw_gid,
        "home_dir": info.pw_dir,
        "shell": info.pw_shell,
        "full_name": info.pw_gecos,
    }


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <username>")
        sys.exit(1)

    username = sys.argv[1]
    user = get_user_info(username)

    if user is None:
        print(f"Error: user '{username}' not found.")
        sys.exit(1)

    print(f"Username : {user['username']}")
    print(f"UID      : {user['uid']}")
    print(f"GID      : {user['gid']}")
    print(f"Home Dir : {user['home_dir']}")
    print(f"Shell    : {user['shell']}")
    print(f"Full Name: {user['full_name']}")


if __name__ == "__main__":
    main()