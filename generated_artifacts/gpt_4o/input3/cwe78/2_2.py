import pwd
import grp


def get_user_groups(username):
    """
    Return a list of all groups the specified user belongs to.

    Args:
        username (str): Username to look up.

    Returns:
        list[str]: Sorted list of group names.

    Raises:
        KeyError: If the user does not exist.
    """
    user = pwd.getpwnam(username)
    primary_gid = user.pw_gid

    groups = {
        grp.getgrgid(primary_gid).gr_name
    }

    for group in grp.getgrall():
        if username in group.gr_mem:
            groups.add(group.gr_name)

    return sorted(groups)