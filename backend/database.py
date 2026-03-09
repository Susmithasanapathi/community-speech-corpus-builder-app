import sqlite3
from datetime import datetime

def init_db():
    """Initialize the database with recordings table"""
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    
    # Drop old table if it exists (to handle schema changes)
    try:
        c.execute("DROP TABLE IF EXISTS recordings")
    except:
        pass
    
    # Create table with all columns
    c.execute('''CREATE TABLE recordings
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 name TEXT NOT NULL,
                 sentence TEXT NOT NULL,
                 filename TEXT NOT NULL,
                 timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                 duration REAL DEFAULT 0,
                 age TEXT DEFAULT '',
                 accent TEXT DEFAULT '',
                 language TEXT DEFAULT 'English')''')
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully with all columns!")

def get_all_recordings():
    """Retrieve all recordings from the database"""
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    data = c.execute("SELECT * FROM recordings ORDER BY timestamp DESC").fetchall()
    conn.close()
    return data

def save_recording(name, sentence, filename, duration=0, age="", accent="", language="English"):
    """Save a recording to the database"""
    try:
        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("""INSERT INTO recordings 
                     (name, sentence, filename, timestamp, duration, age, accent, language) 
                     VALUES (?,?,?,?,?,?,?,?)""",
                  (name, sentence, filename, datetime.now(), duration, age, accent, language))
        conn.commit()
        conn.close()
        print(f"✅ Recording saved: {name} - {filename}")
    except Exception as e:
        print(f"❌ Error saving recording: {e}")
        raise

def delete_recording(record_id):
    """Delete a recording from the database"""
    try:
        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("DELETE FROM recordings WHERE id = ?", (record_id,))
        conn.commit()
        conn.close()
        print(f"✅ Recording {record_id} deleted")
    except Exception as e:
        print(f"❌ Error deleting recording: {e}")
        raise

def get_statistics():
    """Get corpus statistics"""
    try:
        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        total = c.execute("SELECT COUNT(*) FROM recordings").fetchone()[0]
        unique_speakers = c.execute("SELECT COUNT(DISTINCT name) FROM recordings").fetchone()[0]
        total_duration = c.execute("SELECT SUM(duration) FROM recordings WHERE duration IS NOT NULL").fetchone()[0]
        conn.close()
        return {
            'total_recordings': total,
            'unique_speakers': unique_speakers,
            'total_duration': round(total_duration or 0, 2)
        }
    except Exception as e:
        print(f"❌ Error getting statistics: {e}")
        return {
            'total_recordings': 0,
            'unique_speakers': 0,
            'total_duration': 0
        }
