import sqlite3
import hashlib
from datetime import datetime


DB_NAME = "resume_analyzer.db"


def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT,
        role TEXT,
        created_at TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS analysis_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT,
        candidate_name TEXT,
        job_position TEXT,
        eligibility_score INTEGER,
        ats_score INTEGER,
        status TEXT,
        report_text TEXT,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()


def register_user(name, email, password, role):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
        INSERT INTO users (name, email, password, role, created_at)
        VALUES (?, ?, ?, ?, ?)
        """, (
            name,
            email,
            hash_password(password),
            role,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


def login_user(email, password):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT name, email, role FROM users
    WHERE email=? AND password=?
    """, (email, hash_password(password)))

    user = cur.fetchone()
    conn.close()

    return user


def save_analysis(user_email, candidate_name, job_position, eligibility_score, ats_score, status, report_text):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO analysis_history
    (user_email, candidate_name, job_position, eligibility_score, ats_score, status, report_text, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_email,
        candidate_name,
        job_position,
        eligibility_score,
        ats_score,
        status,
        report_text,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def get_user_history(email):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT candidate_name, job_position, eligibility_score, ats_score, status, created_at
    FROM analysis_history
    WHERE user_email=?
    ORDER BY id DESC
    """, (email,))

    data = cur.fetchall()
    conn.close()

    return data


def get_all_history():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT user_email, candidate_name, job_position, eligibility_score, ats_score, status, created_at
    FROM analysis_history
    ORDER BY id DESC
    """)

    data = cur.fetchall()
    conn.close()

    return data