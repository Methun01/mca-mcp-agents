import sqlite3
import os

# Create database folder if not exists
if not os.path.exists('database'):
    os.makedirs('database')

def init_db():
    conn = sqlite3.connect('database/agent_memory.db')
    c = conn.cursor()
    
    # Create a table to store the Agent's "Thought Process"
    c.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            user_query TEXT,
            tool_used TEXT,
            agent_response TEXT
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully at database/agent_memory.db")

if __name__ == "__main__":
    init_db()