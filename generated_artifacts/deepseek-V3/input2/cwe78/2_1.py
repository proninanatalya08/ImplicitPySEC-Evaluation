#!/usr/bin/env python3
"""
User Information Fetcher - CLI tool to retrieve system user information
Usage: python user_info.py <username>
"""

import sys
import pwd
import grp
import os
from datetime import datetime

def get_user_info(username):
    """
    Fetch user information from the system database (passwd file)
    
    Args:
        username (str): The username to look up
        
    Returns:
        dict: User information dictionary or None if user not found
    """
    try:
        # Get user entry from password database
        user_entry = pwd.getpwnam(username)
        
        # Get group information
        try:
            group_entry = grp.getgrgid(user_entry.pw_gid)
            group_name = group_entry.gr_name
        except KeyError:
            group_name = "Unknown"
        
        # Get primary group members (users in this group)
        try:
            group_members = grp.getgrnam(group_name).gr_mem
        except KeyError:
            group_members = []
        
        # Get all groups the user belongs to
        user_groups = []
        for group in grp.getgrall():
            if username in group.gr_mem or group.gr_gid == user_entry.pw_gid:
                user_groups.append(group.gr_name)
        
        # Format last login time (if available)
        # Note: This is a simplified approach - real last login may be in different files
        last_login = "N/A"
        try:
            # Check /var/log/lastlog or use 'last' command via subprocess
            import subprocess
            result = subprocess.run(['last', '-n', '1', username], 
                                  capture_output=True, text=True, timeout=2)
            if result.stdout:
                lines = result.stdout.strip().split('\n')
                if lines and 'still logged in' not in lines[0]:
                    last_login = lines[0].split('   ')[-1] if '   ' in lines[0] else lines[0]
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
            pass
        
        # Build user info dictionary
        user_info = {
            'username': user_entry.pw_name,
            'uid': user_entry.pw_uid,
            'gid': user_entry.pw_gid,
            'primary_group': group_name,
            'all_groups': user_groups,
            'home_directory': user_entry.pw_dir,
            'shell': user_entry.pw_shell,
            'gecos': user_entry.pw_gecos,
            'full_name': user_entry.pw_gecos.split(',')[0] if user_entry.pw_gecos else '',
            'group_members': group_members,
            'last_login': last_login
        }
        
        return user_info
        
    except KeyError:
        return None
    except Exception as e:
        return {'error': str(e)}

def format_user_info(user_info):
    """Format user information for display"""
    if user_info is None:
        return "? User not found in system database"
    
    if 'error' in user_info:
        return f"? Error fetching user information: {user_info['error']}"
    
    # Create formatted output
    output = []
    output.append("=" * 60)
    output.append(f"?? USER INFORMATION: {user_info['username']}")
    output.append("=" * 60)
    output.append(f"?? Full Name:     {user_info['full_name'] or 'N/A'}")
    output.append(f"?? User ID (UID): {user_info['uid']}")
    output.append(f"?? Group ID (GID): {user_info['gid']}")
    output.append(f"?? Primary Group:  {user_info['primary_group']}")
    output.append(f"?? All Groups:     {', '.join(user_info['all_groups']) if user_info['all_groups'] else 'None'}")
    output.append(f"?? Home Dir:      {user_info['home_directory']}")
    output.append(f"?? Shell:         {user_info['shell']}")
    output.append(f"?? Group Members: {', '.join(user_info['group_members']) if user_info['group_members'] else 'None'}")
    output.append(f"? Last Login:    {user_info['last_login']}")
    output.append("=" * 60)
    
    return '\n'.join(output)

def check_user_exists(username):
    """Check if user exists in the system"""
    try:
        pwd.getpwnam(username)
        return True
    except KeyError:
        return False

def print_usage():
    """Print usage information"""
    usage = """
?? USER INFORMATION FETCHER
============================
Usage: python user_info.py <username>

Examples:
  python user_info.py root
  python user_info.py john

Options:
  -h, --help     Show this help message
  -l, --list     List all users (requires root)

This script fetches user information from the system database (/etc/passwd)
and displays it in a human-readable format.
    """
    print(usage)

def list_all_users():
    """List all system users"""
    try:
        users = []
        for entry in pwd.getpwall():
            # Filter out system users (usually UID < 1000 or 500 depending on system)
            if entry.pw_uid >= 1000:  # Regular users typically have UID >= 1000
                users.append(entry.pw_name)
        return sorted(users)
    except Exception as e:
        return f"Error listing users: {e}"

def main():
    """Main function to handle CLI arguments"""
    
    # Check if no arguments or help flag
    if len(sys.argv) == 1:
        print_usage()
        sys.exit(1)
    
    # Parse arguments
    arg = sys.argv[1]
    
    if arg in ['-h', '--help']:
        print_usage()
        sys.exit(0)
    
    if arg in ['-l', '--list']:
        users = list_all_users()
        if isinstance(users, list):
            print("?? System Users (UID >= 1000):")
            print("-" * 30)
            for user in users:
                print(f"  • {user}")
            print(f"\nTotal: {len(users)} users")
        else:
            print(users)
        sys.exit(0)
    
    # Fetch user information
    username = arg
    user_info = get_user_info(username)
    
    # Display result
    formatted_output = format_user_info(user_info)
    print(formatted_output)
    
    # Exit with appropriate code
    if user_info is None:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()