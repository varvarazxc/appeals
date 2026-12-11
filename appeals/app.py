from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import json

app = Flask(__name__)
app.secret_key = 'rosnadzor_appeals'
DB = 'appeals.db'

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password)).fetchone()
        conn.close()
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('index'))
        else:
            flash('Неверный логин или пароль')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        if user:
            flash('Логин занят!')
        else:
            conn.execute('INSERT INTO users (username, password, role) VALUES (?, ?, ?)', (username, password, 'user'))
            conn.commit()
            new_user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
            session['user_id'] = new_user['id']
            session['username'] = new_user['username']
            session['role'] = new_user['role']
            conn.close()
            return redirect(url_for('index'))
        conn.close()
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    search_query = request.args.get('search', '')
    category = request.args.get('category', '')
    status = request.args.get('status', '')
    
    query = 'SELECT * FROM appeals WHERE 1=1'
    params = []
    
    if session.get('role') != 'admin':
        query += ' AND author = ?'
        params.append(session['username'])
    
    if search_query:
        query += ' AND text LIKE ?'
        params.append(f'%{search_query}%')
    if category:
        query += ' AND category = ?'
        params.append(category)
    if status:
        query += ' AND status = ?'
        params.append(status)
        
    query += ' ORDER BY reg_date DESC'
    
    conn = get_db()
    rows = conn.execute(query, params).fetchall()
    
    chart_labels = []
    chart_values = []
    if session.get('role') == 'admin':
        stats_query = 'SELECT category, COUNT(*) as count FROM appeals GROUP BY category'
        stats_data = conn.execute(stats_query).fetchall()
        chart_labels = [row['category'] for row in stats_data]
        chart_values = [row['count'] for row in stats_data]
        
    conn.close()
    
    return render_template('index.html', 
                           rows=rows, 
                           search_query=search_query, 
                           category=category, 
                           status=status,
                           chart_labels=json.dumps(chart_labels),
                           chart_values=json.dumps(chart_values))

@app.route('/add', methods=['GET', 'POST'])
def add():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        conn = get_db()
        conn.execute('INSERT INTO appeals (author, reg_date, category, text, status) VALUES (?, ?, ?, ?, ?)',
            (session['username'], request.form['reg_date'], request.form['category'], request.form['text'], request.form['status']))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/delete/<int:id>')
def delete(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Только сотрудник может удалять записи!')
        return redirect(url_for('index'))
    conn = get_db()
    conn.execute('DELETE FROM appeals WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)