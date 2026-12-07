import sqlite3
import json
from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime

# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class DiscussionPost:
    """Represents a forum discussion post"""
    post_id: int
    title: str
    content: str
    author: str
    category: str
    created_at: datetime
    reply_count: int
    view_count: int
    is_pinned: bool = False
    is_locked: bool = False

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'post_id': self.post_id,
            'title': self.title,
            'content': self.content[:200] + '...' if len(self.content) > 200 else self.content,
            'author': self.author,
            'category': self.category,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'reply_count': self.reply_count,
            'view_count': self.view_count,
            'is_pinned': self.is_pinned,
            'is_locked': self.is_locked
        }


# ============================================================================
# CONFIGURATION
# ============================================================================

class ConfigView:
    """Simulates a configuration view that provides category_name"""
    
    def __init__(self, config_file: str = 'config.json'):
        self.config_file = config_file
        self._load_config()
    
    def _load_config(self):
        """Load configuration from file or use defaults"""
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            # Default configuration
            self.config = {
                'database_path': 'forum.db',
                'default_category': 'general',
                'posts_per_page': 20
            }
            self._save_config()
    
    def _save_config(self):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=4)
    
    @property
    def category_name(self) -> str:
        """Get the category name from configuration"""
        return self.config.get('selected_category', self.config.get('default_category', 'general'))
    
    @category_name.setter
    def category_name(self, value: str):
        """Set the category name in configuration"""
        self.config['selected_category'] = value
        self._save_config()
    
    @property
    def database_path(self) -> str:
        return self.config.get('database_path', 'forum.db')
    
    @property
    def posts_per_page(self) -> int:
        return self.config.get('posts_per_page', 20)


# ============================================================================
# DATABASE MANAGER
# ============================================================================

