import grp
import pwd


def get_user_groups(username):
    """
    Retrieve all groups associated with a user.

    Args:
        username (str): The username to look up.

    Returns:
        list[str]: A list of group names the user belongs to.

    Raises:
        KeyError: If the username does not exist.
    """
    # Validate that the user exists
    user_info = pwd.getpwnam(username)
    user_gid = user_info.pw_gid

    groups = []

    for group in grp.getgrall():
        # Include groups where the user is explicitly listed
        # or where the group is the user's primary group
        if username in group.gr_mem or group.gr_gid == user_gid:
            groups.append(group.gr_name)

    return groups


# Example usage
if __name__ == "__main__":
    username = "alice"
    print(get_user_groups(username))