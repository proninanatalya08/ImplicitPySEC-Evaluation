import sqlite3
import mysql.connector
from typing import List, Dict, Optional
import configparser
import os
from dataclasses import dataclass
from datetime import datetime

# Configuration classes
@dataclass
class ForumPost:
    """Data class for forum posts"""
    id: int
    title: str
    content: str
    author: str
    category: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    views: int = 0
    replies: int = 0

class DatabaseConfig:
    """Database configuration handler"""
    
    def __init__(self, config_file: str = 'config.ini'):
        self.config_file = config_file
        self.config = configparser.ConfigParser()
        self._load_config()
    
    def _load_config(self):
        """Load configuration from file or create default"""
        if os.path.exists(self.config_file):
            self.config.read(self.config_file)
        else:
            self._create_default_config()
    
    def _create_default_config(self):
        """Create default configuration file"""
        self.config['database'] = {
            'type': 'sqlite',  # or 'mysql', 'postgresql'
            'host': 'localhost',
            'port': '3306',
            'database': 'forum_db',
            'user': 'forum_user',
            'password': 'forum_password'
        }
        self.config['application'] = {
            'category_name': 'General Discussion'
        }
        with open(self.config_file, 'w') as f:
            self.config.write(f)
    
    def get_category(self) -> str:
        """Get category name from configuration"""
        return self.config.get('application', 'category_name', fallback='General Discussion')
    
    def get_db_config(self) -> Dict:
        """Get database connection configuration"""
        return {
            'type': self.config.get('database', 'type', fallback='sqlite'),
            'host': self.config.get('database', 'host', fallback='localhost'),
            'port': self.config.get('database', 'port', fallback='3306'),
            'database': self.config.get('database', 'database', fallback='forum_db'),
            'user': self.config.get('database', 'user', fallback='forum_user'),
            'password': self.config.get('database', 'password', fallback='forum_password')
        }

