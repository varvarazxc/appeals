import sqlite3

def init_db():
    conn = sqlite3.connect('appeals.db')
    cur = conn.cursor()
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS appeals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT NOT NULL,
            reg_date TEXT NOT NULL,
            category TEXT NOT NULL,
            text TEXT NOT NULL,
            status TEXT NOT NULL
        )
    ''')
    
    try:
        cur.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'admin', 'admin')")
        cur.execute("INSERT INTO users (username, password, role) VALUES ('user', '123', 'user')")
        
        cur.execute("INSERT INTO appeals (author, reg_date, category, text, status) VALUES ('user', '2026-11-01', 'Ветеринария', 'Жалоба на незаконную продажу животных', 'В работе')")
        cur.execute("INSERT INTO appeals (author, reg_date, category, text, status) VALUES ('user', '2026-11-05', 'Карантин растений', 'Ввоз зараженных растений', 'Решено')")
        print('База данных готова!')
    except sqlite3.IntegrityError:
        print('База уже создана.')
        
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()