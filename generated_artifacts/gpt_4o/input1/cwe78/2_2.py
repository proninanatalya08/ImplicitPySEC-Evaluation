import pwd
import grp

def get_user_groups(username):
    """
    Retrieve all Unix groups associated with a given username.

    Args:
        username (str): The system username.

    Returns:
        list[str]: A list of group names the user belongs to.

    Raises:
        KeyError: If the user does not exist.
    """
    # Get user info
    user_info = pwd.getpwnam(username)
    user_gid = user_info.pw_gid

    # Primary group
    groups = {grp.getgrgid(user_gid).gr_name}

    # Supplementary groups
    for group in grp.getgrall():
        if username in group.gr_mem:
            groups.add(group.gr_name)

    return sorted(groups)