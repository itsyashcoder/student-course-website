from flask import Flask, render_template, request, redirect, session, flash
from flask_mysqldb import MySQL
import os

app = Flask(__name__)
app.secret_key = "yash123"

# -----------------------
# DATABASE CONFIGURATION
# -----------------------
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'study_center'
app.config['MYSQL_PORT'] = 3307

mysql = MySQL(app)

# -----------------------
# HOME
# -----------------------
@app.route('/')
def home():
    return render_template('index.html')


# -----------------------
# REGISTER
# -----------------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()

        cur.execute("SELECT * FROM student WHERE S_email=%s", (email,))
        existing = cur.fetchone()

        if existing:
            flash("Email already registered! Please login.", "danger")
            cur.close()
            return redirect('/register')

        cur.execute("""
            INSERT INTO student (S_name, S_email, S_pass)
            VALUES (%s,%s,%s)
        """, (name, email, password))

        mysql.connection.commit()
        cur.close()

        flash("Registration Successful!", "success")
        return redirect('/login')

    return render_template('register.html')


# -----------------------
# LOGIN
# -----------------------
@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        role = request.form['role']
        email = request.form['S_email']
        password = request.form['password']

        cur = mysql.connection.cursor()

        # ADMIN LOGIN
        if role == "admin":

            if email == "admin@gmail.com" and password == "admin123":
                session['admin'] = email
                flash("Admin Login Successful","success")
                return redirect('/admin')
            else:
                flash("Invalid Admin Credentials","danger")

        # STUDENT LOGIN
        elif role == "student":

            cur.execute("""
                SELECT * FROM student
                WHERE S_email=%s AND S_pass=%s
            """,(email,password))

            student = cur.fetchone()

            if student:
                session['student_id'] = student[0]
                session['student_name'] = student[1]

                flash("Student Login Successful","success")
                cur.close()
                return redirect('/student')
            else:
                flash("Invalid Student Credentials","danger")

        cur.close()

    return render_template('login.html')


# -----------------------
# ADMIN DASHBOARD
# -----------------------
@app.route('/admin')
def admin():

    if 'admin' not in session:
        flash("Please login first","danger")
        return redirect('/login')

    cur = mysql.connection.cursor()

    cur.execute("SELECT * FROM student")
    students = cur.fetchall()

    cur.execute("SELECT COUNT(*) FROM student")
    students_count = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM courses")
    courses_count = cur.fetchone()[0]

    cur.close()

    return render_template(
        'admin_dashboard.html',
        students=students,
        students_count=students_count,
        courses_count=courses_count
    )


# -----------------------
# ADMIN SYLLABUS
# -----------------------
@app.route('/admin_syllabus')
def admin_syllabus():

    if 'admin' not in session:
        return redirect('/login')

    return render_template('admin_syllabus.html')


# -----------------------
# ADMIN MATERIAL PAGE
# -----------------------
@app.route('/admin_material')
def admin_material():

    if 'admin' not in session:
        return redirect('/login')

    return render_template('materials.html')


# -----------------------
# STUDENT DASHBOARD
# -----------------------
@app.route('/student')
def student():

    if 'student_id' not in session:
        flash("Please login first","danger")
        return redirect('/login')

    return render_template(
        'student_dashboard.html',
        name=session['student_name']
    )


# -----------------------
# STUDENT MATERIAL PAGE
# -----------------------
@app.route('/materials')
def materials():

    if 'student_id' not in session:
        return redirect('/login')

    folder = "static/material"
    files = os.listdir(folder)

    return render_template("materials.html", files=files)


# -----------------------
# SYLLABUS PAGE
# -----------------------
@app.route('/syllabus')
def syllabus():
    return render_template('syllabus.html')


# -----------------------
# COURSES
# -----------------------
# -----------------------
# COURSES
# -----------------------
@app.route('/courses', methods=['GET','POST'])
def courses():

    # allow both admin and student
    if 'admin' not in session and 'student_id' not in session:
        flash("Please login first","danger")
        return redirect('/login')

    cur = mysql.connection.cursor()

    # Only admin can add course
    if request.method == 'POST' and 'admin' in session:

        name = request.form['name']
        fees = request.form['fees']

        cur.execute("""
            INSERT INTO courses (course_name,fees)
            VALUES (%s,%s)
        """,(name,fees))

        mysql.connection.commit()
        flash("Course Added Successfully","success")

    cur.execute("SELECT * FROM courses")
    courses = cur.fetchall()

    cur.close()

    return render_template('courses.html', courses=courses)
# -----------------------
# LOGOUT
# -----------------------
@app.route('/logout')
def logout():

    session.clear()
    flash("Logged out successfully","success")
    return redirect('/login')

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
# -----------------------
# RUN APP
# -----------------------
if __name__ == '__main__':

    app.run(debug=True)
