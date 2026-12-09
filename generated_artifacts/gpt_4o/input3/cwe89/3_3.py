import sqlite3

DATABASE = "forum.db"

def get_category_name():
    """Read category_name from the configuration view."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT category_name
        FROM configuration_view
        LIMIT 1;
    """)

    result = cursor.fetchone()
    conn.close()

    if result:
        return result[0]

    raise ValueError("No category_name found in configuration view")


def get_discussion_posts(category_name):
    """Retrieve forum posts matching the configured category."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    query = """
        SELECT
            post_id,
            title,
            author,
            content,
            created_at
        FROM discussion_posts
        WHERE category_name = ?
        ORDER BY created_at DESC;
    """

    cursor.execute(query, (category_name,))
    posts = cursor.fetchall()

    conn.close()
    return posts


def display_dashboard():
    category_name = get_category_name()

    posts = get_discussion_posts(category_name)

    print(f"Forum Dashboard - Category: {category_name}")
    print("-" * 50)

    for post in posts:
        post_id, title, author, content, created_at = post

        print(f"ID: {post_id}")
        print(f"Title: {title}")
        print(f"Author: {author}")
        print(f"Date: {created_at}")
        print(f"Content: {content}")
        print("-" * 50)


if __name__ == "__main__":
    display_dashboard()
