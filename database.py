import sqlite3
import os
from datetime import datetime


class Database:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = None
        self.cursor = None

    def connect(self):
        """Connect to the SQLite database."""
        if not os.path.exists(self.db_path):
            raise FileNotFoundError(f"Database not found: {self.db_path}")

        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()

    def close(self):
        if self.conn:
            self.conn.close()

    def get_chat_count(self):
        self.cursor.execute("SELECT COUNT(*) FROM chat;")
        return self.cursor.fetchone()[0]

    def get_message_count(self):
        self.cursor.execute("SELECT COUNT(*) FROM message;")
        return self.cursor.fetchone()[0]

    def get_chats(self):
        self.cursor.execute("""
            SELECT
                c._id,
                j.raw_string
            FROM chat c
            JOIN jid j
                ON c.jid_row_id = j._id
            ORDER BY j.raw_string;
        """)
        return self.cursor.fetchall()

    def get_all_chats(self):
        """
        Return every chat together with the number of text messages.
        """
        self.cursor.execute("""
            SELECT
                c._id,
                j.raw_string,
                COUNT(m._id) AS message_count
            FROM chat c
            JOIN jid j
                ON c.jid_row_id = j._id
            LEFT JOIN message m
                ON m.chat_row_id = c._id
                AND m.text_data IS NOT NULL
            GROUP BY c._id, j.raw_string
            ORDER BY message_count DESC;
        """)
        return self.cursor.fetchall()

    def get_chat_messages(self, chat_id):
        """
        Return every text message from one chat.
        """
        self.cursor.execute("""
            SELECT
                m._id,
                m.from_me,
                m.timestamp,
                m.message_type,
                m.text_data,
                sender.raw_string AS sender,
                chatjid.raw_string AS chat
            FROM message m
            LEFT JOIN jid sender
                ON sender._id = m.sender_jid_row_id
            JOIN chat c
                ON c._id = m.chat_row_id
            JOIN jid chatjid
                ON chatjid._id = c.jid_row_id
            WHERE
                m.chat_row_id = ?
                AND m.text_data IS NOT NULL
            ORDER BY
                m.timestamp ASC;
        """, (chat_id,))

        rows = []

        for row in self.cursor.fetchall():
            timestamp = ""

            if row["timestamp"]:
                dt = datetime.fromtimestamp(row["timestamp"] / 1000)
                timestamp = dt.strftime("%Y-%m-%d %H:%M:%S")

            rows.append({
                "id": row["_id"],
                "chat": row["chat"],
                "from_me": bool(row["from_me"]),
                "sender": row["sender"],
                "timestamp": timestamp,
                "type": row["message_type"],
                "text": row["text_data"]
            })

        return rows
