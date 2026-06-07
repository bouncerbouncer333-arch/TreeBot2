import sqlite3

DB_NAME = "family.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            spouse_id INTEGER DEFAULT NULL,
            marriage_status TEXT DEFAULT 'single'
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS children (
            parent_id INTEGER,
            child_id INTEGER,
            PRIMARY KEY (parent_id, child_id)
        )
    ''')
    conn.commit()
    conn.close()

def register_user(user_id, username):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR IGNORE INTO users (user_id, username) 
        VALUES (?, ?)
    ''', (user_id, username))
    conn.commit()
    conn.close()

def marry_users(user1_id, user2_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE users SET spouse_id = ?, marriage_status = 'married' WHERE user_id = ?
    ''', (user2_id, user1_id))
    cursor.execute('''
        UPDATE users SET spouse_id = ?, marriage_status = 'married' WHERE user_id = ?
    ''', (user1_id, user2_id))
    conn.commit()
    conn.close()

def divorce_users(user1_id, user2_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET marriage_status = 'divorced' WHERE user_id = ?", (user1_id,))
    cursor.execute("UPDATE users SET marriage_status = 'divorced' WHERE user_id = ?", (user2_id,))
    conn.commit()
    conn.close()

def get_user(user_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, username, spouse_id, marriage_status FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    return user
