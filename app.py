from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    Response,
    send_file
)

import sqlite3
import csv
import datetime
import cv2
import numpy as np

from camera import process_frame


# ---------------- FLASK APP ----------------

app = Flask(__name__)
app.secret_key = "smart_attendance_secret"


# ============================================================
# DATABASE INITIALIZATION
# ============================================================
def init_database():

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    # Admin table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)

    # Students table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_no TEXT,
            department TEXT
        )
    """)

    # Create default admin if no admin exists
    cursor.execute("SELECT COUNT(*) FROM admin")
    admin_count = cursor.fetchone()[0]

    if admin_count == 0:
        cursor.execute("""
            INSERT INTO admin (username, password)
            VALUES (?, ?)
        """, ("admin", "admin123"))

    conn.commit()
    conn.close()

    # Attendance folder
    import os
    os.makedirs("attendance", exist_ok=True)

    # Attendance CSV
    attendance_file = "attendance/attendance.csv"

    if not os.path.exists(attendance_file):
        with open(attendance_file, "w") as file:
            file.write("Name,Date,Time\n")


# Initialize database when application starts
init_database()


# ============================================================
# HOME
# ============================================================

@app.route('/')
def home():

    return redirect(
        url_for('login')
    )


# ============================================================
# LOGIN
# ============================================================

@app.route(
    '/login',
    methods=['GET', 'POST']
)
def login():

    if request.method == 'POST':

        username = request.form['username']

        password = request.form['password']


        conn = sqlite3.connect(
            "attendance.db"
        )

        cursor = conn.cursor()


        cursor.execute(
            """
            SELECT *
            FROM admin
            WHERE username=?
            AND password=?
            """,
            (username, password)
        )


        admin = cursor.fetchone()


        conn.close()


        if admin:

            session['admin'] = username

            return redirect(
                url_for('dashboard')
            )


        return "Invalid Credentials"


    return render_template(
        "login.html"
    )


# ============================================================
# DASHBOARD
# ============================================================

@app.route('/dashboard')
def dashboard():

    if 'admin' not in session:

        return redirect(
            url_for('login')
        )


    conn = sqlite3.connect(
        "attendance.db"
    )

    cursor = conn.cursor()


    cursor.execute(
        "SELECT COUNT(*) FROM students"
    )

    students = cursor.fetchone()[0]


    conn.close()


    total_attendance = 0

    today_attendance = 0


    today = datetime.datetime.now().strftime(
        "%d-%m-%Y"
    )


    try:

        with open(
            "attendance/attendance.csv",
            "r"
        ) as file:

            reader = csv.reader(file)


            for row in reader:

                total_attendance += 1


                if (
                    len(row) > 1
                    and row[1] == today
                ):

                    today_attendance += 1


    except FileNotFoundError:

        pass


    return render_template(

        "dashboard.html",

        students=students,

        attendance=total_attendance,

        today=today_attendance

    )


# ============================================================
# REGISTER STUDENT
# ============================================================

@app.route(
    '/register',
    methods=['GET', 'POST']
)
def register():

    if 'admin' not in session:

        return redirect(
            url_for('login')
        )


    if request.method == 'POST':

        name = request.form['name']

        roll_no = request.form['roll_no']

        department = request.form['department']


        conn = sqlite3.connect(
            "attendance.db"
        )

        cursor = conn.cursor()


        cursor.execute(
            """
            INSERT INTO students
            (name, roll_no, department)
            VALUES (?, ?, ?)
            """,
            (
                name,
                roll_no,
                department
            )
        )


        conn.commit()

        conn.close()


        return redirect(
            url_for('dashboard')
        )


    return render_template(
        "register.html"
    )


# ============================================================
# CAMERA PAGE
# ============================================================

@app.route('/start')
def start():

    if 'admin' not in session:

        return redirect(
            url_for('login')
        )


    return render_template(
        "camera.html"
    )


# ============================================================
# PROCESS CAMERA FRAME
# ============================================================

@app.route(
    '/process_frame',
    methods=['POST']
)
def process_camera_frame():

    # Check login
    if 'admin' not in session:

        return {
            "error": "Unauthorized"
        }, 401


    # Get image sent by browser
    file = request.files.get(
        'frame'
    )


    if not file:

        return {
            "error": "No frame received"
        }, 400


    try:

        # Read uploaded image
        data = file.read()


        # Convert bytes to NumPy array
        np_array = np.frombuffer(
            data,
            np.uint8
        )


        # Convert image to OpenCV format
        frame = cv2.imdecode(
            np_array,
            cv2.IMREAD_COLOR
        )


        if frame is None:

            return {
                "error": "Invalid image"
            }, 400


        # Face recognition
        processed_frame = process_frame(
            frame
        )


        # Encode processed image
        success, buffer = cv2.imencode(
            '.jpg',
            processed_frame
        )


        if not success:

            return {
                "error": "Could not encode image"
            }, 500


        # Send processed image back
        return Response(
            buffer.tobytes(),
            mimetype='image/jpeg'
        )


    except Exception as e:

        print(
            "Frame processing error:",
            e
        )


        return {
            "error": str(e)
        }, 500


# ============================================================
# ATTENDANCE
# ============================================================

@app.route('/attendance')
def attendance():

    if 'admin' not in session:

        return redirect(
            url_for('login')
        )


    records = []


    try:

        with open(
            "attendance/attendance.csv",
            "r"
        ) as file:

            reader = csv.reader(file)


            for row in reader:

                records.append(row)


    except FileNotFoundError:

        pass


    return render_template(

        "attendance.html",

        records=records

    )


# ============================================================
# EXPORT ATTENDANCE
# ============================================================

@app.route('/export')
def export():

    if 'admin' not in session:

        return redirect(
            url_for('login')
        )


    return send_file(

        "attendance/attendance.csv",

        as_attachment=True

    )


# ============================================================
# LOGOUT
# ============================================================

@app.route('/logout')
def logout():

    session.pop(
        'admin',
        None
    )


    return redirect(
        url_for('login')
    )


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == '__main__':

    app.run(
        debug=True
    )