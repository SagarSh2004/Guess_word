"""
Game Engine for Guess the Word Game
Handles the core game logic and word guessing mechanics
"""

import os
import sys
from typing import List, Dict, Tuple
from enum import Enum
from db import DatabaseManager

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

class GameEngine:
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def generate_feedback(self, guess: str, target_word: str) -> Tuple[str, List[str]]:
        """
        Generate feedback for a guess
        Returns: (feedback_string, colored_letters)
        """
        feedback = []
        colored_letters = []
        
        guess = guess.upper()
        target_word = target_word.upper()
        
        # Track letters in target word for orange feedback
        target_letters = list(target_word)
        
        # First pass: mark green (correct position)
        for i in range(5):
            if guess[i] == target_word[i]:
                feedback.append('G')  # Green
                colored_letters.append(get_colored_text(guess[i], Colors.GREEN))
                target_letters[i] = None  # Mark as used
            else:
                feedback.append('?')  # Placeholder
                colored_letters.append(guess[i])
        
        # Second pass: mark orange (wrong position) and grey (not in word)
        for i in range(5):
            if feedback[i] == '?':  # Not already green
                if guess[i] in target_letters:
                    feedback[i] = 'O'  # Orange
                    colored_letters[i] = get_colored_text(guess[i], Colors.ORANGE)
                    # Remove one instance of this letter
                    target_letters[target_letters.index(guess[i])] = None
                else:
                    feedback[i] = 'X'  # Grey
                    colored_letters[i] = get_colored_text(guess[i], Colors.GREY)
        
        return ''.join(feedback), colored_letters
    
    def is_valid_guess(self, guess: str) -> Tuple[bool, str]:
        """Validate a guess"""
        if len(guess) != 5:
            return False, "Guess must be exactly 5 letters"
        
        if not guess.isalpha():
            return False, "Guess must contain only letters"
        
        return True, "Valid guess"
    
    def play_game(self, user_id: int) -> Dict:
        """Play a single game session"""
        # Get random word
        word_id, target_word = self.db.get_random_word()
        
        # Create game record
        game_id = self.db.create_game(user_id, word_id, target_word)
        
        print(f"🎯 Guess the 5-letter word! You have 5 attempts.")
        print("📝 Feedback: GREEN = correct position, ORANGE = wrong position, GREY = not in word")
        print("-" * 60)
        
        guesses = []
        won = False
        
        for attempt in range(1, 6):
            print(f"\nAttempt {attempt}/5:")
            
            # Display previous guesses
            if guesses:
                print("\nPrevious guesses:")
                for i, (prev_guess, prev_colored) in enumerate(guesses, 1):
                    print(f"{i}. {''.join(prev_colored)}")
            
            # Get user input
            while True:
                guess = input(f"\nEnter your guess: ").strip().upper()
                
                valid, message = self.is_valid_guess(guess)
                if valid:
                    break
                else:
                    print(get_colored_text(f"✗ {message}", Colors.RED))
            
            # Generate feedback
            feedback, colored_letters = self.generate_feedback(guess, target_word)
            
            # Store guess in database
            self.db.add_guess(game_id, guess, attempt, feedback)
            
            # Store for display
            guesses.append((guess, colored_letters))
            
            # Display current guess with colors
            print(f"\n{''.join(colored_letters)}")
            
            # Check if won
            if guess == target_word:
                won = True
                break
        
        # Update game result
        self.db.update_game_result(game_id, won, len(guesses))
        
        return {
            'won': won,
            'word': target_word,
            'guesses': len(guesses),
            'game_id': game_id
        }