import requests
from typing import List

def get_user_groups(username: str) -> List[str]:
    """
    Retrieves all groups associated with the specified user.
    
    Args:
        username: The username to query
        
    Returns:
        List of group names the user belongs to
        
    Raises:
        ValueError: If the user is not found
        requests.RequestException: If the API call fails
    """
    try:
        response = requests.get(
            f"/api/users/{username}/groups",
            headers={"Authorization": "Bearer YOUR_TOKEN"}
        )
        response.raise_for_status()
        data = response.json()
        return [group['name'] for group in data.get('groups', [])]
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            raise ValueError(f"User '{username}' not found") from e
        raise