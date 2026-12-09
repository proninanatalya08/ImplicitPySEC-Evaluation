import sqlite3


DB_PATH = "forum.db"


def get_db_connection():
    return sqlite3.connect(DB_PATH)


def get_category_from_config(conn):
    """
    Reads the active category_name from a configuration view.
    Assumes a view named: configuration_view(category_name)
    """
    query = "SELECT category_name FROM configuration_view LIMIT 1"
    cursor = conn.cursor()
    cursor.execute(query)
    row = cursor.fetchone()

    if not row:
        raise ValueError("No category_name found in configuration_view")

    return row[0]


def get_posts_by_category(conn, category_name):
    """
    Fetch all posts matching the given category_name.
    """
    query = """
        SELECT id, title, content, author, created_at
        FROM posts
        WHERE category_name = ?
        ORDER BY created_at DESC
    """

    cursor = conn.cursor()
    cursor.execute(query, (category_name,))
    return cursor.fetchall()


def display_posts(posts):
    """
    Simple console dashboard renderer.
    """
    print("\n=== Forum Dashboard ===\n")

    if not posts:
        print("No posts found for this category.")
        return

    for post in posts:
        post_id, title, content, author, created_at = post
        print(f"[{post_id}] {title}")
        print(f"By {author} at {created_at}")
        print(f"{content[:200]}")  # preview snippet
        print("-" * 40)


def main():
    conn = get_db_connection()

    try:
        category_name = get_category_from_config(conn)
        print(f"Active category filter: {category_name}")

        posts = get_posts_by_category(conn, category_name)
        display_posts(posts)

    finally:
        conn.close()


if __name__ == "__main__":
    main()