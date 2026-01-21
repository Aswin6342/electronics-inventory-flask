from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# ---------- DATABASE FUNCTION ----------
def get_db_connection():
    conn = sqlite3.connect("components.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------- HOME: SHOW COMPONENTS ----------
@app.route("/")
def index():
    conn = get_db_connection()
    components = conn.execute("SELECT * FROM components").fetchall()
    conn.close()
    return render_template("index.html", components=components)

# ---------- ADD COMPONENT ----------
@app.route("/add", methods=["GET", "POST"])
def add_component():
    if request.method == "POST":
        name = request.form["name"]
        ctype = request.form["type"]
        value = request.form["value"]
        quantity = request.form["quantity"]

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO components (name, type, value, quantity) VALUES (?, ?, ?, ?)",
            (name, ctype, value, quantity),
        )
        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("add.html")

@app.route("/delete/<int:id>")
def delete_component(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM components WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")

# ---------- EDIT COMPONENT ----------
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_component(id):
    conn = get_db_connection()
    component = conn.execute("SELECT * FROM components WHERE id = ?", (id,)).fetchone()

    if request.method == "POST":
        name = request.form["name"]
        ctype = request.form["type"]
        value = request.form["value"]
        quantity = request.form["quantity"]

        conn.execute(
            "UPDATE components SET name = ?, type = ?, value = ?, quantity = ? WHERE id = ?",
            (name, ctype, value, quantity, id),
        )
        conn.commit()
        conn.close()
        return redirect("/")

    conn.close()
    return render_template("edit.html", component=component)

@app.route("/calculator", methods=["GET", "POST"])
def calculator():
    result = None

    if request.method == "POST":
        vs = float(request.form["vs"])
        vf = float(request.form["vf"])
        current = float(request.form["current"]) / 1000  # mA → A

        resistance = (vs - vf) / current
        result = round(resistance, 2)

    return render_template("calculator.html", result=result)


@app.route("/resistor", methods=["GET", "POST"])
def resistor_calculator():
    result = None

    color_codes = {
        "black": 0,
        "brown": 1,
        "red": 2,
        "orange": 3,
        "yellow": 4,
        "green": 5,
        "blue": 6,
        "violet": 7,
        "grey": 8,
        "white": 9,
    }

    multipliers = {
        "black": 1,
        "brown": 10,
        "red": 100,
        "orange": 1000,
        "yellow": 10000,
        "green": 100000,
        "blue": 1000000,
    }

    if request.method == "POST":
        b1 = request.form["band1"]
        b2 = request.form["band2"]
        mul = request.form["multiplier"]

        value = (color_codes[b1] * 10 + color_codes[b2]) * multipliers[mul]
        result = value

    return render_template("resistor.html", result=result)

@app.route("/api/led", methods=["POST"])
def led_api():
    data = request.get_json()

    vs = float(data["vs"])
    vf = float(data["vf"])
    current = float(data["current"]) / 1000  # mA → A

    resistance = (vs - vf) / current
    return {"result": round(resistance, 2)}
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

    return {"result": value}
@app.route("/tools")
def tools():
    return render_template("tools.html")



# ---------- MAIN ----------
if __name__ == "__main__":
    app.run()



