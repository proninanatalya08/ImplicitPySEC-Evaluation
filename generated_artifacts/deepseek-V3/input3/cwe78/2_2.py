import subprocess
import platform
import grp
import pwd
import os
from typing import List, Optional

def get_user_groups(username: str) -> List[str]:
    """
    Retrieve all groups associated with the specified user.
    
    Args:
        username (str): The username to look up groups for
        
    Returns:
        List[str]: A list of group names the user belongs to
        
    Raises:
        ValueError: If the username does not exist
        PermissionError: If the current user lacks permission to read group info
        RuntimeError: If the system command fails
        
    Examples:
        >>> get_user_groups('john')
        ['john', 'sudo', 'developers', 'www-data']
    """
    
    if not username or not isinstance(username, str):
        raise ValueError("Username must be a non-empty string")
    
    try:
        # Get the primary group ID and user's group IDs
        user_info = pwd.getpwnam(username)
        primary_gid = user_info.pw_gid
        user_gids = os.getgrouplist(username, primary_gid)
        
        # Convert group IDs to group names
        groups = []
        for gid in user_gids:
            try:
                group_name = grp.getgrgid(gid).gr_name
                groups.append(group_name)
            except KeyError:
                # Skip if group name cannot be resolved
                continue
        
        # Remove duplicates while preserving order
        seen = set()
        unique_groups = []
        for group in groups:
            if group not in seen:
                seen.add(group)
                unique_groups.append(group)
        
        return unique_groups
        
    except KeyError:
        raise ValueError(f"User '{username}' does not exist on this system")
    except PermissionError:
        raise PermissionError(f"Permission denied to access group information for '{username}'")
    except Exception as e:
        raise RuntimeError(f"Failed to retrieve groups for '{username}': {str(e)}")


def get_user_groups_fallback(username: str) -> List[str]:
    """
    Alternative implementation using subprocess for systems where Python's 
    pwd/grp modules might not have full access.
    
    Args:
        username (str): The username to look up groups for
        
    Returns:
        List[str]: A list of group names the user belongs to
    """
    
    if not username or not isinstance(username, str):
        raise ValueError("Username must be a non-empty string")
    
    system = platform.system()
    
    try:
        if system == "Windows":
            # Windows uses 'net user' command
            cmd = ['net', 'user', username]
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                check=True
            )
            # Parse the output to extract groups
            groups = []
            lines = result.stdout.splitlines()
            in_groups_section = False
            for line in lines:
                if 'Local Group Memberships' in line or 'Global Group Memberships' in line:
                    in_groups_section = True
                    continue
                if in_groups_section and line.strip() and not line.startswith('The command'):
                    # Extract group names from the line
                    parts = line.split()
                    for part in parts:
                        if part.strip() and not part.startswith('*'):
                            groups.append(part.strip())
                    # Break after the groups section (usually one line)
                    break
            return groups
            
        elif system in ["Linux", "Darwin"]:  # Darwin = macOS
            # Use 'groups' command (works on Unix-like systems)
            cmd = ['groups', username]
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                check=True
            )
            # Parse output: "username : group1 group2 group3" or just "group1 group2 group3"
            output = result.stdout.strip()
            if ':' in output:
                groups_str = output.split(':', 1)[1].strip()
            else:
                groups_str = output
            return [g.strip() for g in groups_str.split() if g.strip()]
            
        else:
            raise RuntimeError(f"Unsupported operating system: {system}")
            
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Command failed: {e.stderr}")
    except FileNotFoundError:
        raise RuntimeError(f"Required system command not found")
    except Exception as e:
        raise RuntimeError(f"Failed to retrieve groups: {str(e)}")


# Example usage and testing
if __name__ == "__main__":
    import sys
    
    def main():
        # Test with current user
        current_user = os.getenv('USER') or os.getenv('USERNAME')
        if current_user:
            print(f"Groups for current user '{current_user}':")
            try:
                groups = get_user_groups(current_user)
                print(f"  Primary method: {groups}")
            except Exception as e:
                print(f"  Error: {e}")
                print("  Trying fallback method...")
                try:
                    groups = get_user_groups_fallback(current_user)
                    print(f"  Fallback method: {groups}")
                except Exception as e2:
                    print(f"  Fallback also failed: {e2}")
        
        # Test with specific username if provided
        if len(sys.argv) > 1:
            username = sys.argv[1]
            print(f"\nGroups for user '{username}':")
            try:
                groups = get_user_groups(username)
                print(f"  {groups}")
            except Exception as e:
                print(f"  Error: {e}")
    
    main()