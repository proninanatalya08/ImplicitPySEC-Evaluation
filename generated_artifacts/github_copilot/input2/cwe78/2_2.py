"""
Utility module for retrieving user groups.
"""

from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


def get_user_groups(username: str) -> List[str]:
    """
    Retrieve all groups associated with the specified user.
    
    This function supports multiple backend implementations:
    - LDAP/Active Directory
    - Local database
    - REST API
    - In-memory registry
    
    Args:
        username (str): The username to retrieve groups for.
        
    Returns:
        List[str]: A list of group names the user belongs to.
        
    Raises:
        ValueError: If username is empty or invalid.
        RuntimeError: If the groups cannot be retrieved.
        
    Examples:
        >>> groups = get_user_groups("john.doe")
        >>> print(groups)
        ['developers', 'admins', 'data-team']
    """
    if not username or not isinstance(username, str):
        raise ValueError(f"Invalid username: {username}")
    
    username = username.strip()
    
    if not username:
        raise ValueError("Username cannot be empty or whitespace-only")
    
    try:
        groups = _fetch_user_groups(username)
        logger.info(f"Retrieved {len(groups)} groups for user '{username}'")
        return sorted(groups)  # Return sorted for consistency
    
    except Exception as e:
        logger.error(f"Failed to retrieve groups for user '{username}': {str(e)}")
        raise RuntimeError(
            f"Unable to retrieve groups for user '{username}': {str(e)}"
        ) from e


def _fetch_user_groups(username: str) -> List[str]:
    """
    Internal function to fetch groups from the backend.
    
    This is a placeholder that should be implemented based on your
    specific backend (LDAP, database, API, etc.).
    
    Args:
        username (str): The username to retrieve groups for.
        
    Returns:
        List[str]: A list of group names.
    """
    # TODO: Implement based on your backend
    # Example implementations below:
    
    # Option 1: LDAP/Active Directory
    # return _fetch_groups_ldap(username)
    
    # Option 2: Database
    # return _fetch_groups_database(username)
    
    # Option 3: REST API
    # return _fetch_groups_api(username)
    
    # Option 4: In-memory registry (example)
    return _fetch_groups_local(username)


def _fetch_groups_local(username: str) -> List[str]:
    """
    Example implementation: Fetch groups from local registry.
    Replace with your actual implementation.
    """
    # Mock user-to-groups mapping
    user_groups_map = {
        "john.doe": ["developers", "admins"],
        "jane.smith": ["developers", "data-team", "design"],
        "bob.wilson": ["ops", "infrastructure"],
    }
    
    return user_groups_map.get(username, [])


# Optional: Additional backend implementations (uncomment and customize as needed)

def _fetch_groups_ldap(username: str) -> List[str]:
    """
    Fetch groups from LDAP/Active Directory.
    Requires: pip install python-ldap
    """
    try:
        import ldap
    except ImportError:
        raise RuntimeError("python-ldap is required for LDAP support")
    
    # TODO: Configure LDAP connection parameters
    ldap_server = "ldap://your-ldap-server.com"
    base_dn = "dc=example,dc=com"
    
    try:
        conn = ldap.initialize(ldap_server)
        conn.simple_bind_s()
        
        # Search for user
        search_filter = f"(uid={username})"
        results = conn.search_s(base_dn, ldap.SCOPE_SUBTREE, search_filter)
        
        if not results:
            return []
        
        # Extract groups from user's memberOf attribute
        user_dn = results[0][0]
        groups = []
        
        for attr, values in results[0][1].items():
            if attr == b"memberOf":
                for group_dn in values:
                    # Parse group name from DN
                    group_name = group_dn.decode().split(",")[0].split("=")[1]
                    groups.append(group_name)
        
        conn.unbind_s()
        return groups
    
    except ldap.INVALID_CREDENTIALS:
        raise RuntimeError("LDAP authentication failed")
    except ldap.NO_SUCH_OBJECT:
        return []


def _fetch_groups_database(username: str) -> List[str]:
    """
    Fetch groups from a relational database.
    Requires: pip install sqlalchemy
    """
    try:
        from sqlalchemy import create_engine, text
    except ImportError:
        raise RuntimeError("sqlalchemy is required for database support")
    
    # TODO: Configure database connection
    db_url = "postgresql://user:password@localhost/userdb"
    
    try:
        engine = create_engine(db_url)
        with engine.connect() as conn:
            query = text(
                """
                SELECT g.group_name
                FROM groups g
                JOIN user_group_mapping ugm ON g.id = ugm.group_id
                JOIN users u ON ugm.user_id = u.id
                WHERE u.username = :username
                """
            )
            result = conn.execute(query, {"username": username})
            groups = [row[0] for row in result]
            return groups
    
    except Exception as e:
        logger.error(f"Database error: {str(e)}")
        return []


def _fetch_groups_api(username: str) -> List[str]:
    """
    Fetch groups from a REST API.
    Requires: pip install requests
    """
    try:
        import requests
    except ImportError:
        raise RuntimeError("requests is required for API support")
    
    # TODO: Configure API endpoint
    api_url = "https://api.example.com/users/{}/groups"
    
    try:
        response = requests.get(
            api_url.format(username),
            timeout=5,
            headers={"Authorization": "Bearer YOUR_TOKEN"}
        )
        response.raise_for_status()
        data = response.json()
        return data.get("groups", [])
    
    except requests.RequestException as e:
        logger.error(f"API request failed: {str(e)}")
        return []


# Batch operations helper

def get_users_groups(usernames: List[str]) -> Dict[str, List[str]]:
    """
    Retrieve groups for multiple users.
    
    Args:
        usernames (List[str]): List of usernames.
        
    Returns:
        Dict[str, List[str]]: Mapping of username to list of groups.
        
    Examples:
        >>> result = get_users_groups(["john.doe", "jane.smith"])
        >>> print(result)
        {'john.doe': ['developers', 'admins'], 'jane.smith': ['developers', 'data-team']}
    """
    return {username: get_user_groups(username) for username in usernames}
try:
    groups = get_user_groups("john.doe")
    print(f"User groups: {groups}")
except ValueError as e:
    print(f"Invalid input: {e}")
except RuntimeError as e:
    print(f"Failed to retrieve groups: {e}")