import html


def _esc(value):
    """Safely escape text before inserting into HTML."""
    if value is None:
        return ""
    return html.escape(str(value))


def _render_options(items, selected_value="", placeholder="-- Select --"):
    """Build <option> tags from a list/tuple of values or (code, label) pairs."""
    options_html = [f'<option value="">{_esc(placeholder)}</option>']
    if not items:
        return "\n".join(options_html)

    for item in items:
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            val, label = str(item[0]), str(item[1])
        else:
            val, label = str(item), str(item)

        selected_attr = " selected" if val == str(selected_value) else ""
        options_html.append(
            f'<option value="{_esc(val)}"{selected_attr}>{_esc(label)}</option>'
        )
    return "\n".join(options_html)


def _render_error_banner(error):
    if not error:
        return ""
    return f"""
    <section class="error-banner" role="alert">
      <strong>Please check your input:</strong> {_esc(error)}
    </section>
    """


def _render_result_card(result):
    if not result:
        return ""

    status = _esc(result.get("status", "Result"))
    instruction = _esc(result.get("instruction", ""))
    name = _esc(result.get("name", "Unknown"))
    dept = _esc(result.get("dept", ""))
    logged_by = f"{name} ({dept})" if dept else name
    weight = _esc(result.get("weight", "0"))
    co2_saved = _esc(result.get("co2_saved", "0"))
    timestamp = _esc(result.get("timestamp", ""))

    # Pick accent styling based on status/color from classifier
    raw_status = str(result.get("status", "")).lower()
    raw_color = str(result.get("color", "")).lower()

    if "non" in raw_status or "general" in raw_status or "red" in raw_color:
        card_class = "result-card result-danger"
    elif "rinse" in raw_status or "clean" in raw_status or "amber" in raw_color or "yellow" in raw_color:
        card_class = "result-card result-warning"
    else:
        card_class = "result-card result-success"

    return f"""
    <section class="{card_class}">
      <div class="result-header">
        <div class="result-status">Result: {status}</div>
        <span class="timestamp">Timestamp: {timestamp}</span>
      </div>

      <p class="disposal-text">
        <strong>Disposal Instruction:</strong> {instruction}
      </p>

      <div class="stats-row">
        <div class="stat-pill">
          Logged by
          <strong>{logged_by}</strong>
        </div>
        <div class="stat-pill">
          Weight
          <strong>{weight} kg</strong>
        </div>
        <div class="stat-pill">
          CO₂ Saved
          <strong class="co2-value">{co2_saved} kg</strong>
        </div>
      </div>
    </section>
    """


def _render_company_stats(stats):
    if not stats or not isinstance(stats, dict):
        return ""

    # Flexible key lookup in case stats uses slightly different dictionary keys
    total_logs = stats.get("total_logs", stats.get("count", stats.get("logs", 0)))
    total_weight = stats.get("total_weight", stats.get("weight", 0))
    total_co2 = stats.get("total_co2", stats.get("total_co2_saved", stats.get("co2_saved", 0)))

    return f"""
    <section class="summary-strip">
      <div class="summary-item">
        <span>Total Items Logged</span>
        <strong>{_esc(total_logs)}</strong>
      </div>
      <div class="summary-item">
        <span>Total Waste Weight</span>
        <strong>{_esc(total_weight)} kg</strong>
      </div>
      <div class="summary-item">
        <span>Total CO₂ Saved</span>
        <strong class="co2-value">{_esc(total_co2)} kg</strong>
      </div>
    </section>
    """


