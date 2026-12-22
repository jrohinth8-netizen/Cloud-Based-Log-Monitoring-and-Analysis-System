
from flask import Flask, request, send_file
import logging
import random
import os
import html

app = Flask(__name__)

os.makedirs("logs", exist_ok=True)

if not os.path.exists("logs/application.log"):
    open("logs/application.log", "a").close()

logging.basicConfig(
    filename="logs/application.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    force=True
)

logger = logging.getLogger("demo")


@app.route("/")
def home():
    return """
    <h1>Cloud-Based Log Monitoring and Analysis System</h1>
    <p>Our system is running successfully.</p>
    <a href="/logs">View Logs</a><br>
    <a href="/dashboard">View Dashboard</a><br>
    <a href="/generate-log">Generate Demo Log</a><br>
    <a href="/download-logs">Download Logs</a>
    """


@app.route("/logs")
def show_logs():
    with open("logs/application.log", "r") as file:
        all_logs = file.readlines()

    selected_level = request.args.get("level", "ALL").upper()
    search_query = request.args.get("search", "").strip()

    allowed_levels = ["ALL", "INFO", "WARNING", "ERROR", "CRITICAL"]

    if selected_level not in allowed_levels:
        selected_level = "ALL"

    if selected_level == "ALL":
        filtered_logs = all_logs
    else:
        filtered_logs = [
            log for log in all_logs
            if f" {selected_level} " in log
        ]

    if search_query:
        filtered_logs = [
            log for log in filtered_logs
            if search_query.lower() in log.lower()
        ]

    safe_search = html.escape(search_query)

    output = f"""
    <html>
    <head>
        <title>Application Log Monitoring</title>
        <style>
            body {{
                background: #0f172a;
                color: white;
                font-family: Arial;
                padding: 30px;
            }}
            input, select, button {{
                padding: 10px;
                margin: 5px;
                border-radius: 5px;
            }}
            .log {{
                background: #1e293b;
                padding: 12px;
                margin: 8px 0;
                border-radius: 6px;
                overflow-wrap: anywhere;
            }}
            a {{ color: #38bdf8; }}
        </style>
    </head>
    <body>
    <h1>Application Log Monitoring</h1>

    <form action="/logs" method="get">
        <label>Select Log Level:</label>
        <select name="level">
            <option value="ALL" {"selected" if selected_level == "ALL" else ""}>All Logs</option>
            <option value="INFO" {"selected" if selected_level == "INFO" else ""}>INFO</option>
            <option value="WARNING" {"selected" if selected_level == "WARNING" else ""}>WARNING</option>
            <option value="ERROR" {"selected" if selected_level == "ERROR" else ""}>ERROR</option>
            <option value="CRITICAL" {"selected" if selected_level == "CRITICAL" else ""}>CRITICAL</option>
        </select>
        <br>
        <label>Search Keyword:</label>
        <input type="text" name="search"
               placeholder="Enter keyword..."
               value="{safe_search}">
        <button type="submit">Search Logs</button>
        <a href="/logs">Clear Filters</a>
    </form>

    <hr>
    <h2>Showing {selected_level} Logs</h2>
    <p>Search keyword: {safe_search if safe_search else "None"}</p>
    <p>Total matching logs: {len(filtered_logs)}</p>

    <form action="/clear-logs" method="post"
          onsubmit="return confirm('Are you sure you want to clear all logs?');">
        <button type="submit">Clear All Logs</button>
    </form>

    <br>
    <a href="/download-logs">Download All Logs</a>
    """

    for log in filtered_logs:
        output += f'<div class="log">{html.escape(log)}</div>'

    output += """
    <hr>
    <a href="/">Home</a> |
    <a href="/dashboard">Dashboard</a> |
    <a href="/generate-log">Generate Demo Log</a>
    </body>
    </html>
    """

    return output


@app.route("/clear-logs", methods=["POST"])
def clear_logs():
    with open("logs/application.log", "w") as file:
        file.write("")

    logger.info("Log file cleared successfully")

    return """
    <h2>Logs Cleared Successfully!</h2>
    <p>Old log entries have been cleared.</p>
    <a href="/logs">View Logs</a><br>
    <a href="/dashboard">View Dashboard</a><br>
    <a href="/">Home</a>
    """


@app.route("/download-logs")
def download_logs():
    return send_file(
        "logs/application.log",
        as_attachment=True,
        download_name="application.log"
    )


@app.route("/generate-log")
def generate_log():
    level = random.choice(["INFO", "WARNING", "ERROR"])

    if level == "INFO":
        logger.info("Demo application event generated")
    elif level == "WARNING":
        logger.warning("Demo warning event generated")
    else:
        logger.error("Demo error event generated")

    return """
    <h2>Demo Log Generated Successfully!</h2>
    <a href="/dashboard">View Dashboard</a><br>
    <a href="/logs">View Logs</a><br>
    <a href="/generate-log">Generate Another Demo Log</a>
    """


