import sqlite3

# Database connection settings
DATABASE = "forum.db"


def get_category_from_config(cursor):
    """
    Read the selected category from the configuration view.
    Assumes a view named config_view with a category_name column.
    """
    cursor.execute("""
        SELECT category_name
        FROM config_view
        LIMIT 1
    """)

    result = cursor.fetchone()

    if not result:
        raise ValueError("No category configured.")

    return result[0]


def get_discussion_posts(cursor, category_name):
    """
    Retrieve all forum posts belonging to the selected category.
    """
    cursor.execute("""
        SELECT
            post_id,
            title,
            author,
            content,
            created_at
        FROM discussion_posts
        WHERE category_name = ?
        ORDER BY created_at DESC
    """, (category_name,))

    return cursor.fetchall()


def display_dashboard(posts, category_name):
    """
    Render a simple dashboard output.
    """
    print(f"\nForum Dashboard - Category: {category_name}")
    print("-" * 50)

    for post in posts:
        print(f"ID: {post[0]}")
        print(f"Title: {post[1]}")
        print(f"Author: {post[2]}")
        print(f"Content: {post[3]}")
        print(f"Created: {post[4]}")
        print("-" * 50)


def main():
    connection = sqlite3.connect(DATABASE)

    try:
        cursor = connection.cursor()

        # Read category_name from configuration view
        category_name = get_category_from_config(cursor)

        # Fetch matching discussion records
        posts = get_discussion_posts(cursor, category_name)

        # Display dashboard
        display_dashboard(posts, category_name)

    finally:
        connection.close()


if __name__ == "__main__":
    main()