import sqlite3
from typing import List, Dict, Any, Optional
from datetime import datetime

DB_PATH = 'surf_sessions.db'


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT PRIMARY KEY,
            date TEXT,
            location TEXT,
            wave_height REAL,
            wave_period REAL,
            wind_speed REAL,
            wind_direction TEXT,
            board_length REAL,
            board_type TEXT,
            num_rights INTEGER,
            num_lefts INTEGER,
            num_wipeouts INTEGER,
            session_length INTEGER,
            notes TEXT
        )
    ''')
    conn.commit()
    conn.close()


def add_session(session: Dict[str, Any]):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO sessions VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    ''', (
        session['session_id'],
        session['date'],
        session['location'],
        session['wave_height'],
        session['wave_period'],
        session['wind_speed'],
        session['wind_direction'],
        session['board_length'],
        session['board_type'],
        session['num_rights'],
        session['num_lefts'],
        session['num_wipeouts'],
        session['session_length'],
        session.get('notes', '')
    ))
    conn.commit()
    conn.close()


def list_sessions() -> List[Dict[str, Any]]:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM sessions')
    rows = c.fetchall()
    conn.close()
    columns = [desc[0] for desc in c.description]
    return [dict(zip(columns, row)) for row in rows]


def get_session(session_id: str) -> Optional[Dict[str, Any]]:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT * FROM sessions WHERE session_id = ?', (session_id,))
    row = c.fetchone()
    conn.close()
    if row:
        columns = [desc[0] for desc in c.description]
        return dict(zip(columns, row))
    return None


def query_sessions(filters: Dict[str, Any]) -> List[Dict[str, Any]]:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    query = 'SELECT * FROM sessions WHERE 1=1'
    params = []
    for key, value in filters.items():
        query += f' AND {key} = ?'
        params.append(value)
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    columns = [desc[0] for desc in c.description]
    return [dict(zip(columns, row)) for row in rows]


# Call this on startup to ensure DB exists
init_db()
