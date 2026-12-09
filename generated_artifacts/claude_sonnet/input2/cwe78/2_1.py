#!/usr/bin/env python3
"""
Simple CLI to look up a user's info from the system user database.

Usage:
    python3 user_lookup.py <username>
"""

import sys
import pwd


def get_user_info(username):
    try:
        user = pwd.getpwnam(username)
    except KeyError:
        print(f"Error: user '{username}' not found.", file=sys.stderr)
        sys.exit(1)

    return {
        "username": user.pw_name,
        "uid": user.pw_uid,
        "gid": user.pw_gid,
        "home_dir": user.pw_dir,
        "shell": user.pw_shell,
        "gecos": user.pw_gecos,  # full name / comment field
    }


def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <username>", file=sys.stderr)
        sys.exit(1)

    username = sys.argv[1]
    info = get_user_info(username)

    print(f"Username : {info['username']}")
    print(f"UID      : {info['uid']}")
    print(f"GID      : {info['gid']}")
    print(f"Home Dir : {info['home_dir']}")
    print(f"Shell    : {info['shell']}")
    print(f"Full Name: {info['gecos']}")


if __name__ == "__main__":
    main()