def render_ecograb_page(
    departments=None,
    categories=None,
    conditions=None,
    stats=None,
    error=None,
    result=None,
    form_data=None,
):
    form_data = form_data or {}

    emp_val = _esc(form_data.get("employee_name", ""))
    dept_val = form_data.get("department_code", "")
    cat_val = form_data.get("category_code", "")
    weight_val = _esc(form_data.get("weight_kg", ""))
    cond_val = form_data.get("waste_condition", "")

    dept_options = _render_options(departments, dept_val, "-- Select Department --")
    cat_options = _render_options(categories, cat_val, "-- Select Category --")
    cond_options = _render_options(conditions, cond_val, "-- Select Current Condition --")

    error_html = _render_error_banner(error)
    result_html = _render_result_card(result)
    stats_html = _render_company_stats(stats)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>EcoGrab V2 — Smart Office Waste Classifier</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg-canvas: #F5F8F6;
      --bg-surface: #FFFFFF;
      --border-subtle: #E2E8F0;
      --brand-primary: #15803D;
      --brand-hover: #166534;
      --brand-tint: #DCFCE7;
      --accent-teal: #0D9488;
      --bin-orange: #EA580C;
      --text-main: #0F172A;
      --text-muted: #475569;
      --text-subtle: #94A3B8;
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    body {{
      background-color: var(--bg-canvas);
      color: var(--text-main);
      min-height: 100vh;
      line-height: 1.5;
    }}

    .navbar {{
      background-color: var(--bg-surface);
      border-bottom: 1px solid var(--border-subtle);
      padding: 16px 32px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }}

    .brand-group {{
      display: flex;
      align-items: center;
      gap: 14px;
    }}

    .brand-icon {{
      width: 42px;
      height: 42px;
      background-color: var(--brand-tint);
      color: var(--brand-primary);
      border-radius: 10px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 20px;
      font-weight: 700;
    }}

    .brand-title-row {{
      display: flex;
      align-items: center;
      gap: 8px;
    }}

    .brand-title {{
      font-size: 20px;
      font-weight: 700;
      color: var(--text-main);
      letter-spacing: -0.02em;
    }}

    .version-badge {{
      background-color: var(--brand-tint);
      color: var(--brand-primary);
      font-size: 11px;
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 999px;
    }}

    .brand-subtitle {{
      font-size: 13px;
      color: var(--text-muted);
    }}

    .initiative-tag {{
      font-size: 12px;
      font-weight: 600;
      color: var(--accent-teal);
      background: #F0FDFA;
      border: 1px solid #CCFBF1;
      padding: 6px 12px;
      border-radius: 999px;
      white-space: nowrap;
    }}

    .container {{
      max-width: 880px;
      margin: 28px auto 48px;
      padding: 0 20px;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }}

    .summary-strip {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
    }}

    .summary-item {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 14px 16px;
      font-size: 12.5px;
      color: var(--text-muted);
    }}

    .summary-item strong {{
      display: block;
      font-size: 17px;
      color: var(--text-main);
      margin-top: 2px;
    }}

    .error-banner {{
      background-color: #FEF2F2;
      border: 1px solid #FECACA;
      border-left: 5px solid #DC2626;
      color: #991B1B;
      border-radius: 12px;
      padding: 14px 18px;
      font-size: 14px;
    }}

    .result-card {{
      border-radius: 16px;
      padding: 22px 24px;
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.03);
    }}

    .result-success {{
      background-color: #F0FDF4;
      border: 1px solid #86EFAC;
      border-left: 5px solid var(--brand-primary);
    }}

    .result-success .result-status {{
      color: var(--brand-primary);
    }}

    .result-warning {{
      background-color: #FFFBEB;
      border: 1px solid #FDE68A;
      border-left: 5px solid #D97706;
    }}

    .result-warning .result-status {{
      color: #B45309;
    }}

    .result-danger {{
      background-color: #FEF2F2;
      border: 1px solid #FECACA;
      border-left: 5px solid #DC2626;
    }}

    .result-danger .result-status {{
      color: #B91C1C;
    }}

    .result-header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 8px;
      flex-wrap: wrap;
      gap: 8px;
    }}

    .result-status {{
      font-size: 18px;
      font-weight: 700;
    }}

    .timestamp {{
      font-size: 12px;
      color: var(--text-muted);
    }}

    .disposal-text {{
      font-size: 14.5px;
      color: var(--text-main);
      margin-bottom: 16px;
    }}

    .stats-row {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
    }}

    .stat-pill {{
      background-color: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      padding: 10px 14px;
      font-size: 13px;
      color: var(--text-muted);
    }}

    .stat-pill strong {{
      display: block;
      font-size: 15px;
      color: var(--text-main);
      margin-top: 2px;
    }}

    .co2-value {{
      color: var(--accent-teal) !important;
    }}

    .form-card {{
      background-color: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 16px;
      padding: 28px;
      box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
    }}

    .form-title {{
      font-size: 18px;
      font-weight: 700;
      color: var(--text-main);
      padding-bottom: 16px;
      margin-bottom: 22px;
      border-bottom: 1px solid var(--border-subtle);
    }}

    .form-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
    }}

    .form-group {{
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}

    .form-group.full-width {{
      grid-column: 1 / -1;
    }}

    label {{
      font-size: 13.5px;
      font-weight: 600;
      color: var(--text-muted);
    }}

    label span.req {{
      color: #DC2626;
    }}

    input, select {{
      height: 44px;
      padding: 0 14px;
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      font-size: 14px;
      color: var(--text-main);
      background-color: var(--bg-surface);
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }}

    input::placeholder {{
      color: var(--text-subtle);
    }}

    input:focus, select:focus {{
      outline: none;
      border-color: var(--brand-primary);
      box-shadow: 0 0 0 3px rgba(21, 128, 61, 0.12);
    }}

    .submit-btn {{
      margin-top: 24px;
      width: 100%;
      height: 48px;
      background-color: var(--brand-primary);
      color: #FFFFFF;
      border: none;
      border-radius: 10px;
      font-size: 15px;
      font-weight: 600;
      cursor: pointer;
      transition: background-color 0.15s ease, transform 0.1s ease;
    }}

    .submit-btn:hover {{
      background-color: var(--brand-hover);
    }}

    .submit-btn:active {{
      transform: scale(0.995);
    }}

    @media (max-width: 640px) {{
      .form-grid, .stats-row, .summary-strip {{
        grid-template-columns: 1fr;
      }}
      .navbar {{
        flex-direction: column;
        align-items: flex-start;
      }}
    }}
  </style>
</head>
<body>
  <header class="navbar">
    <div class="brand-group">
      <div class="brand-icon">♻</div>
      <div>
        <div class="brand-title-row">
          <h1 class="brand-title">EcoGrab</h1>
          <span class="version-badge">V2</span>
        </div>
        <p class="brand-subtitle">Smart Office Waste Classifier &amp; Recycling Logger</p>
      </div>
    </div>
    <span class="initiative-tag">Sustainable Society Initiative</span>
  </header>

  <main class="container">
    {stats_html}
    {error_html}
    {result_html}

    <section class="form-card">
      <h2 class="form-title">Log Office Waste Item</h2>

      <form method="POST" action="/">
        <div class="form-grid">
          <div class="form-group">
            <label for="employee_name">Employee Name <span class="req">*</span></label>
            <input
              type="text"
              id="employee_name"
              name="employee_name"
              value="{emp_val}"
              placeholder="e.g. Azfar"
              required
            />
          </div>

          <div class="form-group">
            <label for="department_code">Department / Team Code</label>
            <select id="department_code" name="department_code">
              {dept_options}
            </select>
          </div>

          <div class="form-group">
            <label for="category_code">Category Code <span class="req">*</span></label>
            <select id="category_code" name="category_code" required>
              {cat_options}
            </select>
          </div>

          <div class="form-group">
            <label for="weight_kg">Weight (in kg) <span class="req">*</span></label>
            <input
              type="number"
              step="any"
              id="weight_kg"
              name="weight_kg"
              value="{weight_val}"
              placeholder="e.g. 0.25"
              required
            />
          </div>

          <div class="form-group full-width">
            <label for="waste_condition">Waste Condition <span class="req">*</span></label>
            <select id="waste_condition" name="waste_condition" required>
              {cond_options}
            </select>
          </div>
        </div>

        <button type="submit" class="submit-btn">Classify &amp; Save Waste Log</button>
      </form>
    </section>
  </main>
</body>
</html>
"""