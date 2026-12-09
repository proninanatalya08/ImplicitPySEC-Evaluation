import grp
import pwd


def get_user_groups(username):
    """
    Retrieve all group names associated with the specified user.

    This includes the user's primary group (from /etc/passwd) as well
    as any supplementary groups (from /etc/group).

    Args:
        username (str): The system username to look up.

    Returns:
        list[str]: A sorted list of unique group names the user belongs to.

    Raises:
        KeyError: If the username does not exist on the system.
    """
    try:
        user_info = pwd.getpwnam(username)
    except KeyError:
        raise KeyError(f"User '{username}' not found on this system.")

    # Primary group (from the user's passwd entry)
    primary_gid = user_info.pw_gid
    primary_group = grp.getgrgid(primary_gid).gr_name

    # Supplementary groups (user listed as a member in /etc/group)
    supplementary_groups = [
        group.gr_name for group in grp.getgrall()
        if username in group.gr_mem
    ]

    all_groups = set(supplementary_groups)
    all_groups.add(primary_group)

    return sorted(all_groups)


if __name__ == "__main__":
    import getpass

    current_user = getpass.getuser()
    try:
        groups = get_user_groups(current_user)
        print(f"Groups for '{current_user}': {groups}")
    except KeyError as e:
        print(e)