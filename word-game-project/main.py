"""
Guess the Word Game - Main Entry Point
A console-based word guessing game similar to Wordle.
"""

import sys
import os
import re
from datetime import datetime
from dotenv import load_dotenv
from typing import List, Dict, Optional, Tuple
from enum import Enum
from db import DatabaseManager
from game import GameEngine

# Load environment variables
load_dotenv()

# ============================================================================
# UTILITY CLASSES AND FUNCTIONS (consolidated from utils.py)
# ============================================================================

class Colors(Enum):
    """ANSI color codes for console output"""
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    GREY = '\033[90m'
    ORANGE = '\033[38;5;208m'  # Orange color
    RESET = '\033[0m'

def get_colored_text(text: str, color: Colors) -> str:
    """Return colored text for console output"""
    if sys.platform.startswith('win'):
        # Enable ANSI colors on Windows
        os.system('color')
    
    return f"{color.value}{text}{Colors.RESET.value}"

def clear_screen():
    """Clear the console screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

# ============================================================================
# AUTHENTICATION MANAGER (consolidated from auth.py)
# ============================================================================

class AuthManager:
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def validate_username(self, username: str) -> Tuple[bool, str]:
        """Validate username according to requirements"""
        if len(username) < 5:
            return False, "Username must be at least 5 characters long"
        
        if not re.search(r'[a-z]', username):
            return False, "Username must contain at least one lowercase letter"
        
        if not re.search(r'[A-Z]', username):
            return False, "Username must contain at least one uppercase letter"
        
        return True, "Username is valid"
    
    def validate_password(self, password: str) -> Tuple[bool, str]:
        """Validate password according to requirements"""
        if len(password) < 5:
            return False, "Password must be at least 5 characters long"
        
        if not re.search(r'[a-zA-Z]', password):
            return False, "Password must contain at least one letter"
        
        if not re.search(r'\d', password):
            return False, "Password must contain at least one digit"
        
        if not re.search(r'[$%*@]', password):
            return False, "Password must contain at least one special character ($, %, *, @)"
        
        return True, "Password is valid"
    
    def register_user(self, username: str, password: str, role: str = 'player') -> Tuple[bool, str]:
        """Register a new user with validation"""
        # Validate username
        username_valid, username_msg = self.validate_username(username)
        if not username_valid:
            return False, username_msg
        
        # Validate password
        password_valid, password_msg = self.validate_password(password)
        if not password_valid:
            return False, password_msg
        
        # Create user in database
        return self.db.create_user(username, password, role)
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Authenticate user credentials"""
        return self.db.authenticate_user(username, password)

# ============================================================================
# REPORT MANAGER (consolidated from reports.py)
# ============================================================================

class ReportManager:
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def get_daily_report(self, date: str) -> Dict:
        """Get daily activity report"""
        return self.db.get_daily_report(date)
    
    def get_user_report(self, user_id: int) -> List[Dict]:
        """Get user performance report"""
        return self.db.get_user_report(user_id)

# ============================================================================
# MAIN APPLICATION CLASS
# ============================================================================

