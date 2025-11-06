from flask import Flask, request, render_template_string, redirect, session, jsonify
import sqlite3
import os
import subprocess
import hashlib

app = Flask(__name__)
app.secret_key = 'weak_secret_key_123'  # Intentionally weak!

# Initialize vulnerable database
def init_db():
    conn = sqlite3.connect('vulnerable.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY, username TEXT, password TEXT, is_admin INTEGER, secret TEXT)''')
    
    # Add some users (passwords stored in plain text - VULNERABLE!)
    c.execute("DELETE FROM users")
    c.execute("INSERT INTO users VALUES (1, 'admin', 'admin123', 1, 'FLAG{SQL_INJECTION_MASTER}')")
    c.execute("INSERT INTO users VALUES (2, 'user', 'password', 0, 'No secrets here')")
    c.execute("INSERT INTO users VALUES (3, 'guest', 'guest', 0, 'Just a guest')")
    
    # Messages table
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY, username TEXT, message TEXT)''')
    c.execute("DELETE FROM messages")
    c.execute("INSERT INTO messages VALUES (1, 'admin', 'Welcome to the vulnerable app!')")
    
    conn.commit()
    conn.close()

init_db()

# Home page
HOME_PAGE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Vulnerable Web App - Cyber Security Practice Lab</title>
    <style>
        body { 
            font-family: Arial; 
            max-width: 800px; 
            margin: 50px auto; 
            background: #1a1a1a;
            color: #0f0;
            padding: 20px;
        }
        .container { 
            background: #000; 
            padding: 30px; 
            border: 2px solid #0f0;
            border-radius: 10px;
        }
        h1 { color: #0f0; text-align: center; }
        .challenge {
            background: #111;
            padding: 15px;
            margin: 15px 0;
            border-left: 4px solid #0f0;
        }
        .challenge h3 { color: #0ff; margin-top: 0; }
        input, textarea { 
            width: 100%; 
            padding: 10px; 
            margin: 10px 0;
            background: #222;
            border: 1px solid #0f0;
            color: #0f0;
        }
        button { 
            background: #0f0; 
            color: #000; 
            padding: 10px 20px; 
            border: none; 
            cursor: pointer;
            font-weight: bold;
        }
        button:hover { background: #0ff; }
        .warning {
            background: #ff0000;
            color: #fff;
            padding: 15px;
            margin: 20px 0;
            border-radius: 5px;
        }
        a { color: #0ff; text-decoration: none; }
        a:hover { text-decoration: underline; }
        .flag { 
            background: #ff0; 
            color: #000; 
            padding: 10px;
            font-weight: bold;
            display: inline-block;
            margin: 10px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔓 VULNERABLE WEB APPLICATION 🔓</h1>
        <h2 style="text-align: center; color: #ff0;">Cybersecurity Practice Lab</h2>
        
        <div class="warning">
            ⚠️ <strong>EDUCATIONAL PURPOSE ONLY</strong><br>
            This application is INTENTIONALLY vulnerable for learning penetration testing.
            NEVER use these techniques on real websites without permission!
        </div>

        <div class="challenge">
            <h3>🎯 Challenge 1: SQL Injection</h3>
            <p>Try to login as admin without knowing the password!</p>
            <p><strong>Hint:</strong> The login query might be: SELECT * FROM users WHERE username='...' AND password='...'</p>
            <form action="/login" method="POST">
                <input type="text" name="username" placeholder="Username" required>
                <input type="password" name="password" placeholder="Password" required>
                <button type="submit">Login</button>
            </form>
            <p><small>Try: username: <code>admin' OR '1'='1</code></small></p>
        </div>

        <div class="challenge">
            <h3>🎯 Challenge 2: Cross-Site Scripting (XSS)</h3>
            <p>Post a message and make JavaScript execute!</p>
            <form action="/post_message" method="POST">
                <input type="text" name="username" placeholder="Your name" required>
                <textarea name="message" placeholder="Your message" rows="3" required></textarea>
                <button type="submit">Post Message</button>
            </form>
            <p><strong>Hint:</strong> Try: <code>&lt;script&gt;alert('XSS')&lt;/script&gt;</code></p>
            <a href="/messages">View Messages</a>
        </div>

        <div class="challenge">
            <h3>🎯 Challenge 3: Command Injection</h3>
            <p>Ping a server, but can you execute other commands?</p>
            <form action="/ping" method="POST">
                <input type="text" name="host" placeholder="Enter IP or hostname (e.g., 127.0.0.1)" required>
                <button type="submit">Ping</button>
            </form>
            <p><strong>Hint:</strong> Try: <code>127.0.0.1; ls</code> or <code>127.0.0.1 && whoami</code></p>
        </div>

        <div class="challenge">
            <h3>🎯 Challenge 4: Insecure Direct Object Reference (IDOR)</h3>
            <p>View user profiles. Can you access other users' secrets?</p>
            <form action="/profile" method="GET">
                <input type="number" name="user_id" placeholder="User ID (1-3)" value="2" required>
                <button type="submit">View Profile</button>
            </form>
            <p><strong>Hint:</strong> Try changing the user_id parameter to 1 (admin)</p>
        </div>

        <div class="challenge">
            <h3>🎯 Challenge 5: Path Traversal</h3>
            <p>Read files from the server. Can you read sensitive files?</p>
            <form action="/read_file" method="GET">
                <input type="text" name="filename" placeholder="Filename (e.g., public.txt)" required>
                <button type="submit">Read File</button>
            </form>
            <p><strong>Hint:</strong> Try: <code>../vulnerable.db</code> or <code>../../etc/passwd</code></p>
        </div>

        <div class="challenge">
            <h3>📚 Learning Resources</h3>
            <ul>
                <li><a href="https://owasp.org/www-project-top-ten/" target="_blank">OWASP Top 10</a></li>
                <li><a href="https://portswigger.net/web-security" target="_blank">PortSwigger Web Security Academy</a></li>
                <li><a href="https://www.hackthebox.com/" target="_blank">HackTheBox</a></li>
                <li><a href="https://tryhackme.com/" target="_blank">TryHackMe</a></li>
            </ul>
        </div>

        {% if session.get('logged_in') %}
        <div class="flag">
            🎉 You're logged in as: {{ session.get('username') }}
            <a href="/logout">Logout</a>
        </div>
        {% endif %}
    </div>
</body>
</html>
'''

