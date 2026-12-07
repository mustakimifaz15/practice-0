from flask import Flask, request, jsonify, render_template
import sqlite3

app = Flask(__name__)
STOREROOM = "database.db"
ALLOWED_FIELDS = {"name", "category", "rarity", "damage", "durability", "price_gold", "stock"}


def open_db():
    conn = sqlite3.connect(STOREROOM)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = open_db()
    try:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS weapons (
                    id          INTEGER PRIMARY KEY,
                    name        TEXT NOT NULL,
                    category    TEXT,
                    rarity      TEXT,
                    damage      INTEGER,
                    durability  INTEGER,
                    price_gold  INTEGER,
                    stock       INTEGER
                )
                """
            )
    finally:
        conn.close()


app.json.sort_keys = False


@app.route("/", methods=["GET"])
def get():
    return "BE is running"


@app.route("/api/health", methods=["GET"])
def get_health():
    return jsonify({"status": 200})


@app.route("/api/weapons", methods=["GET"])
def home():
    conn = open_db()
    try:
        rows = conn.execute("SELECT * FROM weapons").fetchall()
        return jsonify([dict(row) for row in rows])
    finally:
        conn.close()


@app.route("/api/add", methods=["POST"])
def add_weapon():
    data = request.get_json()
    if not data or any(field not in data for field in ALLOWED_FIELDS):
        return jsonify({"error": "All weapon fields are required"}), 400

    conn = open_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO weapons (name, category, rarity, damage, durability, price_gold, stock)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["name"],
                data["category"],
                data["rarity"],
                data["damage"],
                data["durability"],
                data["price_gold"],
                data["stock"],
            ),
        )
        conn.commit()

        new_weapon = cursor.execute(
            "SELECT * FROM weapons WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        return jsonify(dict(new_weapon)), 201
    finally:
        conn.close()


@app.route("/api/edit/<int:weapon_id>", methods=["PATCH"])
def edit_weapon(weapon_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    updates = {k: v for k, v in data.items() if k in ALLOWED_FIELDS}
    if not updates:
        return jsonify({"error": "No valid fields to update"}), 400

    set_clause = ", ".join(f"{key} = ?" for key in updates.keys())
    values = list(updates.values())
    values.append(weapon_id)

    conn = open_db()
    cursor = conn.cursor()

    query = f"UPDATE weapons SET {set_clause} WHERE id = ?"
    cursor.execute(query, values)
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "Weapon not found"}), 404

    updated_weapon = cursor.execute(
        "SELECT * FROM weapons WHERE id = ?", (weapon_id,)
    ).fetchone()
    conn.close()

    return jsonify(dict(updated_weapon)), 200


@app.route("/api/remove/<int:weapon_id>", methods=["DELETE"])
def remove_weapon(weapon_id):
    conn = open_db()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM weapons WHERE id = ?", (weapon_id,))
        weapon = cursor.fetchone()
        if weapon is None:
            return jsonify({"error": "Weapon not found"}), 404

        cursor.execute("DELETE FROM weapons WHERE id = ?", (weapon_id,))
        conn.commit()
        return jsonify({"message": f"weapon {weapon_id} deleted successfully"}), 200
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    app.run(debug=True)


# this is a test comment
