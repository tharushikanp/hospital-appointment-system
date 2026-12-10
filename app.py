import os
import sqlite3
from datetime import date
from functools import wraps

from flask import (Flask, flash, g, jsonify, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-change-me")
DB = os.environ.get("HOSPITAL_DB", os.path.join(os.path.dirname(__file__), "hospital.db"))
SLOTS = [f"{h:02d}:{m:02d}" for h in range(9, 17) for m in (0, 30)]

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('patient','doctor','admin')));
CREATE TABLE IF NOT EXISTS doctors(
  id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
  specialty TEXT NOT NULL, fee REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS appointments(
  id INTEGER PRIMARY KEY, patient_id INTEGER NOT NULL REFERENCES users(id),
  doctor_id INTEGER NOT NULL REFERENCES doctors(id), date TEXT NOT NULL,
  time TEXT NOT NULL, reason TEXT, status TEXT NOT NULL DEFAULT 'Pending');
CREATE UNIQUE INDEX IF NOT EXISTS uq_slot ON appointments(doctor_id, date, time)
  WHERE status != 'Cancelled';
"""


def add_user(c, name, email, pw, role):
    cur = c.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                    (name, email, generate_password_hash(pw), role))
    return cur.lastrowid


def init_db():
    c = sqlite3.connect(DB)
    c.executescript(SCHEMA)
    if not c.execute("SELECT 1 FROM users").fetchone():
        add_user(c, "Administrator", "admin@hospital.local", "admin123", "admin")
        for n, e, s, f in [("Dr. Silva", "silva@hospital.local", "Cardiology", 3000),
                           ("Dr. Perera", "perera@hospital.local", "General Medicine", 2000)]:
            uid = add_user(c, n, e, "doctor123", "doctor")
            c.execute("INSERT INTO doctors(user_id,specialty,fee) VALUES(?,?,?)", (uid, s, f))
        c.commit()
    c.close()


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_):
    d = g.pop("db", None)
    if d:
        d.close()


def login_required(*roles):
    def deco(f):
        @wraps(f)
        def wrap(*a, **k):
            if "uid" not in session:
                return redirect(url_for("login"))
            if roles and session["role"] not in roles:
                flash("Access denied.", "error")
                return redirect(url_for("dashboard"))
            return f(*a, **k)
        return wrap
    return deco


@app.route("/")
def index():
    return redirect(url_for("dashboard" if "uid" in session else "login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        n, e, p = (request.form.get(k, "").strip() for k in ("name", "email", "password"))
        if not (n and e and len(p) >= 6):
            flash("Fill all fields (password min 6 chars).", "error")
        else:
            try:
                add_user(db(), n, e.lower(), p, "patient")
                db().commit()
                flash("Registered. Please log in.", "ok")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("Email already registered.", "error")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = db().execute("SELECT * FROM users WHERE email=?",
                         (request.form.get("email", "").strip().lower(),)).fetchone()
        if u and check_password_hash(u["password"], request.form.get("password", "")):
            session.clear()
            session.update(uid=u["id"], name=u["name"], role=u["role"])
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


BASE_Q = ("SELECT a.*, p.name patient_name, du.name doctor_name, d.specialty FROM appointments a "
          "JOIN users p ON p.id=a.patient_id JOIN doctors d ON d.id=a.doctor_id "
          "JOIN users du ON du.id=d.user_id ")


@app.route("/dashboard")
@login_required()
def dashboard():
    r, uid = session["role"], session["uid"]
    if r == "patient":
        rows = db().execute(BASE_Q + "WHERE a.patient_id=? ORDER BY date,time", (uid,)).fetchall()
    elif r == "doctor":
        rows = db().execute(BASE_Q + "WHERE d.user_id=? ORDER BY date,time", (uid,)).fetchall()
    else:
        rows = db().execute(BASE_Q + "ORDER BY date,time").fetchall()
    doctors = db().execute("SELECT d.*, u.name, u.email FROM doctors d JOIN users u ON u.id=d.user_id").fetchall()
    return render_template("dashboard.html", rows=rows, doctors=doctors)


@app.route("/slots")
@login_required("patient")
def slots():
    taken = {r["time"] for r in db().execute(
        "SELECT time FROM appointments WHERE doctor_id=? AND date=? AND status!='Cancelled'",
        (request.args.get("doctor"), request.args.get("date")))}
    return jsonify([s for s in SLOTS if s not in taken])


@app.route("/book", methods=["GET", "POST"])
@login_required("patient")
def book():
    doctors = db().execute("SELECT d.*, u.name FROM doctors d JOIN users u ON u.id=d.user_id").fetchall()
    if request.method == "POST":
        f = request.form
        ok = (f.get("date", "") >= date.today().isoformat() and f.get("time") in SLOTS
              and db().execute("SELECT 1 FROM doctors WHERE id=?", (f.get("doctor"),)).fetchone())
        if not ok:
            flash("Invalid doctor, date or time.", "error")
        else:
            try:
                db().execute("INSERT INTO appointments(patient_id,doctor_id,date,time,reason) VALUES(?,?,?,?,?)",
                             (session["uid"], f["doctor"], f["date"], f["time"], f.get("reason", "")))
                db().commit()
                flash("Appointment requested. Waiting for doctor confirmation.", "ok")
                return redirect(url_for("dashboard"))
            except sqlite3.IntegrityError:
                flash("That slot was just taken. Choose another.", "error")
    return render_template("book.html", doctors=doctors, today=date.today().isoformat())


@app.route("/status/<int:aid>/<new>", methods=["POST"])
@login_required("patient", "doctor", "admin")
def status(aid, new):
    a = db().execute(BASE_Q.replace("SELECT a.*", "SELECT a.*, d.user_id duid") + "WHERE a.id=?", (aid,)).fetchone()
    role, uid = session["role"], session["uid"]
    allowed = {"patient": {"Cancelled"}, "doctor": {"Confirmed", "Completed", "Cancelled"},
               "admin": {"Confirmed", "Completed", "Cancelled"}}[role]
    owner = (role == "admin" or (role == "patient" and a and a["patient_id"] == uid)
             or (role == "doctor" and a and a["duid"] == uid))
    if a and owner and new in allowed and a["status"] not in ("Cancelled", "Completed"):
        db().execute("UPDATE appointments SET status=? WHERE id=?", (new, aid))
        db().commit()
        flash(f"Appointment {new.lower()}.", "ok")
    else:
        flash("Action not allowed.", "error")
    return redirect(url_for("dashboard"))


@app.route("/admin/doctors", methods=["POST"])
@login_required("admin")
def add_doctor():
    f = request.form
    try:
        uid = add_user(db(), f["name"], f["email"].lower(), f["password"], "doctor")
        db().execute("INSERT INTO doctors(user_id,specialty,fee) VALUES(?,?,?)",
                     (uid, f["specialty"], f.get("fee") or 0))
        db().commit()
        flash("Doctor added.", "ok")
    except (sqlite3.IntegrityError, KeyError):
        flash("Could not add doctor (duplicate email or missing data).", "error")
    return redirect(url_for("dashboard"))


init_db()
if __name__ == "__main__":
    app.run(debug=True)