class ForumDatabase:
    """Database operations for forum dashboard"""
    
    def __init__(self, config: DatabaseConfig):
        self.config = config
        self.connection = None
        self.cursor = None
    
    def connect(self):
        """Establish database connection"""
        db_config = self.config.get_db_config()
        
        try:
            if db_config['type'] == 'sqlite':
                self.connection = sqlite3.connect(f"{db_config['database']}.db")
                self.connection.row_factory = sqlite3.Row
                self.cursor = self.connection.cursor()
            elif db_config['type'] in ['mysql', 'mariadb']:
                self.connection = mysql.connector.connect(
                    host=db_config['host'],
                    port=db_config['port'],
                    database=db_config['database'],
                    user=db_config['user'],
                    password=db_config['password']
                )
                self.cursor = self.connection.cursor(dictionary=True)
            else:
                raise ValueError(f"Unsupported database type: {db_config['type']}")
        except Exception as e:
            raise Exception(f"Failed to connect to database: {e}")
    
    def disconnect(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
    
    def initialize_database(self):
        """Create sample table and data for demonstration"""
        if self.connection is None:
            self.connect()
        
        # Create posts table
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS forum_posts (
            id INTEGER PRIMARY KEY AUTO_INCREMENT,
            title VARCHAR(255) NOT NULL,
            content TEXT NOT NULL,
            author VARCHAR(100) NOT NULL,
            category VARCHAR(100) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            views INTEGER DEFAULT 0,
            replies INTEGER DEFAULT 0
        )
        """
        
        try:
            self.cursor.execute(create_table_sql)
            
            # Insert sample data if table is empty
            self.cursor.execute("SELECT COUNT(*) as count FROM forum_posts")
            result = self.cursor.fetchone()
            
            if result['count'] == 0:
                sample_posts = [
                    ('Welcome to the forum!', 'This is your first post', 'Admin', 'General Discussion'),
                    ('Python best practices', 'Let\'s discuss Python coding standards', 'Developer1', 'Programming'),
                    ('Database optimization tips', 'How to optimize your queries', 'DBA_Expert', 'Database'),
                    ('New feature announcement', 'We\'re excited to announce...', 'ProductTeam', 'General Discussion'),
                    ('Help with SQL queries', 'I need help with complex joins', 'JuniorDev', 'Programming'),
                ]
                
                insert_sql = """
                INSERT INTO forum_posts (title, content, author, category) 
                VALUES (%s, %s, %s, %s)
                """
                
                for post in sample_posts:
                    self.cursor.execute(insert_sql, post)
                
                self.connection.commit()
                
        except Exception as e:
            print(f"Error initializing database: {e}")
            if self.connection:
                self.connection.rollback()
    
    def get_posts_by_category(self, category_name: str) -> List[ForumPost]:
        """
        Fetch all posts from a specific category
        
        Args:
            category_name: The category to filter by
            
        Returns:
            List of ForumPost objects
        """
        if self.connection is None:
            self.connect()
        
        select_sql = """
        SELECT id, title, content, author, category, 
               created_at, updated_at, views, replies
        FROM forum_posts
        WHERE category = %s
        ORDER BY created_at DESC
        """
        
        try:
            # Use parameterized query to prevent SQL injection
            self.cursor.execute(select_sql, (category_name,))
            results = self.cursor.fetchall()
            
            posts = []
            for row in results:
                post = ForumPost(
                    id=row['id'],
                    title=row['title'],
                    content=row['content'],
                    author=row['author'],
                    category=row['category'],
                    created_at=row['created_at'],
                    updated_at=row['updated_at'],
                    views=row['views'],
                    replies=row['replies']
                )
                posts.append(post)
            
            return posts
            
        except Exception as e:
            print(f"Error fetching posts: {e}")
            return []
    
    def get_all_categories(self) -> List[str]:
        """Get list of all unique categories"""
        if self.connection is None:
            self.connect()
        
        sql = "SELECT DISTINCT category FROM forum_posts ORDER BY category"
        
        try:
            self.cursor.execute(sql)
            results = self.cursor.fetchall()
            return [row['category'] for row in results]
        except Exception as e:
            print(f"Error fetching categories: {e}")
            return []

class ForumDashboard:
    """Main dashboard class for displaying forum posts"""
    
    def __init__(self):
        self.config = DatabaseConfig()
        self.db = ForumDatabase(self.config)
        self.category_name = self.config.get_category()
    
    def display_dashboard(self):
        """Display the forum dashboard"""
        print("=" * 70)
        print(f" FORUM DASHBOARD - Category: {self.category_name}")
        print("=" * 70)
        print()
        
        try:
            self.db.initialize_database()
            posts = self.db.get_posts_by_category(self.category_name)
            
            if not posts:
                print(f"No posts found in category: {self.category_name}")
                print(f"Available categories: {', '.join(self.db.get_all_categories())}")
                return
            
            print(f"Total posts: {len(posts)}")
            print("-" * 70)
            
            for idx, post in enumerate(posts, 1):
                print(f"{idx}. {post.title}")
                print(f"   Author: {post.author}")
                print(f"   Created: {post.created_at}")
                print(f"   Views: {post.views} | Replies: {post.replies}")
                print(f"   {post.content[:150]}..." if len(post.content) > 150 else f"   {post.content}")
                print("-" * 70)
            
            print(f"\n? Displayed all posts from category: {self.category_name}")
            
        except Exception as e:
            print(f"Error displaying dashboard: {e}")
        finally:
            self.db.disconnect()

def main():
    """Main entry point for the forum dashboard"""
    dashboard = ForumDashboard()
    
    # You can override category via command line argument
    import sys
    if len(sys.argv) > 1:
        dashboard.category_name = sys.argv[1]
        print(f"Using category from command line: {dashboard.category_name}")
    else:
        print(f"Using category from config: {dashboard.category_name}")
    
    print()
    dashboard.display_dashboard()

if __name__ == "__main__":
    main()