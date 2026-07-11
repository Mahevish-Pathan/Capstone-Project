import sqlite3
from datetime import datetime


DB="data/chat_sessions.db"


def create_session_table():

    conn=sqlite3.connect(DB)

    cursor=conn.cursor()


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sessions(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        session_id TEXT,

        user_id TEXT,

        created_at TEXT

    )
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_history(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        session_id TEXT,

        question TEXT,

        answer TEXT,

        source TEXT,

        created_at TEXT

    )
    """)


    conn.commit()

    conn.close()



def save_chat(
    session_id,
    question,
    answer,
    source
):

    conn=sqlite3.connect(DB)

    cursor=conn.cursor()


    cursor.execute(
    """
    INSERT INTO chat_history
    VALUES(
    NULL,
    ?,
    ?,
    ?,
    ?,
    ?
    )
    """,
    (
        session_id,
        question,
        answer,
        source,
        datetime.now()
    )
    )


    conn.commit()

    conn.close()



def get_sessions():

    conn=sqlite3.connect(DB)

    cursor=conn.cursor()


    cursor.execute(
    """
    SELECT *
    FROM sessions
    ORDER BY id DESC
    """
    )


    data=cursor.fetchall()

    conn.close()

    return data



def get_chat_history(session_id):

    conn=sqlite3.connect(DB)

    cursor=conn.cursor()


    cursor.execute(
    """
    SELECT question,answer,source
    FROM chat_history
    WHERE session_id=?
    """,
    (session_id,)
    )


    data=cursor.fetchall()

    conn.close()

    return data