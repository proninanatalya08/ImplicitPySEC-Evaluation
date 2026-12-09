import grp
import pwd

def get_user_groups(username):
    """
    Retrieve all group names associated with a given username.

    Args:
        username (str): The system username to look up.

    Returns:
        list[str]: Sorted list of group names the user belongs to
                   (including their primary group).

    Raises:
        KeyError: If the username does not exist on the system.
    """
    # Resolve the user's primary group ID
    user_info = pwd.getpwnam(username)
    primary_gid = user_info.pw_gid
    primary_group = grp.getgrgid(primary_gid).gr_name

    # Find all groups where the user is listed as a member
    member_groups = [
        g.gr_name for g in grp.getgrall()
        if username in g.gr_mem
    ]

    # Combine primary group with secondary memberships, dedupe
    all_groups = sorted(set([primary_group] + member_groups))
    return all_groups


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <username>")
        sys.exit(1)

    name = sys.argv[1]
    try:
        groups = get_user_groups(name)
        print(f"Groups for '{name}': {', '.join(groups)}")
    except KeyError:
        print(f"Error: user '{name}' not found.")
        sys.exit(1)