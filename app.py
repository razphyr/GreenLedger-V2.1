from flask import Flask, request
import database
import classifier
import gui

app = Flask(__name__)

# Initialize SQLite database on startup
database.init_db()

@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    result = None
    form_data = {}

    if request.method == "POST":
        # 1. Read user inputs from the Waste Logging Form
        employee_name = request.form.get("employee_name", "").strip()
        department_code = request.form.get("department_code", "").strip()
        category_code = request.form.get("category_code", "").strip()
        weight_raw = request.form.get("weight_kg", "").strip()
        waste_condition = request.form.get("waste_condition", "").strip()

        form_data = {
            "employee_name": employee_name,
            "department_code": department_code,
            "category_code": category_code,
            "weight_kg": weight_raw,
            "waste_condition": waste_condition
        }

        # 2. Validate required fields & weight > 0 (loops back to form if invalid)
        is_valid, error_msg, weight_kg = classifier.validate_input(
            employee_name, department_code, category_code, weight_raw, waste_condition
        )

        if not is_valid:
            error = error_msg
        else:
            # 3. Run Classification Engine
            status, badge_color, instruction = classifier.classify_waste(
                category_code, waste_condition
            )

            # 4. Auto-capture timestamp & Save Waste Log to DB
            timestamp, co2_saved = database.save_waste_log(
                employee_name=employee_name,
                department_code=department_code,
                category_code=category_code,
                weight_kg=weight_kg,
                waste_condition=waste_condition,
                classification_status=status,
                disposal_instruction=instruction
            )

            # 5. Prepare confirmation & disposal instruction card
            result = {
                "name": employee_name,
                "dept": department_code,
                "weight": weight_kg,
                "status": status,
                "color": badge_color,
                "instruction": instruction,
                "co2_saved": co2_saved,
                "timestamp": timestamp
            }
            form_data = {}  # Clear form after successful submission

    # 6. Fetch updated Company Recycling Statistics
    stats = database.get_company_stats()

    # 7. Render GUI
    return gui.render_ecograb_page(
        departments=classifier.VALID_DEPARTMENTS,
        categories=classifier.VALID_CATEGORIES,
        conditions=classifier.VALID_CONDITIONS,
        stats=stats,
        error=error,
        result=result,
        form_data=form_data
    )

if __name__ == "__main__":
    app.run(debug=True, port=5000)