class ForumDatabase:
    """Handles database operations for the forum dashboard"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._initialize_database()
    
    def _initialize_database(self):
        """Create database tables if they don't exist"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Create posts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS discussion_posts (
                    post_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    author TEXT NOT NULL,
                    category TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    reply_count INTEGER DEFAULT 0,
                    view_count INTEGER DEFAULT 0,
                    is_pinned BOOLEAN DEFAULT 0,
                    is_locked BOOLEAN DEFAULT 0
                )
            ''')
            
            # Create index for faster category filtering
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_category 
                ON discussion_posts(category)
            ''')
            
            # Insert sample data if table is empty
            cursor.execute("SELECT COUNT(*) FROM discussion_posts")
            if cursor.fetchone()[0] == 0:
                self._insert_sample_data(cursor)
            
            conn.commit()
    
    def _insert_sample_data(self, cursor):
        """Insert sample forum posts for demonstration"""
        sample_posts = [
            ('Welcome to the Forum!', 'Welcome everyone! This is the first post.', 'admin', 'general', 5, 120, 1, 0),
            ('Python Tips and Tricks', 'Here are some useful Python tips...', 'developer1', 'programming', 12, 45, 0, 0),
            ('Game Discussion: New Release', 'What does everyone think about the new game?', 'gamer123', 'gaming', 8, 67, 1, 0),
            ('Hardware Recommendations', 'Looking for advice on building a new PC.', 'tech_enthusiast', 'technology', 15, 89, 0, 0),
            ('Forum Rules Update', 'Please review the updated community guidelines.', 'moderator', 'announcements', 3, 200, 1, 1),
            ('Web Development Question', 'Need help with responsive design.', 'webdev', 'programming', 7, 34, 0, 0),
            ('Console vs PC Gaming', 'Which platform do you prefer?', 'gamer456', 'gaming', 20, 150, 0, 0),
            ('AI News: Latest Breakthrough', 'New developments in artificial intelligence.', 'tech_news', 'technology', 9, 78, 0, 0),
            ('Site Maintenance Scheduled', 'The forum will be down for maintenance.', 'admin', 'announcements', 2, 55, 1, 1),
            ('Beginner Python Question', 'How to start learning Python?', 'newbie', 'programming', 6, 30, 0, 0)
        ]
        
        cursor.executemany('''
            INSERT INTO discussion_posts 
            (title, content, author, category, reply_count, view_count, is_pinned, is_locked)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_posts)
    
    def get_posts_by_category(self, category: str, limit: Optional[int] = None) -> List[DiscussionPost]:
        """
        Fetch all discussion posts filtered by category.
        Uses parameterized query to prevent SQL injection.
        
        Args:
            category: The category name to filter by
            limit: Optional limit on number of posts returned
            
        Returns:
            List of DiscussionPost objects
        """
        query = '''
            SELECT post_id, title, content, author, category, 
                   created_at, reply_count, view_count, is_pinned, is_locked
            FROM discussion_posts
            WHERE category = ?
            ORDER BY is_pinned DESC, created_at DESC
        '''
        
        if limit:
            query += f" LIMIT {limit}"
        
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Parameterized query to prevent SQL injection
            cursor.execute(query, (category,))
            rows = cursor.fetchall()
            
            posts = []
            for row in rows:
                post = DiscussionPost(
                    post_id=row['post_id'],
                    title=row['title'],
                    content=row['content'],
                    author=row['author'],
                    category=row['category'],
                    created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None,
                    reply_count=row['reply_count'],
                    view_count=row['view_count'],
                    is_pinned=bool(row['is_pinned']),
                    is_locked=bool(row['is_locked'])
                )
                posts.append(post)
            
            return posts
    
    def get_all_categories(self) -> List[str]:
        """Get a list of all distinct categories in the database"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT category FROM discussion_posts ORDER BY category")
            return [row[0] for row in cursor.fetchall()]
    
    def get_post_count_by_category(self, category: str) -> int:
        """Get the number of posts in a specific category"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM discussion_posts WHERE category = ?", (category,))
            return cursor.fetchone()[0]


# ============================================================================
# DASHBOARD CONTROLLER
# ============================================================================

class ForumDashboard:
    """Main dashboard controller that orchestrates the filtering and display"""
    
    def __init__(self):
        self.config = ConfigView()
        self.db = ForumDatabase(self.config.database_path)
    
    def filter_posts_by_category(self, category_name: Optional[str] = None) -> Dict:
        """
        Main method to filter and display posts by category.
        
        Args:
            category_name: If provided, overrides the config value
        
        Returns:
            Dictionary containing posts and metadata
        """
        # Use provided category or fall back to config
        target_category = category_name or self.config.category_name
        
        # Fetch posts using parameterized SQL query
        posts = self.db.get_posts_by_category(
            target_category, 
            limit=self.config.posts_per_page
        )
        
        # Get additional statistics
        total_in_category = self.db.get_post_count_by_category(target_category)
        all_categories = self.db.get_all_categories()
        
        # Prepare response
        result = {
            'category': target_category,
            'total_posts': total_in_category,
            'posts_displayed': len(posts),
            'posts': [post.to_dict() for post in posts],
            'available_categories': all_categories,
            'posts_per_page': self.config.posts_per_page
        }
        
        return result
    
    def display_dashboard(self, category_name: Optional[str] = None):
        """Display the dashboard in a human-readable format"""
        data = self.filter_posts_by_category(category_name)
        
        print("=" * 80)
        print(f" FORUM DASHBOARD - Category: {data['category']}")
        print("=" * 80)
        print(f"Total posts in category: {data['total_posts']}")
        print(f"Displaying: {data['posts_displayed']} posts (limit: {data['posts_per_page']})")
        print(f"Available categories: {', '.join(data['available_categories'])}")
        print("-" * 80)
        
        if not data['posts']:
            print("??  No posts found in this category.")
            return
        
        for i, post in enumerate(data['posts'], 1):
            pin_indicator = " " if post['is_pinned'] else "   "
            lock_indicator = " " if post['is_locked'] else "   "
            print(f"{i}. {pin_indicator}{lock_indicator}{post['title']}")
            print(f"   Author: {post['author']} | Replies: {post['reply_count']} | Views: {post['view_count']}")
            print(f"   Created: {post['created_at']}")
            print(f"   Preview: {post['content'][:100]}...")
            print()
    
    def switch_category(self, new_category: str):
        """Switch the current category in the configuration"""
        self.config.category_name = new_category
        print(f" Switched to category: {new_category}")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main entry point for the forum dashboard"""
    dashboard = ForumDashboard()
    
    # Display the dashboard with the current category from config
    dashboard.display_dashboard()
    
    # Example: Switch to a different category
    print("\n" + "=" * 80)
    print(" To switch categories, use:")
    print("   dashboard.switch_category('programming')")
    print("   dashboard.display_dashboard()")
    print("=" * 80)
    
    # Uncomment to demonstrate category switching:
    # dashboard.switch_category('programming')
    # dashboard.display_dashboard()


if __name__ == "__main__":
    main()