@app.route('/')
def home():
    return render_template_string(HOME_PAGE)

# VULNERABLE: SQL Injection
@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    
    # VULNERABLE SQL query (string concatenation)
    conn = sqlite3.connect('vulnerable.db')
    c = conn.cursor()
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    
    try:
        result = c.fetchone()
        c.execute(query)
        result = c.fetchone()
        
        if result:
            session['logged_in'] = True
            session['username'] = result[1]
            session['is_admin'] = result[3]
            
            response = f'''
            <html>
            <head><style>body{{font-family:Arial;background:#1a1a1a;color:#0f0;padding:50px;text-align:center;}}</style></head>
            <body>
                <h1>✅ Login Successful!</h1>
                <div class="flag" style="background:#ff0;color:#000;padding:20px;margin:20px auto;max-width:500px;">
                    <h2>FLAG CAPTURED! 🚩</h2>
                    <p><strong>Username:</strong> {result[1]}</p>
                    <p><strong>Admin:</strong> {bool(result[3])}</p>
                    <p><strong>Secret:</strong> {result[4]}</p>
                </div>
                <p>You successfully exploited SQL Injection!</p>
                <a href="/" style="color:#0ff;">Back to Challenges</a>
            </body>
            </html>
            '''
            return response
        else:
            return '<h1 style="color:red;">Login Failed!</h1><a href="/">Back</a>'
    except Exception as e:
        return f'<h1>Error: {str(e)}</h1><p>SQL Query: {query}</p><a href="/">Back</a>'
    finally:
        conn.close()

# VULNERABLE: XSS
@app.route('/post_message', methods=['POST'])
def post_message():
    username = request.form['username']
    message = request.form['message']
    
    conn = sqlite3.connect('vulnerable.db')
    c = conn.cursor()
    c.execute("INSERT INTO messages (username, message) VALUES (?, ?)", (username, message))
    conn.commit()
    conn.close()
    
    return redirect('/messages')

