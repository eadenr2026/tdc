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
                        password_hash VARCHAR(255) NOT NULL, 
                        bio TEXT)""")
    connection.commit()
    connection.close()

# creates user accounts and stores hashed password to register in db
def create_user(username, password_hash):
    connection = get_connection()
    try:
        with connection:
            connection.execute(
                "INSERT INTO user_accounts (username, password_hash) VALUES (?, ?)",
                (username, password_hash)
            )
    finally:
        connection.close()

# finds user id, username, hashed_pass if username found in db
def find_user(username):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM user_accounts WHERE username = ?", (username,))

    user = cursor.fetchone()
    connection.close()

    return user

# user accounts profile bio - read
def user_bio(user_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT bio FROM user_accounts WHERE id = ?", (user_id,))
    bio = cursor.fetchone()
    connection.close()
    return bio

def update_bio(user_id, bio):
    connection = get_connection()
    try:
        with connection:
            connection.execute("""UPDATE user_accounts 
                                  SET bio = ?
                                  WHERE id = ?""", (bio, user_id))
    finally:
        connection.close()

# Clips table
def club_clips():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS club_clips (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, 
                    user_id INTEGER NOT NULL,  
                    url TEXT NOT NULL, 
                    FOREIGN KEY (user_id) REFERENCES user_accounts(id))""")
    connection.commit()
    connection.close()

def create_clip(user_id, url):
    connection = get_connection()
    try:
        with connection:
            connection.execute(
                "INSERT INTO club_clips (user_id, url) VALUES (?, ?)",
                (user_id, url)
            )
    finally:
        connection.close()

# user_clips - read
def user_clips(user_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""SELECT url, id FROM club_clips WHERE user_id = ?""", (user_id,))
    user_profile_clips = cursor.fetchall()
    connection.close()
    return user_profile_clips

def find_all_clips():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""SELECT club_clips.id, url, username,
                        COUNT(votes.id) AS vote_count
                        FROM club_clips
                        JOIN user_accounts ON club_clips.user_id = user_accounts.id
                        LEFT JOIN votes ON club_clips.id = votes.clip_id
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

def read_user_vote(user_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""SELECT url FROM votes
                            JOIN club_clips
                                ON votes.clip_id = club_clips.id
                            WHERE votes.user_id = ?""", (user_id,))
    profile_vote = cursor.fetchone()
    connection.close()
    return profile_vote

def delete_clip(clip_id, user_id):
    connection = get_connection()
    try:
        with connection:
            connection.execute("DELETE from votes WHERE clip_id = ?", (clip_id,))
            connection.execute("DELETE from club_clips WHERE id = ? AND user_id = ?", (clip_id, user_id))
    finally:
        connection.close()

def find_clip_owner(clip_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT user_id FROM club_clips WHERE id = ?", (clip_id,))
    clip_owner = cursor.fetchone()
    connection.close()
    return clip_owner