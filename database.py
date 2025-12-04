"""
database.py
Database initialization and helper for zakat_project.
Creates MySQL database and tables if they don't exist.
Seeds a default admin account and default gold/silver rates when DB is first created.
"""

import mysql.connector
from mysql.connector import errorcode
import hashlib

# MySQL connection configuration
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = ""
DB_NAME = "zakat_db"  # your database name



def hash_password(password: str) -> str:
    """Simple SHA-256 hashing for seed admin password."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def create_database(cursor):
    try:
        cursor.execute(f"CREATE DATABASE {DB_NAME} DEFAULT CHARACTER SET 'utf8'")
    except mysql.connector.Error as err:
        print(f"Failed creating database: {err}")
        exit(1)

def get_connection():
    conn = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )
    return conn

def init_db():
    """
    Create required tables if they do not already exist.
    Seed default admin and gold/silver rates if database is newly created.
    Returns True if DB was created now, False if it already existed.
    """
    # Connect to MySQL server (without DB)
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(f"USE {DB_NAME}")
        created = False
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_BAD_DB_ERROR:
            create_database(cursor)
            conn.database = DB_NAME
            created = True
        else:
            print(err)
            exit(1)

    # Create tables
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admins (
        admin_id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS assets (
        asset_id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT UNIQUE NOT NULL,
        gold DOUBLE DEFAULT 0,
        silver DOUBLE DEFAULT 0,
        cash DOUBLE DEFAULT 0,
        business DOUBLE DEFAULT 0,
        savings DOUBLE DEFAULT 0,
        FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        id INT PRIMARY KEY,
        gold_rate DOUBLE NOT NULL,
        silver_rate DOUBLE NOT NULL
    )
    """)

    # Seed default admin and settings if DB was just created
    if created:
        try:
            admin_username = "admin"
            admin_password = "admin123"
            cursor.execute(
                "INSERT INTO admins (username, password_hash) VALUES (%s, %s)",
                (admin_username, hash_password(admin_password))
            )

            default_gold = 8000.0
            default_silver = 100.0
            cursor.execute(
                "INSERT INTO settings (id, gold_rate, silver_rate) VALUES (1, %s, %s)",
                (default_gold, default_silver)
            )

            conn.commit()
            print(f"Database created and seeded. Admin username: '{admin_username}' password: '{admin_password}'")
        except Exception as e:
            print("Seeding error:", e)
    conn.close()
    return created

# Initialize DB on import
if __name__ == "__main__":
    created = init_db()
    if created:
        print(f"Database {DB_NAME} created and initialized.")
    else:
        print(f"Database {DB_NAME} ready.")
