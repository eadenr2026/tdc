import sqlite3

DATABASE = "tdc.db"

# function to connect to database
def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection
# function to initialize database
def init_db():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS user_accounts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username VARCHAR(50) UNIQUE NOT NULL,
                        password_hash VARCHAR(255) NOT NULL)""")
    connection.commit()
    connection.close()

# creates user accounts and stores hashed password to register in db
def create_user(username, password_hash):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO user_accounts (username, password_hash) VALUES (?, ?)",
        (username, password_hash)
    )
    connection.commit()
    connection.close()

# finds user id, username, hashed_pass if username found in db
def find_user(username):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM user_accounts WHERE username = ?", (username,))

    user = cursor.fetchone()
    connection.close()

    return user

# Clips table
def club_clips():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS club_clips (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, 
                    user_id INTEGER NOT NULL, 
                    username VARCHAR(50) NOT NULL, 
                    url TEXT NOT NULL, 
                    FOREIGN KEY (user_id) REFERENCES user_accounts(id), 
                    FOREIGN KEY (username) REFERENCES user_accounts(username))""")
    connection.commit()
    connection.close()

def create_clip(user_id, username, url):
    connection = get_connection()
    try:
        with connection:
            connection.execute(
                "INSERT INTO club_clips (user_id, username, url) VALUES (?, ?, ?)",
                (user_id, username, url)
            )
    finally:
        connection.close()

def find_all_clips():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""SELECT club_clips.id, username, url, 
                        COUNT(votes.id) AS vote_count
                        FROM club_clips
                        LEFT JOIN votes
                        ON club_clips.id = votes.clip_id
                        GROUP BY club_clips.id
                        ORDER BY vote_count DESC""")
    db_clips = cursor.fetchall()
    connection.close()

    return db_clips

def votes():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS votes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT, 
                        user_id INTEGER UNIQUE NOT NULL, 
                        clip_id INTEGER NOT NULL, 
                        FOREIGN KEY (user_id) REFERENCES user_accounts(id), 
                        FOREIGN KEY (clip_id) REFERENCES club_clips(id))""")
    connection.commit()
    connection.close()

def user_vote(user_id, clip_id):
    connection = get_connection()
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        with connection:
            connection.execute("INSERT INTO votes (user_id, clip_id) VALUES (?, ?)",
                               (user_id, clip_id))
    finally:
        connection.close()