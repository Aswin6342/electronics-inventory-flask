from flask import Flask, render_template, request, redirect, jsonify
import os
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)

# ================= DATABASE CONNECTION =================
def get_db_connection():
    DATABASE_URL = os.environ.get("DATABASE_URL")

    conn = psycopg2.connect(
        DATABASE_URL,
        cursor_factory=RealDictCursor,
        sslmode="require"
    )
    return conn


# ================= HOME =================
@app.route("/")
def index():
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM components ORDER BY id DESC")
    components = cur.fetchall()

    cur.close()
    conn.close()

    return render_template("index.html", components=components)


# ================= ADD COMPONENT =================
@app.route("/add", methods=["GET", "POST"])
def add_component():
    if request.method == "POST":
        name = request.form["name"]
        ctype = request.form["type"]
        value = request.form["value"]
        quantity = request.form["quantity"]

        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO components (name, type, value, quantity)
            VALUES (%s, %s, %s, %s)
            """,
            (name, ctype, value, quantity)
        )

        conn.commit()
        cur.close()
        conn.close()

        return redirect("/")

    return render_template("add.html")


# ================= EDIT COMPONENT =================
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_component(id):
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        ctype = request.form["type"]
        value = request.form["value"]
        quantity = request.form["quantity"]

        cur.execute(
            """
            UPDATE components
            SET name=%s, type=%s, value=%s, quantity=%s
            WHERE id=%s
            """,
            (name, ctype, value, quantity, id)
        )

        conn.commit()
        cur.close()
        conn.close()

        return redirect("/")

    cur.execute("SELECT * FROM components WHERE id=%s", (id,))
    component = cur.fetchone()

    cur.close()
    conn.close()

    return render_template("edit.html", component=component)


# ================= DELETE COMPONENT =================
@app.route("/delete/<int:id>")
def delete_component(id):
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM components WHERE id=%s", (id,))
    conn.commit()

    cur.close()
    conn.close()

    return redirect("/")


# ================= LED CALCULATOR API =================
@app.route("/api/led", methods=["POST"])
def led_api():
    data = request.get_json()

    vs = float(data["vs"])
    vf = float(data["vf"])
    current = float(data["current"]) / 1000  # mA → A

    resistance = (vs - vf) / current

    return jsonify({"result": round(resistance, 2)})


# ================= RESISTOR CALCULATOR API =================
@app.route("/api/resistor", methods=["POST"])
def resistor_api():
    data = request.get_json()

    color_codes = {
        "black": 0, "brown": 1, "red": 2, "orange": 3, "yellow": 4,
        "green": 5, "blue": 6, "violet": 7, "grey": 8, "white": 9
    }

    multipliers = {
        "black": 1, "brown": 10, "red": 100, "orange": 1000,
        "yellow": 10000, "green": 100000, "blue": 1000000
    }

    b1 = data["band1"]
    b2 = data["band2"]
    mul = data["multiplier"]

    value = (color_codes[b1] * 10 + color_codes[b2]) * multipliers[mul]

    return jsonify({"result": value})


# ================= TOOLS PAGE =================
@app.route("/tools")
def tools():
    return render_template("tools.html")


# ================= MAIN =================
if __name__ == "__main__":
    app.run()
