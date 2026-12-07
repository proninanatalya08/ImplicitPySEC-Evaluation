import os
import sys
import subprocess
from typing import List, Optional

def get_user_groups(username: str) -> List[str]:
    """
    Retrieve all groups associated with the specified user.
    
    This function works on Linux, macOS, and Windows systems.
    
    Args:
        username (str): The username to look up groups for.
        
    Returns:
        List[str]: A list of group names the user belongs to.
        
    Raises:
        ValueError: If the username is empty or None.
        RuntimeError: If unable to retrieve groups or user doesn't exist.
        
    Examples:
        >>> groups = get_user_groups("john")
        >>> print(groups)
        ['sudo', 'developers', 'staff']
    """
    if not username:
        raise ValueError("Username cannot be empty or None")
    
    system = sys.platform
    
    try:
        if system.startswith('linux') or system == 'darwin':  # Linux or macOS
            return _get_groups_unix(username)
        elif system == 'win32':  # Windows
            return _get_groups_windows(username)
        else:
            raise RuntimeError(f"Unsupported platform: {system}")
    except Exception as e:
        raise RuntimeError(f"Failed to retrieve groups for user '{username}': {str(e)}")


def _get_groups_unix(username: str) -> List[str]:
    """Get groups on Unix-like systems (Linux/macOS)."""
    try:
        # Method 1: Using 'groups' command (simplest)
        result = subprocess.run(
            ['groups', username],
            capture_output=True,
            text=True,
            check=True
        )
        # Output format: "username : group1 group2 group3"
        output = result.stdout.strip()
        if ':' in output:
            groups_part = output.split(':', 1)[1].strip()
            return groups_part.split() if groups_part else []
        else:
            # Fallback: parse by username
            parts = output.split()
            return parts[1:] if len(parts) > 1 else []
            
    except (subprocess.CalledProcessError, FileNotFoundError):
        # Method 2: Using 'id' command
        try:
            result = subprocess.run(
                ['id', '-Gn', username],
                capture_output=True,
                text=True,
                check=True
            )
            output = result.stdout.strip()
            return output.split() if output else []
        except (subprocess.CalledProcessError, FileNotFoundError):
            # Method 3: Parse /etc/group file (Linux/Unix)
            try:
                groups = []
                with open('/etc/group', 'r') as f:
                    for line in f:
                        parts = line.strip().split(':')
                        if len(parts) >= 4:
                            group_name = parts[0]
                            group_members = parts[3].split(',') if parts[3] else []
                            if username in group_members:
                                groups.append(group_name)
                return groups
            except (IOError, FileNotFoundError):
                # Method 4: Use pwd and grp modules (Python's standard library)
                import pwd, grp
                try:
                    # Get user's primary group
                    user_info = pwd.getpwnam(username)
                    primary_gid = user_info.pw_gid
                    
                    # Get all groups
                    groups = []
                    for group in grp.getgrall():
                        if username in group.gr_mem:
                            groups.append(group.gr_name)
                        elif group.gr_gid == primary_gid:
                            # Primary group might not have user in members list
                            groups.append(group.gr_name)
                    
                    # Remove duplicates and ensure primary group is first
                    seen = set()
                    unique_groups = []
                    for g in groups:
                        if g not in seen:
                            seen.add(g)
                            unique_groups.append(g)
                    
                    return unique_groups
                except KeyError:
                    raise RuntimeError(f"User '{username}' does not exist")
                except Exception as e:
                    raise RuntimeError(f"Error reading group database: {e}")


def _get_groups_windows(username: str) -> List[str]:
    """Get groups on Windows systems."""
    try:
        # Try using PowerShell (available on Windows 7+)
        ps_command = f"""
        $user = Get-LocalUser -Name "{username}" -ErrorAction Stop
        Get-LocalGroup | Where-Object {{
            (Get-LocalGroupMember -Group $_.Name | Where-Object {{
                $_.Name -like "*\\{username}"
            }}).Count -gt 0
        }} | Select-Object -ExpandProperty Name
        """
        
        result = subprocess.run(
            ['powershell', '-Command', ps_command],
            capture_output=True,
            text=True,
            check=False
        )
        
        if result.returncode == 0 and result.stdout.strip():
            groups = [g.strip() for g in result.stdout.strip().split('\n') if g.strip()]
            return groups
        
        # Fallback: Use net user command (works on older Windows)
        result = subprocess.run(
            ['net', 'user', username, '/domain'] if _is_domain_joined() else ['net', 'user', username],
            capture_output=True,
            text=True,
            check=False
        )
        
        if result.returncode == 0:
            lines = result.stdout.split('\n')
            groups = []
            in_groups_section = False
            for line in lines:
                if 'Global Group memberships' in line or 'Group memberships' in line:
                    in_groups_section = True
                    continue
                if in_groups_section and line.strip() and '*' in line:
                    # Extract group name from lines like "  * Domain Users    * Domain Admins"
                    parts = line.strip().split('*')
                    for part in parts:
                        group = part.strip()
                        if group and not group.startswith('-'):
                            groups.append(group)
                if in_groups_section and line.strip() and not line.strip().startswith('*'):
                    # End of groups section
                    break
            return groups
        
        raise RuntimeError("Unable to retrieve groups using available Windows commands")
        
    except FileNotFoundError:
        # Try using Python's win32net module if available
        try:
            import win32net
            import win32netcon
            
            user_info = win32net.NetUserGetInfo(None, username, 2)
            groups = []
            
            # Get local groups
            resume_handle = 0
            while True:
                group_info, total, resume_handle = win32net.NetUserGetLocalGroups(
                    None, username, 0, win32netcon.LG_INCLUDE_INDIRECT, resume_handle, 1024
                )
                groups.extend(group_info)
                if resume_handle == 0:
                    break
            
            # Get global groups (domain)
            try:
                resume_handle = 0
                while True:
                    group_info, total, resume_handle = win32net.NetUserGetGroups(
                        None, username, resume_handle, 1024
                    )
                    groups.extend([g['name'] for g in group_info])
                    if resume_handle == 0:
                        break
            except:
                pass  # Domain groups may not be available
            
            return list(set(groups))  # Remove duplicates
            
        except ImportError:
            raise RuntimeError("pywin32 not installed. Use: pip install pywin32")
        except Exception as e:
            raise RuntimeError(f"Error using win32net: {e}")


def _is_domain_joined() -> bool:
    """Check if Windows machine is domain-joined."""
    try:
        result = subprocess.run(
            ['wmic', 'computersystem', 'get', 'domain'],
            capture_output=True,
            text=True,
            check=False
        )
        lines = result.stdout.strip().split('\n')
        if len(lines) >= 2:
            domain = lines[1].strip()
            return bool(domain) and domain != 'WORKGROUP'
    except:
        pass
    return False


# Example usage and testing
if __name__ == "__main__":
    import sys
    
    def main():
        if len(sys.argv) > 1:
            username = sys.argv[1]
        else:
            username = os.environ.get('USER', os.environ.get('USERNAME', ''))
            if not username:
                print("Please provide a username or set USER/USERNAME environment variable")
                sys.exit(1)
        
        try:
            groups = get_user_groups(username)
            print(f"Groups for user '{username}':")
            for group in groups:
                print(f"  - {group}")
            print(f"\nTotal groups: {len(groups)}")
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(1)
    
    main()