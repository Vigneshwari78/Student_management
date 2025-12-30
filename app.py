from flask import Flask, render_template, request, redirect, session
from db import get_connection

app = Flask(__name__)
app.secret_key = "your_secret_key"

# ---------------- Login ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        con = get_connection()
        cursor = con.cursor()
        cursor.execute("SELECT * FROM admin WHERE username=%s AND password=%s",
                       (username, password))
        user = cursor.fetchone()

        if user:
            session["admin"] = username
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid Credentials")

    return render_template("login.html")

# ---------------- Dashboard ----------------
@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect("/")

    con = get_connection()
    cursor = con.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total FROM students")
    total = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS boys FROM students WHERE LOWER(gender)='male'")
    boys = cursor.fetchone()["boys"]

    cursor.execute("SELECT COUNT(*) AS girls FROM students WHERE LOWER(gender)='female'")
    girls = cursor.fetchone()["girls"]

    cursor.execute("SELECT * FROM students ORDER BY id DESC LIMIT 5")
    students = cursor.fetchall()

    return render_template("dashboard.html", total=total, boys=boys, girls=girls, students=students)


# ---------------- Add Student ----------------
@app.route("/add", methods=["GET", "POST"])
def add_student():
    if "admin" not in session:
        return redirect("/")
    
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        course = request.form.get("course")
        gender = request.form.get("gender")
        age = request.form.get("age")

        con = get_connection()
        cursor = con.cursor()
        cursor.execute("INSERT INTO students(name, email, course, gender, age) VALUES (%s,%s,%s,%s,%s)",
                       (name, email, course, gender, age))
        con.commit()
        return redirect("/dashboard")

    return render_template("add_student.html")

# ---------------- View Students ----------------
@app.route("/view")
def view_students():
    if "admin" not in session:
        return redirect("/")
    
    con = get_connection()
    cursor = con.cursor()
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    return render_template("views_student.html", students=students)

# ---------------- Edit Student ----------------
@app.route("/edit/<id>", methods=["GET", "POST"])
def edit_student(id):
    if "admin" not in session:
        return redirect("/")
    
    con = get_connection()
    cursor = con.cursor()

    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        course = request.form.get("course")
        gender = request.form.get("gender",None)
        age = request.form.get("age")

        cursor.execute("""
            UPDATE students 
            SET name=%s, email=%s, course=%s,gender=%s, age=%s 
            WHERE id=%s
        """, (name, email, course, gender, age, id))

        con.commit()
        # return redirect("/view")
        return redirect('/manage_students')

    cursor.execute("SELECT * FROM students WHERE id=%s", (id,))
    student = cursor.fetchone()

    return render_template("edit_student.html", student=student)


# ---------------- Delete Student ----------------
@app.route("/delete/<id>")
def delete_student(id):
    if "admin" not in session:
        return redirect("/")

    con = get_connection()
    cursor = con.cursor()
    cursor.execute("DELETE FROM students WHERE id=%s", (id,))
    con.commit()
    #  return redirect('/view   )
    return redirect("/manage_students")
#--------------------------manage_students---------
@app.route("/manage_students")
def manage_students():
    if "admin" not in session:
        return redirect("/")

    con = get_connection()
    cursor = con.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students ORDER BY id DESC")
    students = cursor.fetchall()
    
    return render_template("manage_students.html", students=students)


@app.route("/add_from_manage", methods=["POST"])
def add_from_manage():
    if "admin" not in session:
        return redirect("/")

    name = request.form.get("name")
    email = request.form.get("email")
    course = request.form.get("course")
    gender = request.form.get("gender")
    age = request.form.get("age")

    con = get_connection()
    cursor = con.cursor()
    cursor.execute(
        "INSERT INTO students(name,email,course,gender,age) VALUES (%s,%s,%s,%s,%s)",
        (name,email,course,gender,age)
    )
    con.commit()
    return redirect("/manage_students")



# ---------------- Logout ----------------
@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
