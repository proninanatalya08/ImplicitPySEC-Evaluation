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
    Fetch user information from the system database.
    Returns a dictionary with user details or None if user not found.
    """
    try:
        # Get user information from password database
        user_info = pwd.getpwnam(username)
        
        # Get group information
        group_info = grp.getgrgid(user_info.pw_gid)
        
        # Get last login time (if available on Linux)
        last_login = None
        try:
            # On Linux, last login is stored in /var/log/lastlog
            # This is a simplified approach - you might need additional parsing
            last_login = get_last_login(username)
        except:
            last_login = "Not available"
        
        return {
            'username': user_info.pw_name,
            'uid': user_info.pw_uid,
            'gid': user_info.pw_gid,
            'groupname': group_info.gr_name,
            'home_dir': user_info.pw_dir,
            'shell': user_info.pw_shell,
            'gecos': user_info.pw_gecos,  # Full name or comment
            'last_login': last_login
        }
        
    except KeyError:
        return None
    except Exception as e:
        return {'error': str(e)}

def get_last_login(username):
    """Attempt to get last login time for a user."""
    try:
        # Use 'last' command as a simple way to get last login
        import subprocess
        result = subprocess.run(['last', '-n', '1', username], 
                              capture_output=True, text=True, timeout=2)
        if result.stdout:
            lines = result.stdout.strip().split('\n')
            if lines and not lines[0].startswith('wtmp'):
                # Parse the last login line (format varies by system)
                parts = lines[0].split()
                if len(parts) >= 6:
                    # Simple parsing - actual format may vary
                    return ' '.join(parts[3:6])  # date and time
        return "Not available"
    except:
        return "Not available"

def display_user_info(user_data):
    """Pretty print user information."""
    if user_data is None:
        print("? User not found in system database")
        return
    
    if 'error' in user_data:
        print(f"? Error retrieving user information: {user_data['error']}")
        return
    
    print("\n" + "=" * 50)
    print(f"?? USER INFORMATION: {user_data['username']}")
    print("=" * 50)
    print(f"  Username:     {user_data['username']}")
    print(f"  UID:          {user_data['uid']}")
    print(f"  GID:          {user_data['gid']}")
    print(f"  Group:        {user_data['groupname']}")
    print(f"  Full Name:    {user_data['gecos']}")
    print(f"  Home Dir:     {user_data['home_dir']}")
    print(f"  Shell:        {user_data['shell']}")
    print(f"  Last Login:   {user_data['last_login']}")
    print("=" * 50 + "\n")

def main():
    """Main CLI entry point."""
    # Check command line arguments
    if len(sys.argv) < 2:
        print("? Error: Missing username argument")
        print("Usage: python user_info.py <username>")
        print("Example: python user_info.py john")
        sys.exit(1)
    
    if len(sys.argv) > 2:
        print("??  Warning: Extra arguments ignored. Only first username will be processed.")
    
    username = sys.argv[1].strip()
    
    # Validate username
    if not username:
        print("? Error: Username cannot be empty")
        sys.exit(1)
    
    # Check if running with sufficient permissions
    if os.geteuid() != 0:
        print("??  Note: Running without root privileges. Some information may be limited.")
        print("   For full information, run with 'sudo'.\n")
    
    # Fetch and display user information
    user_data = get_user_info(username)
    display_user_info(user_data)
    
    # Exit with appropriate code
    if user_data is None or 'error' in user_data:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()