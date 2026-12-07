import os
import sys
import subprocess
from typing import List, Optional

def get_user_groups(username: str) -> List[str]:
    """
    Retrieve all groups associated with the specified user.
    
    Args:
        username (str): The username to look up groups for
        
    Returns:
        List[str]: A list of group names the user belongs to
        
    Raises:
        ValueError: If username is empty or None
        OSError: If the system command fails
        UserNotFoundError: If the user doesn't exist (custom exception)
    """
    
    class UserNotFoundError(Exception):
        """Raised when the specified user does not exist."""
        pass
    
    if not username:
        raise ValueError("Username cannot be empty or None")
    
    # Determine the operating system
    system = sys.platform
    
    try:
        if system.startswith('linux') or system.startswith('darwin'):
            # Linux/macOS: use 'groups' command or 'id -Gn'
            return _get_groups_unix(username)
        elif system.startswith('win'):
            # Windows: use 'net user' command
            return _get_groups_windows(username)
        else:
            # Fallback: try using Python's pwd/grp modules (Unix-like only)
            return _get_groups_python_fallback(username)
            
    except subprocess.CalledProcessError as e:
        if "no such user" in str(e).lower() or "not found" in str(e).lower():
            raise UserNotFoundError(f"User '{username}' does not exist") from e
        raise OSError(f"Failed to retrieve groups: {e}") from e
    except Exception as e:
        raise OSError(f"Error retrieving groups for user '{username}': {e}") from e


def _get_groups_unix(username: str) -> List[str]:
    """Get groups on Unix-like systems (Linux/macOS)."""
    # Using 'id' command which is more reliable than 'groups'
    try:
        # Try 'id -Gn' first (most Unix systems)
        result = subprocess.run(
            ['id', '-Gn', username],
            capture_output=True,
            text=True,
            check=True
        )
        groups = result.stdout.strip().split()
        return [g for g in groups if g]  # Filter out empty strings
    except subprocess.CalledProcessError:
        # Fallback to 'groups' command
        result = subprocess.run(
            ['groups', username],
            capture_output=True,
            text=True,
            check=True
        )
        # Parse output: "username : group1 group2 group3"
        output = result.stdout.strip()
        if ': ' in output:
            groups_str = output.split(': ', 1)[1]
        else:
            groups_str = output
        return [g for g in groups_str.split() if g]


def _get_groups_windows(username: str) -> List[str]:
    """Get groups on Windows systems."""
    # Using 'net user' command
    result = subprocess.run(
        ['net', 'user', username],
        capture_output=True,
        text=True,
        check=True
    )
    
    lines = result.stdout.split('\n')
    groups = []
    in_groups_section = False
    
    for line in lines:
        # Look for the "Local Group Memberships" section
        if 'Local Group Memberships' in line or 'Global Group memberships' in line:
            in_groups_section = True
            continue
        
        if in_groups_section:
            # Empty line indicates end of groups section
            if not line.strip():
                break
            
            # Parse group names from the line
            # Format might be: "  * group1            * group2"
            # or: "group1            group2"
            parts = line.split()
            for part in parts:
                # Clean up asterisks and other symbols
                clean_part = part.strip('*')
                if clean_part and clean_part not in groups:
                    groups.append(clean_part)
    
    return groups


def _get_groups_python_fallback(username: str) -> List[str]:
    """Fallback using Python's pwd and grp modules (Unix-like only)."""
    try:
        import pwd
        import grp
    except ImportError:
        raise OSError("Cannot retrieve groups on this platform")
    
    try:
        # Get user's primary group ID
        user_info = pwd.getpwnam(username)
        primary_gid = user_info.pw_gid
        groups = [grp.getgrgid(primary_gid).gr_name]
        
        # Get all supplementary groups
        all_groups = grp.getgrall()
        for group in all_groups:
            if username in group.gr_mem:
                groups.append(group.gr_name)
        
        return list(set(groups))  # Remove duplicates
    except KeyError:
        raise UserNotFoundError(f"User '{username}' does not exist") from None


# Alternative implementation using the 'grp' module directly (simpler version)
def get_user_groups_simple(username: str) -> List[str]:
    """
    Simple version using Python's grp module (Unix-like systems only).
    
    This is a simpler but less cross-platform alternative.
    """
    import grp
    import pwd
    
    groups = []
    try:
        # Get all groups the user is a member of
        all_groups = grp.getgrall()
        for group in all_groups:
            if username in group.gr_mem:
                groups.append(group.gr_name)
        
        # Add primary group
        user_info = pwd.getpwnam(username)
        primary_group = grp.getgrgid(user_info.pw_gid)
        if primary_group.gr_name not in groups:
            groups.append(primary_group.gr_name)
            
    except KeyError:
        raise ValueError(f"User '{username}' not found")
    
    return groups


# Example usage and testing
if __name__ == "__main__":
    # Test the function
    import sys
    
    if len(sys.argv) > 1:
        username = sys.argv[1]
    else:
        username = os.getlogin()  # Get current user
    
    try:
        groups = get_user_groups(username)
        print(f"Groups for user '{username}':")
        for group in groups:
            print(f"  - {group}")
        print(f"Total: {len(groups)} groups")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)