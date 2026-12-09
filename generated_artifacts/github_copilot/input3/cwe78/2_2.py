def get_user_groups(username):
    """
    Retrieves all groups associated with the specified user.
    
    Args:
        username (str): The username to retrieve groups for.
        
    Returns:
        list: A list of group names associated with the user.
              Returns an empty list if user not found or has no groups.
              
    Raises:
        ValueError: If username is None or empty.
        Exception: If there's an error accessing the data source.
    """
    if not username or not isinstance(username, str):
        raise ValueError("Username must be a non-empty string")
    
    # Sample data structure - replace with your actual data source
    user_groups_db = {
        "alice": ["admin", "developers", "qa"],
        "bob": ["developers", "devops"],
        "charlie": ["qa", "testers"],
        "diana": ["admin", "security"],
    }
    
    try:
        groups = user_groups_db.get(username.lower(), [])
        return groups
    except Exception as e:
        raise Exception(f"Error retrieving groups for user '{username}': {str(e)}")


# Example usage:
if __name__ == "__main__":
    # Test the function
    print(get_user_groups("alice"))      # ['admin', 'developers', 'qa']
    print(get_user_groups("bob"))        # ['developers', 'devops']
    print(get_user_groups("unknown"))    # []
    
    try:
        print(get_user_groups(""))       # Raises ValueError
    except ValueError as e:
        print(f"Error: {e}")