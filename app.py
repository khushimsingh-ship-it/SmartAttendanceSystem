from flask import Flask, render_template, request, redirect, url_for, session, Response, send_file
import sqlite3
import csv
import datetime
from camera import generate_frames

app = Flask(__name__)
app.secret_key = "smart_attendance_secret"


# ---------------- HOME ----------------
@app.route('/')
def home():
    return redirect(url_for('login'))


# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("attendance.db")
        cursor = conn.cursor()

        cursor.execute("""
        SELECT * FROM admin
        WHERE username=? AND password=?
        """, (username, password))

        admin = cursor.fetchone()

        conn.close()

        if admin:
            session['admin'] = username
            return redirect(url_for('dashboard'))

        return "Invalid Credentials"

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():

    if 'admin' not in session:
        return redirect(url_for('login'))

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    students = cursor.fetchone()[0]

    conn.close()

    total_attendance = 0
    today_attendance = 0

    today = datetime.datetime.now().strftime("%d-%m-%Y")

    try:

        with open("attendance/attendance.csv", "r") as file:

            reader = csv.reader(file)

            for row in reader:

                total_attendance += 1

                if len(row) > 1 and row[1] == today:
                    today_attendance += 1

    except:
        pass


    return render_template(

        "dashboard.html",

        students=students,

        attendance=total_attendance,

        today=today_attendance

    )


# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if 'admin' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':

        name = request.form['name']

        roll_no = request.form['roll_no']

        department = request.form['department']


        conn = sqlite3.connect("attendance.db")
        cursor = conn.cursor()


        cursor.execute("""

        INSERT INTO students

        (name, roll_no, department)

        VALUES (?, ?, ?)

        """,

        (name, roll_no, department)

        )


        conn.commit()

        conn.close()


        return redirect(url_for('dashboard'))


    return render_template("register.html")


# ---------------- CAMERA ----------------
@app.route('/start')
def start():

    if 'admin' not in session:
        return redirect(url_for('login'))

    return render_template("camera.html")


# ---------------- VIDEO ----------------
@app.route('/video')
def video():

    if 'admin' not in session:
        return redirect(url_for('login'))


    return Response(

        generate_frames(),

        mimetype='multipart/x-mixed-replace; boundary=frame'

    )


# ---------------- ATTENDANCE ----------------
@app.route('/attendance')
def attendance():

    if 'admin' not in session:
        return redirect(url_for('login'))

    records = []

    try:

        with open(

                "attendance/attendance.csv",

                "r"

        ) as file:


            reader = csv.reader(file)


            for row in reader:

                records.append(row)

    except:

        pass


    return render_template(

        "attendance.html",

        records=records

    )


# ---------------- EXPORT ----------------
@app.route('/export')
def export():

    if 'admin' not in session:
        return redirect(url_for('login'))


    return send_file(

        "attendance/attendance.csv",

        as_attachment=True

    )


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():

    session.pop(

        'admin',

        None

    )


    return redirect(

        url_for(

            'login'

        )

    )


# ---------------- RUN ----------------
if __name__ == '__main__':

    app.run(

        debug=True

    )