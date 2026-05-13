# app.py

from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

DATABASE = "sqlite.db"


# -----------------------------
# DATABASE CONNECTION
# -----------------------------
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# -----------------------------
# CREATE TABLE
# -----------------------------
def create_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS shoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            shoe_name TEXT NOT NULL,
            brand TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            source TEXT NOT NULL,
            destination TEXT NOT NULL,
            delivery_status TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


create_table()


# -----------------------------
# HOME PAGE
# -----------------------------
@app.route('/')
def index():
    return render_template('index.html')


# -----------------------------
# CREATE OPERATION
# -----------------------------
@app.route('/create', methods=['GET', 'POST'])
def create():
    if request.method == 'POST':
        shoe_name = request.form['shoe_name']
        brand = request.form['brand']
        quantity = request.form['quantity']
        source = request.form['source']
        destination = request.form['destination']
        delivery_status = request.form['delivery_status']

        conn = get_db_connection()
        conn.execute("""
            INSERT INTO shoes 
            (shoe_name, brand, quantity, source, destination, delivery_status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (shoe_name, brand, quantity, source, destination, delivery_status))

        conn.commit()
        conn.close()

        return redirect(url_for('read'))

    return render_template('create.html')


# -----------------------------
# READ OPERATION
# -----------------------------
@app.route('/read')
def read():
    conn = get_db_connection()
    shoes = conn.execute("SELECT * FROM shoes").fetchall()
    conn.close()

    return render_template('read.html', shoes=shoes)


# -----------------------------
# UPDATE OPERATION
# -----------------------------
@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update(id):
    conn = get_db_connection()
    shoe = conn.execute("SELECT * FROM shoes WHERE id=?", (id,)).fetchone()

    if request.method == 'POST':
        shoe_name = request.form['shoe_name']
        brand = request.form['brand']
        quantity = request.form['quantity']
        source = request.form['source']
        destination = request.form['destination']
        delivery_status = request.form['delivery_status']

        conn.execute("""
            UPDATE shoes
            SET shoe_name=?,
                brand=?,
                quantity=?,
                source=?,
                destination=?,
                delivery_status=?
            WHERE id=?
        """, (
            shoe_name,
            brand,
            quantity,
            source,
            destination,
            delivery_status,
            id
        ))

        conn.commit()
        conn.close()

        return redirect(url_for('read'))

    conn.close()
    return render_template('update.html', shoe=shoe)


# -----------------------------
# DELETE OPERATION
# -----------------------------
@app.route('/delete/<int:id>', methods=['GET', 'POST'])
def delete(id):
    conn = get_db_connection()
    shoe = conn.execute("SELECT * FROM shoes WHERE id=?", (id,)).fetchone()

    if request.method == 'POST':
        conn.execute("DELETE FROM shoes WHERE id=?", (id,))
        conn.commit()
        conn.close()

        return redirect(url_for('read'))

    conn.close()
    return render_template('delete.html', shoe=shoe)


# -----------------------------
# CHART PAGE
# -----------------------------
@app.route('/chart')
def chart():

    conn = get_db_connection()

    delivered = conn.execute("""
        SELECT COUNT(*) FROM shoes
        WHERE delivery_status='Delivered'
    """).fetchone()[0]

    pending = conn.execute("""
        SELECT COUNT(*) FROM shoes
        WHERE delivery_status='Pending'
    """).fetchone()[0]

    transit = conn.execute("""
        SELECT COUNT(*) FROM shoes
        WHERE delivery_status='In Transit'
    """).fetchone()[0]

    total = conn.execute("""
        SELECT SUM(quantity) FROM shoes
    """).fetchone()[0]

    if total is None:
        total = 0

    conn.close()

    return render_template(
        'chart.html',
        delivered=delivered,
        pending=pending,
        transit=transit,
        total=total
    )


if __name__ == '__main__':
    app.run(debug=True)