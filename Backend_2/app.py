# app.py - FINAL PERFORMANCE OPTIMIZED BACKEND

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField, SelectField
from wtforms.validators import DataRequired
import os
import random
import time
import numpy as np
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = os.urandom(24)

# --- CONFIGURATION & GLOBAL DATA ---

USERS = {
    "admin": generate_password_hash("digitaltwin123"),
    "maintenance": generate_password_hash("fixitnow")
}

# Enterprise Audit Trail
AUDIT_TRAIL = [
    {"timestamp": "2025-10-25 08:00:00", "user": "System", "action": "Shift Handover - Morning Shift Started"},
    {"timestamp": "2025-10-25 09:15:22", "user": "Admin", "action": "Safety Parameter Update: Max Temp set to 120C"},
    {"timestamp": "2025-10-25 10:30:05", "user": "System", "action": "Auto-dispatch: AGV-4 to Loading Bay"},
]

WORK_ORDER_ID = 1000
WORK_ORDERS = []

# Advanced Machine Data
MACHINE_DATA = {
    "Hydraulic Pump XL-100": {
        "status": "WARNING",
        "pms_score": 65,
        "temp": 110.00, "vibration": 2.50, "forecast_days": 7,
        "root_cause_prob": "90% probability of Bearing Seizure.",
        "location": {"lat": 40.7128, "lon": -74.0060, "name": "Pump Bay A"},
        "critical_parts": {"Seals": 50, "Bearings": 8, "Motor": 2},
        "critical_threshold": {"temp": 100, "vib": 2.0},
        "qa_defect_rate": 30, "qa_latest_result": "DEFECT (LOW)", "qa_risk": "High Risk",
        "primary_critical_part": "Bearings",
        "supplier": {"name": "GlobalHydraulics Inc.", "risk_score": 88, "reliability": "High", "delivery_delay": "2 days"},
        "cost_impact": {"downtime_cost": 4500, "energy_cost": 120, "production_loss": 15000},
        "passport": [
            {"date": "2024-01-15", "event": "Installation", "technician": "Dave M."},
            {"date": "2024-06-20", "event": "Seal Replacement", "technician": "Sarah L."},
            {"date": "2025-09-10", "event": "Vibration Calibration", "technician": "Auto-System"}
        ]
    },
    "Welding Robot R-9K": {
        "status": "WARNING",
        "pms_score": 42,
        "temp": 85.50, "vibration": 1.90, "forecast_days": 30,
        "root_cause_prob": "Elevated temp suggests cooling system inefficiency.",
        "location": {"lat": 51.5074, "lon": 0.1278, "name": "Welding Station 4"},
        "critical_parts": {"Torch": 5, "Power Supply": 3, "Joints": 12},
        "critical_threshold": {"temp": 90, "vib": 2.0},
        "qa_defect_rate": 65, "qa_latest_result": "DEFECT (HIGH)", "qa_risk": "Immediate Threat",
        "primary_critical_part": "Torch",
        "supplier": {"name": "RoboTech Solutions", "risk_score": 45, "reliability": "Low", "delivery_delay": "14 days"},
        "cost_impact": {"downtime_cost": 12000, "energy_cost": 350, "production_loss": 50000},
        "passport": [
            {"date": "2023-11-01", "event": "Commissioning", "technician": "Vendor"},
            {"date": "2025-02-14", "event": "Arm Motor Swap", "technician": "Internal Team"}
        ]
    },
     "Conveyor Belt M-50": {
        "status": "HEALTHY",
        "pms_score": 92,
        "temp": 45.20, "vibration": 0.85, "forecast_days": 180,
        "root_cause_prob": "No immediate threats detected.",
        "location": {"lat": 34.0522, "lon": -118.2437, "name": "Assembly Line 2"},
        "critical_parts": {"Belt": 10, "Rollers": 25, "Tensioner": 15},
        "critical_threshold": {"temp": 60, "vib": 1.5},
        "qa_defect_rate": 5, "qa_latest_result": "PASS", "qa_risk": "Low Risk",
        "primary_critical_part": "Belt",
        "supplier": {"name": "BeltMasters Ltd", "risk_score": 95, "reliability": "High", "delivery_delay": "On Time"},
        "cost_impact": {"downtime_cost": 2000, "energy_cost": 80, "production_loss": 8000},
         "passport": [{"date": "2024-01-01", "event": "Installed", "technician": "Team A"}]
    }
}

DEFAULT_MACHINE_KEY = "Hydraulic Pump XL-100"

# --- FORMS ---
class WorkOrderForm(FlaskForm):
    machine_name = StringField('Machine Name', validators=[DataRequired()])
    priority = SelectField('Priority', choices=[('High', 'High'), ('Medium', 'Medium'), ('Low', 'Low')], validators=[DataRequired()])
    assigned_to = SelectField('Assign To', choices=[('Tech A', 'Tech A'), ('Tech B', 'Tech B'), ('Unassigned', 'Unassigned')], validators=[DataRequired()])
    description = TextAreaField('Description', validators=[DataRequired()])
    submit = SubmitField('Create Work Order')

# --- HELPER FUNCTIONS ---
def log_audit(user, action):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    AUDIT_TRAIL.insert(0, {"timestamp": timestamp, "user": user, "action": action})
    if len(AUDIT_TRAIL) > 50: AUDIT_TRAIL.pop()

