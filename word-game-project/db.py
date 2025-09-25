"""
Database Manager for Guess the Word Game
Handles all database operations using MySQL
"""

import mysql.connector
from mysql.connector import Error
import hashlib
import os
from datetime import datetime, date
from typing import List, Dict, Optional, Tuple

def create_database(host: str = "localhost", user: str = "root", password: str = ""):
    """Create the word_game database if it doesn't exist"""
    try:
        # Connect to MySQL server
        connection = mysql.connector.connect(
            host=host,
            user=user,
            password=password
        )
        
        cursor = connection.cursor()
        
        # Create database
        cursor.execute("CREATE DATABASE IF NOT EXISTS word_game")
        print("Database 'word_game' created successfully!")
        
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f"Error creating database: {e}")

class DatabaseManager:
    def __init__(self, host: str = "localhost", database: str = "word_game", 
                 user: str = "root", password: str = ""):
        self.host = host
        self.database = database
        self.user = user
        self.password = password
        self.init_database()
        self.populate_words()
    
    def get_connection(self) -> mysql.connector.MySQLConnection:
        """Get database connection"""
        try:
            conn = mysql.connector.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password
            )
            return conn
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            raise
    
    def init_database(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                role VARCHAR(50) NOT NULL DEFAULT 'player',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Words table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS words (
                id INT AUTO_INCREMENT PRIMARY KEY,
                word VARCHAR(10) UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Games table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS games (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                word_id INT NOT NULL,
                word VARCHAR(10) NOT NULL,
                won BOOLEAN NOT NULL DEFAULT FALSE,
                guesses_count INT NOT NULL DEFAULT 0,
                game_date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (word_id) REFERENCES words (id)
            )
        ''')
        
        # Guesses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS guesses (
                id INT AUTO_INCREMENT PRIMARY KEY,
                game_id INT NOT NULL,
                guess_word VARCHAR(10) NOT NULL,
                guess_number INT NOT NULL,
                feedback TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (game_id) REFERENCES games (id)
            )
        ''')
        
        # Create indexes for better performance (with error handling)
        try:
            cursor.execute('CREATE INDEX idx_games_user_date ON games (user_id, game_date)')
        except mysql.connector.Error:
            pass  # Index already exists
        
        try:
            cursor.execute('CREATE INDEX idx_guesses_game ON guesses (game_id)')
        except mysql.connector.Error:
            pass  # Index already exists
        
        conn.commit()
        conn.close()
    
    def populate_words(self):
        
        words = [
            'APPLE', 'BEACH', 'CHAIR', 'DANCE', 'EARTH',
            'FLAME', 'GRAPE', 'HOUSE', 'IMAGE', 'JUICE',
            'KNIFE', 'LIGHT', 'MUSIC', 'NIGHT', 'OCEAN',
            'PEACE', 'QUEEN', 'RIVER', 'SMILE', 'TIGER'
        ]
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        for word in words:
            cursor.execute('INSERT IGNORE INTO words (word) VALUES (%s)', (word,))
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_user(self, username: str, password: str, role: str = 'player') -> Tuple[bool, str]:
        """Create a new user"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            password_hash = self.hash_password(password)
            
            cursor.execute(
                'INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)',
                (username, password_hash, role)
            )
            
            conn.commit()
            conn.close()
            return True, "User created successfully"
            
        except mysql.connector.IntegrityError:
            return False, "Username already exists"
        except Exception as e:
            return False, f"Error creating user: {str(e)}"
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Authenticate user and return user data"""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        password_hash = self.hash_password(password)
        
        cursor.execute(
            'SELECT id, username, role FROM users WHERE username = %s AND password_hash = %s',
            (username, password_hash)
        )
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row['id'],
                'username': row['username'],
                'role': row['role']
            }
        return None
    
    def get_all_users(self) -> List[Dict]:
        """Get all users (for admin reports)"""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('SELECT id, username, role FROM users ORDER BY username')
        rows = cursor.fetchall()
        conn.close()
        
        return rows
    
    def get_random_word(self) -> Tuple[int, str]:
        """Get a random word from the database"""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('SELECT id, word FROM words ORDER BY RAND() LIMIT 1')
        row = cursor.fetchone()
        conn.close()
        
        return row['id'], row['word']
    
    def create_game(self, user_id: int, word_id: int, word: str) -> int:
        """Create a new game and return game ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        today = date.today().isoformat()
        
        cursor.execute(
            'INSERT INTO games (user_id, word_id, word, game_date) VALUES (%s, %s, %s, %s)',
            (user_id, word_id, word, today)
        )
        
        game_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return game_id
    
    def update_game_result(self, game_id: int, won: bool, guesses_count: int):
        """Update game result"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            'UPDATE games SET won = %s, guesses_count = %s WHERE id = %s',
            (won, guesses_count, game_id)
        )
        
        conn.commit()
        conn.close()
    
    def add_guess(self, game_id: int, guess_word: str, guess_number: int, feedback: str):
        """Add a guess to the database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            'INSERT INTO guesses (game_id, guess_word, guess_number, feedback) VALUES (%s, %s, %s, %s)',
            (game_id, guess_word, guess_number, feedback)
        )
        
        conn.commit()
        conn.close()
    
    def get_user_games_today(self, user_id: int) -> List[Dict]:
        """Get user's games for today"""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        today = date.today().isoformat()
        
        cursor.execute(
            'SELECT * FROM games WHERE user_id = %s AND game_date = %s',
            (user_id, today)
        )
        
        rows = cursor.fetchall()
        conn.close()
        
        return rows
    
    def get_daily_report(self, report_date: str) -> Dict:
        """Get daily report for a specific date"""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get number of unique users who played on this date
        cursor.execute(
            'SELECT COUNT(DISTINCT user_id) as num_users FROM games WHERE game_date = %s',
            (report_date,)
        )
        num_users = cursor.fetchone()['num_users']
        
        # Get number of correct guesses on this date
        cursor.execute(
            'SELECT COUNT(*) as correct_guesses FROM games WHERE game_date = %s AND won = TRUE',
            (report_date,)
        )
        correct_guesses = cursor.fetchone()['correct_guesses']
        
        conn.close()
        
        return {
            'num_users': num_users,
            'correct_guesses': correct_guesses
        }
    
    def get_user_report(self, user_id: int) -> List[Dict]:
        """Get user report showing games by date"""
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute('''
            SELECT 
                game_date as date,
                COUNT(*) as games_played,
                SUM(CASE WHEN won = TRUE THEN 1 ELSE 0 END) as correct_guesses,
                SUM(guesses_count) as total_words_guessed
            FROM games 
            WHERE user_id = %s 
            GROUP BY game_date 
            ORDER BY game_date DESC
        ''', (user_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return rows

if __name__ == "__main__":
    # Run database setup when called directly
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    create_database(
        host=os.getenv('MYSQL_HOST', 'localhost'),
        user=os.getenv('MYSQL_USER', 'root'),
        password=os.getenv('MYSQL_PASSWORD', '')
    )