@app.route('/messages')
def messages():
    conn = sqlite3.connect('vulnerable.db')
    c = conn.cursor()
    c.execute("SELECT * FROM messages")
    msgs = c.fetchall()
    conn.close()
    
    # VULNERABLE: No HTML escaping
    html = '<html><head><style>body{font-family:Arial;background:#1a1a1a;color:#0f0;padding:50px;}</style></head><body>'
    html += '<h1>Messages Board</h1>'
    for msg in msgs:
        html += f'<div style="background:#111;padding:10px;margin:10px;border-left:3px solid #0f0;">'
        html += f'<strong>{msg[1]}:</strong> {msg[2]}</div>'
    html += '<a href="/" style="color:#0ff;">Back</a></body></html>'
    
    return html

# VULNERABLE: Command Injection
@app.route('/ping', methods=['POST'])
def ping():
    host = request.form['host']
    
    # VULNERABLE: Direct command execution
    try:
        # This is intentionally vulnerable!
        output = subprocess.check_output(f'ping -c 2 {host}', shell=True, stderr=subprocess.STDOUT, timeout=5)
        result = output.decode('utf-8')
    except subprocess.TimeoutExpired:
        result = "Timeout!"
    except Exception as e:
        result = str(e)
    
    return f'''
    <html>
    <head><style>body{{font-family:monospace;background:#1a1a1a;color:#0f0;padding:50px;}}</style></head>
    <body>
        <h1>Ping Results:</h1>
        <pre>{result}</pre>
        <a href="/" style="color:#0ff;">Back</a>
    </body>
    </html>
    '''

# VULNERABLE: IDOR
@app.route('/profile')
def profile():
    user_id = request.args.get('user_id', '2')
    
    conn = sqlite3.connect('vulnerable.db')
    c = conn.cursor()
    c.execute(f"SELECT * FROM users WHERE id={user_id}")
    user = c.fetchone()
    conn.close()
    
    if user:
        return f'''
        <html>
        <head><style>body{{font-family:Arial;background:#1a1a1a;color:#0f0;padding:50px;}}</style></head>
        <body>
            <h1>User Profile</h1>
            <p><strong>Username:</strong> {user[1]}</p>
            <p><strong>Is Admin:</strong> {bool(user[3])}</p>
            <div style="background:#ff0;color:#000;padding:15px;margin:20px 0;">
                <strong>Secret Data:</strong> {user[4]}
            </div>
            <a href="/" style="color:#0ff;">Back</a>
        </body>
        </html>
        '''
    return '<h1>User not found</h1><a href="/">Back</a>'

# VULNERABLE: Path Traversal
@app.route('/read_file')
def read_file():
    filename = request.args.get('filename', 'public.txt')
    
    try:
        # VULNERABLE: No path validation
        with open(filename, 'r') as f:
            content = f.read()
        
        return f'''
        <html>
        <head><style>body{{font-family:monospace;background:#1a1a1a;color:#0f0;padding:50px;}}</style></head>
        <body>
            <h1>File Contents: {filename}</h1>
            <pre style="background:#111;padding:20px;border:1px solid #0f0;">{content}</pre>
            <a href="/" style="color:#0ff;">Back</a>
        </body>
        </html>
        '''
    except Exception as e:
        return f'<h1>Error: {str(e)}</h1><a href="/">Back</a>'

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    # Create a sample file for path traversal
    with open('public.txt', 'w') as f:
        f.write('This is a public file.\nAnyone can read this.\nTry to find other files!')
    
    print("\n" + "="*60)
    print("  VULNERABLE WEB APPLICATION - CYBERSECURITY PRACTICE LAB")
    print("="*60)
    print("\n⚠️  WARNING: This app is INTENTIONALLY VULNERABLE!")
    print("   Only use for learning purposes on your local machine.\n")
    print("🌐 Starting server at: http://127.0.0.1:5000")
    print("="*60 + "\n")
    
    app.run(debug=True, host='127.0.0.1', port=5000)