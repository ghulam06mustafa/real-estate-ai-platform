import sqlite3
from datetime import datetime


def init_db():
    conn=sqlite3.connect("realestate.db")
    cursor=conn.cursor()


    cursor.execute(""" CREATE TABLE IF NOT EXISTS sessions(
                   session_id TEXT PRIMARY KEY,
                   created_at TEXT)
""")
    

    cursor.execute("""
CREATE TABLE IF NOT EXISTS messages(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   session_id TEXT,
                   role TEXT,
                   content TEXT,
                   timestamp TEXT
                   )
""")
    
    cursor.execute("""CREATE TABLE IF NOT EXISTS properties(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   title TEXT,
                   location TEXT,
                   price REAL,
                   bedrooms INTEGER,
                   bathrooms INTEGER,
                   area REAL,
                   description TEXT
                   )""")
    
    conn.commit()
    conn.close()



def save_message(session_id, role, content):
    conn=sqlite3.connect("realestate.db")
    cursor=conn.cursor()

    cursor.execute("""INSERT INTO messages(session_id, role, content, timestamp) VALUES(?,?,?,?)""",(session_id,role,content,datetime.now().isoformat()))

    conn.commit()
    conn.close()

def get_chat_history(session_id):
    conn=sqlite3.connect("realestate.db")
    cursor=conn.cursor()

    cursor.execute("""SELECT role, content FROM messages WHERE session_id=? ORDER BY timestamp ASC""",(session_id,))

    messages=cursor.fetchall()

    
    conn.close()
    return messages

def create_session(session_id):
    conn=sqlite3.connect("realestate.db")
    cursor=conn.cursor()

    cursor.execute("""INSERT OR IGNORE INTO sessions(session_id,created_at) VALUES(?,?)""",(session_id,datetime.now().isoformat()))

    conn.commit()
    conn.close()

def add_property(title, location,price, bedrooms, bathrooms,area, description):
    conn=sqlite3.connect("realestate.db")
    cursor=conn.cursor()

    cursor.execute("""INSERT INTO properties(title,location,price,bedrooms,bathrooms,area,description) VALUES(?,?,?,?,?,?,?)""",(title,location,price,bedrooms,bathrooms,area,description))

    conn.commit()
    conn.close()

def get_properties(location=None, max_price=None):
    conn = sqlite3.connect("realestate.db")
    cursor = conn.cursor()

    query = "SELECT * FROM properties WHERE 1=1"
    params = []

    if location:
        query += " AND location LIKE ?"
        params.append(f"%{location}%")

    if max_price:
        query += " AND price <= ?"
        params.append(max_price)

    cursor.execute(query, params)
    properties = cursor.fetchall()
    conn.close()
    return properties