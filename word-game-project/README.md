# Guess the Word Game

A console-based word guessing game similar to Wordle, built with Python and MySQL.

## Features

- **User Management**: Registration and authentication with role-based access (Admin/Player)
- **Game Mechanics**: Daily word guessing game with colored feedback system
- **Daily Limits**: Maximum 3 games per user per day
- **Admin Reports**: Daily activity reports and individual user performance tracking
- **Secure Authentication**: Password hashing and validation requirements
- **Database Storage**: All game data stored securely in MySQL database

## Technology Stack

- **Language**: Python 3.8+
- **Database**: MySQL with mysql-connector-python
- **Interface**: Console-based with colored output
- **Security**: SHA-256 password hashing
- **Environment**: python-dotenv for configuration

## Project Structure

```
word-game-project/
├── main.py              # Main app + auth + reports + utils
├── db.py                # MySQL database + setup script
├── game.py              # Core game engine & logic
├── requirements.txt     # Python dependencies (minimal)
├── README.md           # Complete documentation
├── .env                # Your MySQL credentials
└── .gitignore          # Git ignore rules
```

## Game Rules

1. **Word Selection**: 20 five-letter English words stored in database
2. **Daily Limit**: Each user can play maximum 3 games per day
3. **Guess Limit**: Maximum 5 guesses per game
4. **Feedback System**:
   - 🟢 **GREEN**: Correct letter in correct position
   - 🟠 **ORANGE**: Correct letter in wrong position
   - ⚫ **GREY**: Letter not in the word
5. **Win Condition**: Guess the word within 5 attempts
6. **Data Storage**: All games and guesses saved with timestamps

## User Requirements

### Username
- Minimum 5 characters
- Must contain both uppercase and lowercase letters

### Password
- Minimum 5 characters
- Must contain at least one letter
- Must contain at least one digit
- Must contain at least one special character ($, %, *, @)

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- MySQL Server installed and running
- Git for version control

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd word-game-project
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up MySQL database**
   ```bash
   # Setup database (uses credentials from .env)
   python db.py
   ```

5. **Configure environment variables**
   ```bash
   # Create .env file with your MySQL credentials
   echo "MYSQL_HOST=localhost" > .env
   echo "MYSQL_DATABASE=word_game" >> .env
   echo "MYSQL_USER=root" >> .env
   echo "MYSQL_PASSWORD=your_mysql_password_here" >> .env
   
   # Or create .env manually with these contents:
   # MYSQL_HOST=localhost
   # MYSQL_DATABASE=word_game
   # MYSQL_USER=root
   # MYSQL_PASSWORD=your_mysql_password_here
   ```

6. **Run the application**
   ```bash
   python main.py
   ```

## Usage

### First Time Setup
1. Run the application
2. Register as admin: username=`admin`, role=`admin`
3. Register additional players as needed

### Playing the Game
1. Login with your credentials
2. Select "Play Game" from the menu
3. Enter 5-letter word guesses
4. Follow the colored feedback to find the target word
5. Win by guessing correctly within 5 attempts

### Admin Features
- **Daily Report**: View number of users and correct guesses for any date
- **User Report**: View detailed statistics for any user including:
  - Games played per day
  - Total words guessed (attempts made)
  - Correct guesses (games won)
  - Success rate percentage

## Database Schema

### Tables
- **users**: User accounts with hashed passwords
- **words**: 20 five-letter target words
- **games**: Game sessions with results
- **guesses**: Individual guess attempts with feedback

### Security Features
- Password hashing using SHA-256
- Input validation and sanitization
- Parameterized queries to prevent SQL injection
- Environment-based configuration

## Development

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests (when implemented)
pytest tests/
```

### Adding New Words
Edit the `populate_words()` method in `db.py` to add more five-letter words.

### Customizing Game Rules
Modify constants in `game.py`:
- Daily game limit
- Maximum guesses per game
- Feedback color