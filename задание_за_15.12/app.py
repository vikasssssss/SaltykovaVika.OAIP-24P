from flask import Flask, render_template, request, redirect, flash
import sqlite3

app = Flask(__name__)

app.secret_key = "secret"

applications = []

def init_db():
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            direction TEXT NOT NULL,
            goal TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/result", methods=["POST"])
def result():
    name = request.form.get("username", "").strip()
    age_text = request.form.get("age", "")
    direction = request.form.get("direction", "")
    goal = request.form.get("goal", "").strip()

    if not name:
        return render_template(
            "index.html",
            error="Введите имя."
        )

    if len(goal) < 5:
        return render_template(
            "index.html",
            error="Цель должна содержать минимум 5 символов."
        )

    try:
        age = int(age_text)
    except ValueError:
        return render_template(
            "index.html",
            error="Возраст должен быть числом."
        )

    if age < 14 or age > 100:
        return render_template(
            "index.html",
            error="Возраст должен быть от 14 до 100 лет."
        )

    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO applications (name, age, direction, goal) VALUES (?, ?, ?, ?)",
        (name, age, direction, goal)
    )
    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        name=name,
        age=age,
        direction=direction,
        goal=goal
    )

@app.route("/applications")
def show_applications():
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM applications ORDER BY id DESC")
    applications = cursor.fetchall()
    total = len(applications)
    conn.close()
    return render_template("applications.html",
                           applications=applications,
                           total=total)

@app.route("/delete/<int:application_id>", methods=["POST"])
def delete_application(application_id):
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM applications WHERE id = ?",
        (application_id,)
    )

    conn.commit()
    conn.close()
    flash("Заявка успешно удалена!")
    return redirect("/applications")

@app.route("/edit/<int:application_id>", methods=["GET", "POST"])
def edit_application(application_id):
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form["username"].strip()
        age = request.form["age"]
        direction = request.form["direction"]
        goal = request.form["goal"].strip()



        cursor.execute(
            """UPDATE applications
               SET name = ?, age = ?, direction = ?, goal = ?
               WHERE id = ?""",
            (name, age, direction, goal, application_id)
        )
        conn.commit()
        conn.close()
        return redirect("/applications")

    cursor.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application_id,)
    )
    application = cursor.fetchone()
    conn.close()

    if application is None:
        return "Заявка не найдена", 404

    return render_template("edit.html", application=application)





if __name__ == "__main__":
    init_db()
    app.run(debug=True)