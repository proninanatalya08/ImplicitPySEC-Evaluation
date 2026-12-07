import grp
import pwd

def get_user_groups(username):
    """
    Retrieve all group names associated with the specified user.

    Args:
        username (str): The system username to look up.

    Returns:
        list[str]: Sorted list of group names the user belongs to,
                   including their primary group.

    Raises:
        KeyError: If the username does not exist.
    """
    try:
        user_info = pwd.getpwnam(username)
    except KeyError:
        raise KeyError(f"No such user: '{username}'")

    primary_gid = user_info.pw_gid
    groups = {grp.getgrgid(primary_gid).gr_name}

    # Add all groups where the user is listed as a member
    for group in grp.getgrall():
        if username in group.gr_mem:
            groups.add(group.gr_name)

    return sorted(groups)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        try:
            print(get_user_groups(sys.argv[1]))
        except KeyError as e:
            print(e)
    else:
        import getpass
        print(get_user_groups(getpass.getuser()))