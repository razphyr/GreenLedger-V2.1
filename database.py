import sqlite3
from datetime import datetime

DB_NAME = "greenledger.db"

# CO2e saved (kg CO2 per kg recycled) for company impact stats
CO2_FACTORS = {
    "PC": 1.2,   # Paper & Cardboard
    "P": 1.5,    # Plastics
    "MG": 2.1,   # Metal & Glass
    "OEW": 3.0   # Office E-Waste
}

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Creates the waste_logs table if it does not exist yet."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS waste_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_name TEXT NOT NULL,
            department_code TEXT NOT NULL,
            category_code TEXT NOT NULL,
            weight_kg REAL NOT NULL,
            waste_condition TEXT NOT NULL,
            classification_status TEXT NOT NULL,
            disposal_instruction TEXT NOT NULL,
            co2_saved_kg REAL NOT NULL,
            logged_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def save_waste_log(employee_name, department_code, category_code, weight_kg,
                   waste_condition, classification_status, disposal_instruction):
    """Saves a validated waste log entry with an auto-captured timestamp."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Only count CO2 savings if the item is actually diverted from general waste
    if classification_status in ("Recyclable", "Prep Required - Rinse", "E-Waste Collection"):
        factor = CO2_FACTORS.get(category_code, 1.0)
        co2_saved = round(weight_kg * factor, 2)
    else:
        co2_saved = 0.0

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO waste_logs (
            employee_name, department_code, category_code, weight_kg,
            waste_condition, classification_status, disposal_instruction,
            co2_saved_kg, logged_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        employee_name,
        department_code,
        category_code,
        weight_kg,
        waste_condition,
        classification_status,
        disposal_instruction,
        co2_saved,
        timestamp
    ))
    conn.commit()
    conn.close()
    return timestamp, co2_saved

def get_company_stats():
    """Calculates collective company recycling statistics."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            COUNT(*) AS total_logs,
            COALESCE(SUM(CASE WHEN classification_status != 'Not Recyclable' THEN weight_kg ELSE 0 END), 0) AS recycled_kg,
            COALESCE(SUM(co2_saved_kg), 0) AS total_co2_saved
        FROM waste_logs
    """)
    summary = cursor.fetchone()

    cursor.execute("""
        SELECT employee_name, department_code, category_code, weight_kg,
               classification_status, logged_at
        FROM waste_logs
        ORDER BY id DESC
        LIMIT 8
    """)
    recent_logs = cursor.fetchall()
    conn.close()

    return {
        "total_logs": summary["total_logs"],
        "recycled_kg": round(summary["recycled_kg"], 2),
        "total_co2_saved": round(summary["total_co2_saved"], 2),
        "recent_logs": recent_logs
    }