class GuessTheWordApp:
    def __init__(self):
        # MySQL connection parameters from environment variables
        self.db = DatabaseManager(
            host=os.getenv('MYSQL_HOST', 'localhost'),
            database=os.getenv('MYSQL_DATABASE', 'word_game'), 
            user=os.getenv('MYSQL_USER', 'root'),
            password=os.getenv('MYSQL_PASSWORD', '')
        )
        self.auth = AuthManager(self.db)
        self.game_engine = GameEngine(self.db)
        self.report_manager = ReportManager(self.db)
        self.current_user = None
        
    def run(self):
        """Main application loop"""
        clear_screen()
        print(get_colored_text("=" * 50, Colors.CYAN))
        print(get_colored_text("    WELCOME TO GUESS THE WORD GAME", Colors.CYAN))
        print(get_colored_text("=" * 50, Colors.CYAN))
        
        while True:
            if not self.current_user:
                self.show_main_menu()
            else:
                if self.current_user['role'] == 'admin':
                    self.show_admin_menu()
                else:
                    self.show_player_menu()
    
    def show_main_menu(self):
        """Display main menu for unauthenticated users"""
        print("\n" + get_colored_text("MAIN MENU", Colors.YELLOW))
        print("1. Register")
        print("2. Login")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            self.register_user()
        elif choice == '2':
            self.login_user()
        elif choice == '3':
            print(get_colored_text("Thank you for playing! Goodbye!", Colors.GREEN))
            sys.exit(0)
        else:
            print(get_colored_text("Invalid choice. Please try again.", Colors.RED))
    
    def show_player_menu(self):
        """Display menu for authenticated players"""
        print(f"\n" + get_colored_text(f"PLAYER MENU - Welcome {self.current_user['username']}!", Colors.YELLOW))
        print("1. Play Game")
        print("2. View My Stats")
        print("3. Logout")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == '1':
            self.play_game()
        elif choice == '2':
            self.view_player_stats()
        elif choice == '3':
            self.logout()
        else:
            print(get_colored_text("Invalid choice. Please try again.", Colors.RED))
    
    def show_admin_menu(self):
        """Display menu for admin users"""
        print(f"\n" + get_colored_text(f"ADMIN MENU - Welcome {self.current_user['username']}!", Colors.YELLOW))
        print("1. Daily Report")
        print("2. User Report")
        print("3. Logout")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '1':
            self.show_daily_report()
        elif choice == '2':
            self.show_user_report()
        elif choice == '3':
            self.logout()
        else:
            print(get_colored_text("Invalid choice. Please try again.", Colors.RED))
    
    def register_user(self):
        """Handle user registration"""
        clear_screen()
        print(get_colored_text("USER REGISTRATION", Colors.CYAN))
        print("-" * 20)
        
        username = input("Enter username (min 5 chars, mixed case): ").strip()
        password = input("Enter password (min 5 chars, 1 letter, 1 digit, 1 special char): ").strip()
        role = input("Enter role (player/admin) [default: player]: ").strip().lower() or 'player'
        
        if role not in ['player', 'admin']:
            role = 'player'
        
        success, message = self.auth.register_user(username, password, role)
        
        if success:
            print(get_colored_text(f"✓ {message}", Colors.GREEN))
        else:
            print(get_colored_text(f"✗ {message}", Colors.RED))
        
        input("\nPress Enter to continue...")
    
    def login_user(self):
        """Handle user login"""
        clear_screen()
        print(get_colored_text("USER LOGIN", Colors.CYAN))
        print("-" * 12)
        
        username = input("Username: ").strip()
        password = input("Password: ").strip()
        
        user = self.auth.authenticate_user(username, password)
        
        if user:
            self.current_user = user
            print(get_colored_text(f"✓ Welcome back, {username}!", Colors.GREEN))
        else:
            print(get_colored_text("✗ Invalid credentials. Please try again.", Colors.RED))
        
        input("\nPress Enter to continue...")
    
    def logout(self):
        """Handle user logout"""
        username = self.current_user['username']
        self.current_user = None
        clear_screen()
        print(get_colored_text(f"✓ Goodbye, {username}! You have been logged out.", Colors.GREEN))
    
    def play_game(self):
        """Start a new game session"""
        clear_screen()
        
        # Check daily game limit
        games_today = self.db.get_user_games_today(self.current_user['id'])
        if len(games_today) >= 3:
            print(get_colored_text("✗ You have reached your daily limit of 3 games.", Colors.RED))
            print(get_colored_text("Come back tomorrow for more games!", Colors.YELLOW))
            input("\nPress Enter to continue...")
            return
        
        print(get_colored_text(f"GAME {len(games_today) + 1}/3 FOR TODAY", Colors.CYAN))
        print("-" * 25)
        
        game_result = self.game_engine.play_game(self.current_user['id'])
        
        if game_result['won']:
            print(get_colored_text("🎉 CONGRATULATIONS! You guessed the word!", Colors.GREEN))
        else:
            print(get_colored_text("😔 Better luck next time!", Colors.YELLOW))
            print(get_colored_text(f"The word was: {game_result['word']}", Colors.CYAN))
        
        input("\nPress Enter to continue...")
    
    def view_player_stats(self):
        """Show player's game statistics"""
        clear_screen()
        print(get_colored_text(f"STATS FOR {self.current_user['username'].upper()}", Colors.CYAN))
        print("-" * 30)
        
        report = self.report_manager.get_user_report(self.current_user['id'])
        
        if not report:
            print(get_colored_text("No games played yet. Start playing to see your stats!", Colors.YELLOW))
        else:
            for entry in report:
                date_str = entry['date']
                games_played = entry['games_played']
                correct_guesses = entry['correct_guesses']
                total_words_guessed = entry['total_words_guessed']
                
                print(f"Date: {date_str}")
                print(f"  Games Played: {games_played}")
                print(f"  Words Guessed: {total_words_guessed}")
                print(f"  Correct Guesses: {correct_guesses}")
                if total_words_guessed > 0:
                    success_rate = (correct_guesses / games_played) * 100
                    print(f"  Success Rate: {success_rate:.1f}%")
                print()
        
        input("Press Enter to continue...")
    
    def show_daily_report(self):
        """Show daily report for admin"""
        clear_screen()
        print(get_colored_text("DAILY REPORT", Colors.CYAN))
        print("-" * 12)
        
        date_input = input("Enter date (YYYY-MM-DD) or press Enter for today: ").strip()
        
        if not date_input:
            date_input = datetime.now().strftime('%Y-%m-%d')
        
        try:
            # Validate date format
            datetime.strptime(date_input, '%Y-%m-%d')
            
            report = self.report_manager.get_daily_report(date_input)
            
            print(f"\nDaily Report for {date_input}:")
            print(f"Number of Users: {report['num_users']}")
            print(f"Number of Correct Guesses: {report['correct_guesses']}")
            
        except ValueError:
            print(get_colored_text("✗ Invalid date format. Please use YYYY-MM-DD.", Colors.RED))
        
        input("\nPress Enter to continue...")
    
    def show_user_report(self):
        """Show user report for admin"""
        clear_screen()
        print(get_colored_text("USER REPORT", Colors.CYAN))
        print("-" * 11)
        
        # Get all users
        users = self.db.get_all_users()
        
        if not users:
            print(get_colored_text("No users found.", Colors.YELLOW))
            input("\nPress Enter to continue...")
            return
        
        print("Available users:")
        for i, user in enumerate(users, 1):
            print(f"{i}. {user['username']} ({user['role']})")
        
        try:
            choice = int(input(f"\nSelect user (1-{len(users)}): "))
            
            if 1 <= choice <= len(users):
                selected_user = users[choice - 1]
                report = self.report_manager.get_user_report(selected_user['id'])
                
                print(f"\nReport for {selected_user['username']}:")
                print("-" * 30)
                
                if not report:
                    print(get_colored_text("No games played yet.", Colors.YELLOW))
                else:
                    for entry in report:
                        date_str = entry['date']
                        games_played = entry['games_played']
                        correct_guesses = entry['correct_guesses']
                        total_words_guessed = entry['total_words_guessed']
                        
                        print(f"Date: {date_str}")
                        print(f"  Games Played: {games_played}")
                        print(f"  Words Guessed: {total_words_guessed}")
                        print(f"  Correct Guesses: {correct_guesses}")
                        if total_words_guessed > 0:
                            success_rate = (correct_guesses / games_played) * 100
                            print(f"  Success Rate: {success_rate:.1f}%")
                        print()
            else:
                print(get_colored_text("✗ Invalid selection.", Colors.RED))
                
        except ValueError:
            print(get_colored_text("✗ Please enter a valid number.", Colors.RED))
        
        input("\nPress Enter to continue...")

def main():
    """Main function to start the application"""
    try:
        app = GuessTheWordApp()
        app.run()
    except KeyboardInterrupt:
        print(get_colored_text("\n\nGame interrupted. Goodbye!", Colors.YELLOW))
        sys.exit(0)
    except Exception as e:
        print(get_colored_text(f"\nAn error occurred: {e}", Colors.RED))
        sys.exit(1)

if __name__ == "__main__":
    main()