import os
import socket
import threading
import qrcode
from flask import Flask, send_from_directory, request, redirect, url_for, session, render_template_string
from tkinter import Tk, Label, Button, filedialog
from PIL import Image, ImageTk

# SELECT FOLDER

DIRECTORY_PATH = filedialog.askdirectory(title="Select Folder To Share")

if not DIRECTORY_PATH:
    print("No folder selected. Exiting.")
    exit()

# FLASK SETUP

flask_app = Flask(__name__)
flask_app.secret_key = "supersecretkey"
users = {}


# REGISTER PAGE (FIRST PAGE)


register_page = """
<!DOCTYPE html>
<html>
<head>
<title>Register</title>
<style>
body {
    background: #000000;   /* BLACK BACKGROUND */
    font-family: Arial;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
}

.container {
    background: #1c1c1c;
    padding: 40px;
    border-radius: 15px;
    width: 320px;
    text-align: center;
    box-shadow: 0px 10px 30px rgba(255,255,255,0.1);
}

h2 {
    color: white;
}

input {
    width: 90%;
    padding: 10px;
    margin: 10px 0;
    border-radius: 8px;
    border: none;
    background: #2c2c2c;
    color: white;
}

button {
    width: 100%;
    padding: 10px;
    background: #ff4b5c;
    border: none;
    color: white;
    border-radius: 8px;
    cursor: pointer;
}

button:hover {
    background: #e04352;
}

a {
    display: block;
    margin-top: 15px;
    color: #ff4b5c;
    text-decoration: none;
}
</style>
</head>
<body>
<div class="container">
<h2>Create Account</h2>
<form method="POST">
<input type="text" name="username" placeholder="Username" required>
<input type="password" name="password" placeholder="Password" required>
<button type="submit">Register</button>
</form>
<a href="/login">Already have an account?</a>
</div>
</body>
</html>
"""

# LOGIN PAGE


login_page = """
<!DOCTYPE html>
<html>
<head>
<title>Login</title>
<style>
body {
    background: #000000;  /* BLACK BACKGROUND */
    font-family: Arial;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
}

.container {
    background: #1c1c1c;
    padding: 40px;
    border-radius: 15px;
    width: 320px;
    text-align: center;
    box-shadow: 0px 10px 30px rgba(255,255,255,0.1);
}

h2 {
    color: white;
}

input {
    width: 90%;
    padding: 10px;
    margin: 10px 0;
    border-radius: 8px;
    border: none;
    background: #2c2c2c;
    color: white;
}

button {
    width: 100%;
    padding: 10px;
    background: #4e9af1;
    border: none;
    color: white;
    border-radius: 8px;
    cursor: pointer;
}

button:hover {
    background: #357bd8;
}

a {
    display: block;
    margin-top: 15px;
    color: #4e9af1;
    text-decoration: none;
}
</style>
</head>
<body>
<div class="container">
<h2>Login</h2>
<form method="POST">
<input type="text" name="username" placeholder="Username" required>
<input type="password" name="password" placeholder="Password" required>
<button type="submit">Login</button>
</form>
<a href="/">Create Account</a>
</div>
</body>
</html>
"""


# FILE PAGE


def generate_file_page():
    files = os.listdir(DIRECTORY_PATH)
    file_links = ""
    for file in files:
        file_links += f'<a class="file-btn" href="/download/{file}">{file}</a>'

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
    <title>Available Files</title>
    <style>
    body {{
        margin: 0;
        font-family: Arial;
        background: linear-gradient(to right, #00c6ff, #0072ff);
        display: flex;
        justify-content: center;
        align-items: center;
        height: 100vh;
    }}

    .container {{
        background: rgba(255,255,255,0.85);
        padding: 40px;
        border-radius: 20px;
        width: 400px;
        text-align: center;
        box-shadow: 0px 10px 30px rgba(0,0,0,0.3);
    }}

    h2 {{
        color: black;   /* TEXT BLACK */
    }}

    .file-btn {{
        display: block;
        padding: 12px;
        margin: 10px 0;
        background: white;
        color: black;   /* FILE NAME BLACK */
        text-decoration: none;
        border-radius: 10px;
        font-weight: bold;
    }}

    .file-btn:hover {{
        background: #0072ff;
        color: white;
    }}

    .logout {{
        display: inline-block;
        margin-top: 20px;
        padding: 10px 20px;
        background: #ff4b5c;
        color: white;
        border-radius: 8px;
        text-decoration: none;
    }}
    </style>
    </head>
    <body>
    <div class="container">
        <h2>Available Files</h2>
        {file_links}
        <a class="logout" href="/logout">Logout</a>
    </div>
    </body>
    </html>
    """

# ROUTES


@flask_app.route('/', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username in users:
            return "User already exists!"

        users[username] = password
        return redirect(url_for('login'))

    return render_template_string(register_page)


@flask_app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username in users and users[username] == password:
            session['logged_in'] = True
            return redirect(url_for('files'))

        return "Invalid Credentials"

    return render_template_string(login_page)


@flask_app.route('/files')
def files():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    return generate_file_page()


@flask_app.route('/download/<path:filename>')
def download_file(filename):
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    return send_from_directory(DIRECTORY_PATH, filename, as_attachment=True)


@flask_app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))


# SERVER START


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    ip = s.getsockname()[0]
    s.close()
    return ip


def start_server():
    local_ip = get_local_ip()
    base_url = f"http://{local_ip}:5000/"

    qr = qrcode.make(base_url)
    qr.save("qrcode.png")

    img = Image.open("qrcode.png")
    img = img.resize((250, 250))
    img_tk = ImageTk.PhotoImage(img)

    qr_label.config(image=img_tk)
    qr_label.image = img_tk

    threading.Thread(target=lambda: flask_app.run(host='0.0.0.0', port=5000)).start()


# TKINTER GUI


root = Tk()
root.title("QR File Sharing App")

Label(root, text="QR Code File Sharing", font=("Arial", 16)).pack(pady=10)
Button(root, text="Start Server", command=start_server).pack(pady=10)

qr_label = Label(root)
qr_label.pack(pady=10)

root.mainloop()