def generate_historical_data(machine_name, days=7):
    # LAG FIX: Smoother data generation with fewer points
    np.random.seed(hash(machine_name) % 2**32)
    
    base_temp = MACHINE_DATA.get(machine_name, MACHINE_DATA[DEFAULT_MACHINE_KEY])['temp']
    base_vib = MACHINE_DATA.get(machine_name, MACHINE_DATA[DEFAULT_MACHINE_KEY])['vibration']
    
    timestamps = []
    temps = []
    vibs = []
    
    # Use hourly points instead of minute-by-minute to reduce rendering load
    hours_total = days * 24
    end_time = datetime.now()
    start_time = end_time - timedelta(hours=hours_total)
    
    current_temp_val = base_temp
    current_vib_val = base_vib
    
    for i in range(hours_total):
        ts = start_time + timedelta(hours=i)
        timestamps.append(ts.isoformat())
        
        # Random Walk (Smooth Drift)
        temp_drift = np.random.normal(0, 1.0)
        current_temp_val += temp_drift
        # Mean reversion to keep it realistic
        if current_temp_val > base_temp + 15: current_temp_val -= 1
        if current_temp_val < base_temp - 15: current_temp_val += 1
        
        vib_drift = np.random.normal(0, 0.05)
        current_vib_val += vib_drift
        if current_vib_val < 0: current_vib_val = 0.1
        
        temps.append(round(current_temp_val, 2))
        vibs.append(round(current_vib_val, 2))
        
    return {"timestamps": timestamps, "temperature": temps, "vibration": vibs}

# --- ROUTES ---

@app.route('/', methods=['GET'])
def index():
    if 'username' in session: return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    # Simplified login for demo (accepts any password for defined users)
    if username in USERS: 
        session['username'] = username
        log_audit(username, "User Login Successful")
        return redirect(url_for('dashboard'))
    return render_template('login.html', error='Invalid Operator ID')

@app.route('/logout')
def logout():
    if 'username' in session: log_audit(session['username'], "User Logout")
    session.pop('username', None)
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session: return redirect(url_for('index'))
    machine_names = list(MACHINE_DATA.keys())
    default_data = MACHINE_DATA.get(DEFAULT_MACHINE_KEY)
    return render_template('index.html', 
                           machine_names=machine_names, 
                           default_machine=default_data,
                           username=session['username'],
                           work_orders=WORK_ORDERS,
                           audit_trail=AUDIT_TRAIL[:10])

@app.route('/create-work-order', methods=['GET', 'POST'])
def create_work_order():
    if 'username' not in session: return jsonify({"error": "Unauthorized"}), 401
    global WORK_ORDER_ID
    form = WorkOrderForm()
    if form.validate_on_submit():
        new_order = {
            "id": WORK_ORDER_ID,
            "machine": form.machine_name.data,
            "priority": form.priority.data,
            "assigned_to": form.assigned_to.data,
            "description": form.description.data,
            "status": "New",
            "created_by": session['username'],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        WORK_ORDERS.append(new_order)
        WORK_ORDER_ID += 1
        log_audit(session['username'], f"Created Work Order #{new_order['id']} for {new_order['machine']}")
        return jsonify({"success": True, "message": "Order Created"})
    return render_template('work_order_form.html', form=form)

# API ENDPOINTS
@app.route('/api/machine-details/<machine_name>')
def machine_details_api(machine_name):
    data = MACHINE_DATA.get(machine_name)
    if not data: return jsonify({"error": "Not found"}), 404
    data['primary_part_name'] = data['primary_critical_part']
    data['primary_part_stock'] = data['critical_parts'].get(data['primary_part_name'], 0)
    return jsonify(data)

@app.route('/api/historical-data/<machine_name>')
def historical_data_api(machine_name):
    return jsonify(generate_historical_data(machine_name))

@app.route('/api/chat-query', methods=['POST'])
def chat_query():
    data = request.json
    query = data.get('query', '').lower()
    machine = data.get('machine', 'Unknown')
    
    response = "I'm analyzing the machine data..."
    
    if "red" in query or "glowing" in query:
        response = f"Based on thermal sensors, Part A (Bearings) in {machine} is exceeding 110°C. This correlates with vibration spikes. Likely root cause: Lubrication failure."
    elif "cost" in query or "money" in query:
        details = MACHINE_DATA.get(machine, {})
        cost = details.get('cost_impact', {}).get('downtime_cost', 0)
        response = f"Current projected downtime cost for {machine} is ${cost}/hour based on production schedules."
    elif "supplier" in query:
        response = f"The supplier for {machine} critical parts has a reliability score of 88/100."
    else:
        response = f"Tracking {machine}. Status: {MACHINE_DATA.get(machine, {}).get('status', 'Unknown')}. Ask about defects, costs, or specific parts."
        
    return jsonify({"response": response})

@app.route('/api/ota-update', methods=['POST'])
def ota_update():
    if 'username' not in session: return jsonify({"error": "Unauthorized"}), 401
    log_audit(session['username'], "OTA Policy Update Sent: 'Aggressive Cooling Mode' Activated.")
    return jsonify({"success": True, "message": "Parameters updated successfully via OTA."})

if __name__ == '__main__':
    app.run(debug=True)