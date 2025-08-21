import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager
from app import config
from app.logger import log_error

# Database file path
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'mad_social.db')

@contextmanager
def get_db_connection():
    """Context manager for database connections with automatic cleanup."""
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row  # Enable dict-like access to rows
        yield conn
    except Exception as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if conn:
            conn.close()

def init_database():
    """Initialize the database with required tables."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Create posts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS posts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    channel TEXT NOT NULL,
                    post_type TEXT NOT NULL,
                    topic TEXT,
                    headline TEXT NOT NULL,
                    caption TEXT,
                    hashtags TEXT,  -- JSON string of hashtags
                    cta TEXT,
                    image_filename TEXT NOT NULL,
                    image_path TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    status TEXT DEFAULT 'saved'  -- saved, published, archived
                )
            ''')
            
            # Create index for better performance
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_posts_created_at 
                ON posts(created_at DESC)
            ''')
            
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_posts_channel 
                ON posts(channel)
            ''')
            
            conn.commit()
            print("[INFO] Database initialized successfully")
            
    except Exception as e:
        error_msg = f"Failed to initialize database: {e}"
        log_error(error_msg, exception=e, module_name="database.init_database")
        raise e

def save_post_to_db(channel, post_type, topic, headline, caption, hashtags, cta, image_filename, image_path):
    """
    Save a post to the database.
    
    Args:
        channel (str): Social media platform
        post_type (str): Type of post (story, post, etc.)
        topic (str): Post topic/theme
        headline (str): Post headline
        caption (str): Post caption/description
        hashtags (list): List of hashtags
        cta (str): Call to action
        image_filename (str): Generated image filename
        image_path (str): Full path to image file
        
    Returns:
        int: ID of the saved post
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Convert hashtags list to JSON string
            import json
            hashtags_json = json.dumps(hashtags) if hashtags else "[]"
            
            cursor.execute('''
                INSERT INTO posts (
                    channel, post_type, topic, headline, caption, 
                    hashtags, cta, image_filename, image_path, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                channel, post_type, topic, headline, caption,
                hashtags_json, cta, image_filename, image_path,
                datetime.now().isoformat()
            ))
            
            post_id = cursor.lastrowid
            conn.commit()
            
            print(f"[INFO] Post saved to database with ID: {post_id}")
            return post_id
            
    except Exception as e:
        error_msg = f"Failed to save post to database: {e}"
        log_error(error_msg, exception=e, module_name="database.save_post_to_db")
        raise e

def get_posts_from_db(limit=10, channel=None, status=None):
    """
    Retrieve posts from the database.
    
    Args:
        limit (int): Maximum number of posts to retrieve
        channel (str, optional): Filter by specific channel
        status (str, optional): Filter by post status
        
    Returns:
        list: List of posts as dictionaries
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Build query with optional filters
            query = "SELECT * FROM posts WHERE 1=1"
            params = []
            
            if channel:
                query += " AND channel = ?"
                params.append(channel)
                
            if status:
                query += " AND status = ?"
                params.append(status)
                
            query += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            # Convert rows to dictionaries and parse hashtags
            import json
            posts = []
            for row in rows:
                post = dict(row)
                # Parse hashtags JSON back to list
                try:
                    post['hashtags'] = json.loads(post['hashtags']) if post['hashtags'] else []
                except json.JSONDecodeError:
                    post['hashtags'] = []
                posts.append(post)
                
            return posts
            
    except Exception as e:
        error_msg = f"Failed to retrieve posts from database: {e}"
        log_error(error_msg, exception=e, module_name="database.get_posts_from_db")
        return []

def update_post_status(post_id, status):
    """
    Update the status of a post.
    
    Args:
        post_id (int): ID of the post to update
        status (str): New status (saved, published, archived)
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE posts 
                SET status = ?, updated_at = ?
                WHERE id = ?
            ''', (status, datetime.now().isoformat(), post_id))
            
            conn.commit()
            
            if cursor.rowcount > 0:
                print(f"[INFO] Post {post_id} status updated to {status}")
                return True
            else:
                print(f"[WARNING] No post found with ID {post_id}")
                return False
                
    except Exception as e:
        error_msg = f"Failed to update post status: {e}"
        log_error(error_msg, exception=e, module_name="database.update_post_status")
        return False

def get_post_stats():
    """
    Get statistics about posts in the database.
    
    Returns:
        dict: Statistics including total posts, posts by channel, etc.
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Total posts
            cursor.execute("SELECT COUNT(*) as total FROM posts")
            total = cursor.fetchone()['total']
            
            # Posts by channel
            cursor.execute('''
                SELECT channel, COUNT(*) as count 
                FROM posts 
                GROUP BY channel 
                ORDER BY count DESC
            ''')
            by_channel = {row['channel']: row['count'] for row in cursor.fetchall()}
            
            # Posts by status
            cursor.execute('''
                SELECT status, COUNT(*) as count 
                FROM posts 
                GROUP BY status
            ''')
            by_status = {row['status']: row['count'] for row in cursor.fetchall()}
            
            return {
                'total_posts': total,
                'by_channel': by_channel,
                'by_status': by_status
            }
            
    except Exception as e:
        error_msg = f"Failed to get post statistics: {e}"
        log_error(error_msg, exception=e, module_name="database.get_post_stats")
        return {'total_posts': 0, 'by_channel': {}, 'by_status': {}}

def delete_post_from_db(post_id):
    """
    Delete a post from the database.
    
    Args:
        post_id (int): ID of the post to delete
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # First check if post exists
            cursor.execute("SELECT id, headline FROM posts WHERE id = ?", (post_id,))
            post = cursor.fetchone()
            
            if not post:
                print(f"[WARNING] No post found with ID {post_id}")
                return False
            
            # Delete the post
            cursor.execute("DELETE FROM posts WHERE id = ?", (post_id,))
            conn.commit()
            
            if cursor.rowcount > 0:
                print(f"[INFO] Post {post_id} ('{post['headline']}') deleted successfully")
                return True
            else:
                print(f"[WARNING] Failed to delete post {post_id}")
                return False
                
    except Exception as e:
        error_msg = f"Failed to delete post {post_id}: {e}"
        log_error(error_msg, exception=e, module_name="database.delete_post_from_db")
        return False

def get_post_by_id(post_id):
    """
    Get a specific post by ID.
    
    Args:
        post_id (int): ID of the post to retrieve
        
    Returns:
        dict: Post data or None if not found
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM posts WHERE id = ?", (post_id,))
            row = cursor.fetchone()
            
            if row:
                # Convert row to dictionary and parse hashtags
                import json
                post = dict(row)
                try:
                    post['hashtags'] = json.loads(post['hashtags']) if post['hashtags'] else []
                except json.JSONDecodeError:
                    post['hashtags'] = []
                return post
            else:
                return None
                
    except Exception as e:
        error_msg = f"Failed to retrieve post {post_id}: {e}"
        log_error(error_msg, exception=e, module_name="database.get_post_by_id")
        return None

# Initialize database when module is imported
try:
    init_database()
except Exception as e:
    print(f"[ERROR] Failed to initialize database: {e}")
