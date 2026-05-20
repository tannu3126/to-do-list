import sqlite3
import os

# Define the database file name
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'todo.db')

def get_db_connection():
    """
    Establishes a connection to the SQLite database.
    Configures row factory to return dictionaries/row objects for easier key-based access.
    Enforces SQLite foreign key constraints.
    """
    conn = sqlite3.connect(DB_FILE)
    # Enable accessing columns by name (e.g. row['title'] instead of row[2])
    conn.row_factory = sqlite3.Row
    # Enforce foreign key constraints in SQLite (disabled by default)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    """
    Initializes the database schema if it doesn't already exist.
    Creates 'users' and 'tasks' tables.
    """
    # SQL query to create the users table
    create_users_table = """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

    # SQL query to create the tasks table
    # priority column is validated via CHECK constraint (High, Medium, Low)
    # status column is validated via CHECK constraint (Pending, Completed)
    create_tasks_table = """
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        description TEXT,
        priority TEXT CHECK(priority IN ('High', 'Medium', 'Low')) DEFAULT 'Medium',
        due_date TEXT, -- Stored as text format (YYYY-MM-DDTHH:MM)
        status TEXT CHECK(status IN ('Pending', 'Completed')) DEFAULT 'Pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """

    print("Initializing SQLite Database...")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Execute table creations
    cursor.execute(create_users_table)
    cursor.execute(create_tasks_table)
    
    # Commit changes and close the connection
    conn.commit()
    conn.close()
    print("Database tables initialized successfully.")

if __name__ == "__main__":
    # If run directly, initialize the database
    init_db()
