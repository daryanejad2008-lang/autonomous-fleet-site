from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)
DB = "north.db"

def query(sql, args=()):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    rows = con.execute(sql, args).fetchall()
    con.close()
    return rows

@app.route("/")
def index():
    aircraft = query("SELECT * FROM Aircraft")
    total = len(aircraft)
    active = sum(1 for a in aircraft if a["status"] == "ACTIVE")
    repair = sum(1 for a in aircraft if a["status"] == "REPAIR")
    retired = sum(1 for a in aircraft if a["status"] == "RETIRED")
    return render_template("index.html", aircraft=aircraft, total=total, active=active, repair=repair, retired=retired)

@app.route("/components")
def components():
    search = request.args.get("q", "")
    condition = request.args.get("condition", "")
    sql = "SELECT c.*, a.tail_number FROM Components c JOIN Aircraft a ON c.aircraft_id = a.aircraft_id WHERE 1=1"
    args = []
    if search:
        sql += " AND c.component_name LIKE ?"
        args.append(f"%{search}%")
    if condition:
        sql += " AND c.condition_status = ?"
        args.append(condition)
    rows = query(sql, args)
    return render_template("components.html", rows=rows, search=search, condition=condition)

@app.route("/flight_logs")
def flight_logs():
    search = request.args.get("q", "")
    sql = "SELECT f.*, a.tail_number FROM Flight_Logs f JOIN Aircraft a ON f.aircraft_id = a.aircraft_id WHERE 1=1"
    args = []
    if search:
        sql += " AND (f.mission_name LIKE ? OR f.pilot_operator LIKE ?)"
        args.extend([f"%{search}%", f"%{search}%"])
    sql += " ORDER BY f.departure_time DESC"
    rows = query(sql, args)
    return render_template("flight_logs.html", rows=rows, search=search)

@app.route("/telemetry")
def telemetry():
    flight_id = request.args.get("flight_id", "")
    flights = query("SELECT flight_id, mission_name FROM Flight_Logs ORDER BY departure_time DESC")
    sql = "SELECT t.*, f.mission_name FROM Sensor_Telemetry t JOIN Flight_Logs f ON t.flight_id = f.flight_id WHERE 1=1"
    args = []
    if flight_id:
        sql += " AND t.flight_id = ?"
        args.append(flight_id)
    sql += " ORDER BY t.timestamp DESC LIMIT 300"
    rows = query(sql, args)
    return render_template("telemetry.html", rows=rows, flights=flights, selected=flight_id)

if __name__ == "__main__":
    app.run(debug=True)