@app.route("/dashboard")
def dashboard():
    with open("logs/application.log", "r") as file:
        logs = file.readlines()

    total = len(logs)
    info = sum(" INFO " in log for log in logs)
    warning = sum(" WARNING " in log for log in logs)
    error = sum(" ERROR " in log for log in logs)
    critical = sum(" CRITICAL " in log for log in logs)

    if total > 0:
        info_percentage = info / total * 100
        warning_percentage = warning / total * 100
        error_percentage = error / total * 100
        critical_percentage = critical / total * 100
    else:
        info_percentage = warning_percentage = 0
        error_percentage = critical_percentage = 0

    log_levels = {
        "INFO": info,
        "WARNING": warning,
        "ERROR": error,
        "CRITICAL": critical
    }

    most_frequent = (
        max(log_levels, key=log_levels.get)
        if total > 0 else "No Logs"
    )

    return f"""
    <html>
    <head>
    <title>Log Monitoring Dashboard</title>
    <meta http-equiv="refresh" content="5">
    <style>
    body {{
        background: #0f172a;
        color: white;
        font-family: Arial;
        text-align: center;
        padding: 30px;
    }}
    .container {{
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 20px;
    }}
    .card {{
        background: #1e293b;
        padding: 25px;
        width: 160px;
        border-radius: 12px;
        margin-bottom: 10px;
    }}
    .info {{ color: #22c55e; }}
    .warning {{ color: #facc15; }}
    .error {{ color: #f87171; }}
    .critical {{ color: #ef4444; }}
    .analysis {{ color: #38bdf8; }}
    .severity {{
        width: 80%;
        max-width: 700px;
        margin: 20px auto;
        text-align: left;
    }}
    .bar-background {{
        background: #334155;
        height: 22px;
        border-radius: 12px;
        overflow: hidden;
        margin: 8px 0 20px;
    }}
    .bar {{
        height: 22px;
        border-radius: 12px;
    }}
    .info-bar {{ background: #22c55e; }}
    .warning-bar {{ background: #facc15; }}
    .error-bar {{ background: #f87171; }}
    .critical-bar {{ background: #ef4444; }}
    a {{ color: #38bdf8; }}
    </style>
    </head>
    <body>
    <h1>Cloud-Based Log Monitoring and Analysis Dashboard</h1>
    <h2>Log Summary</h2>

    <div class="container">
    <div class="card"><h2>Total Logs</h2><h1>{total}</h1></div>
    <div class="card"><h2 class="info">INFO</h2><h1>{info}</h1></div>
    <div class="card"><h2 class="warning">WARNING</h2><h1>{warning}</h1></div>
    <div class="card"><h2 class="error">ERROR</h2><h1>{error}</h1></div>
    <div class="card"><h2 class="critical">CRITICAL</h2><h1>{critical}</h1></div>
    </div>

    <h2>Log Analysis</h2>
    <div class="container">
    <div class="card">
    <h2 class="analysis">Most Frequent Level</h2>
    <h1>{most_frequent}</h1>
    </div>
    <div class="card">
    <h2 class="error">Error Percentage</h2>
    <h1>{error_percentage:.2f}%</h1>
    </div>
    <div class="card">
    <h2 class="warning">Warning Percentage</h2>
    <h1>{warning_percentage:.2f}%</h1>
    </div>
    </div>

    <h2>Severity Analysis</h2>
    <div class="severity">
    <h3 class="info">INFO - {info_percentage:.2f}% ({info} logs)</h3>
    <div class="bar-background">
    <div class="bar info-bar" style="width:{info_percentage}%;"></div>
    </div>
    <h3 class="warning">WARNING - {warning_percentage:.2f}% ({warning} logs)</h3>
    <div class="bar-background">
    <div class="bar warning-bar" style="width:{warning_percentage}%;"></div>
    </div>
    <h3 class="error">ERROR - {error_percentage:.2f}% ({error} logs)</h3>
    <div class="bar-background">
    <div class="bar error-bar" style="width:{error_percentage}%;"></div>
    </div>
    <h3 class="critical">CRITICAL - {critical_percentage:.2f}% ({critical} logs)</h3>
    <div class="bar-background">
    <div class="bar critical-bar" style="width:{critical_percentage}%;"></div>
    </div>
    </div>

    <br>
    <a href="/">Home</a> |
    <a href="/logs">View Logs</a> |
    <a href="/generate-log">Generate Demo Log</a> |
    <a href="/download-logs">Download Logs</a>
    </body>
    </html>
    """


@app.errorhandler(404)
def page_not_found(error):
    logger.warning("404 Page Not Found Error")

    return """
    <html>
    <head>
        <title>Page Not Found</title>
        <style>
            body {
                background: #0f172a;
                color: white;
                font-family: Arial;
                text-align: center;
                padding: 80px;
            }
            h1 { color: #f87171; font-size: 60px; }
            a { color: #38bdf8; }
        </style>
    </head>
    <body>
        <h1>404</h1>
        <h2>Page Not Found!</h2>
        <p>The page you are looking for does not exist.</p>
        <a href="/">Return to Home</a>
    </body>
    </html>
    """, 404


if __name__ == "__main__":
    app.run(debug=True)
