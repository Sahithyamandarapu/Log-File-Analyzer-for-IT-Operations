import os
import re
import logging
import pandas as pd
import matplotlib.pyplot as plt
import webbrowser

# ======================================================
# 1. LOGGING SETUP
# ======================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
logging.basicConfig(
    filename=os.path.join(BASE_DIR, "log_analyzer_run.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ======================================================
# 2. INPUT LOG FILE
# ======================================================
log_file = os.path.join(BASE_DIR, "server_log_generated.txt")

lines = []
with open(log_file, "r", encoding="utf-8") as f:
    for line in f:
        lines.append(line.strip())

# ======================================================
# 3. PARSE LOG (ONLY 4xx / 5xx ERRORS)
# ======================================================
pattern = re.compile(
    r'(?P<Timestamp>[\d\-:\. ]+)\s'
    r'(?P<IP>\d+\.\d+\.\d+\.\d+)\s'
    r'(?P<Request>[A-Z]+)\s'
    r'(?P<Code>4\d{2}|5\d{2})'
)

parsed = []
for line in lines:
    m = pattern.match(line)
    if m:
        parsed.append(m.groupdict())

df = pd.DataFrame(parsed)
df["Code"] = df["Code"].astype(int)

# ======================================================
# 4. ANALYSIS
# ======================================================
error_counts = df["Code"].value_counts()
top_ips = df["IP"].value_counts().head(5)

total_requests = len(lines)
total_errors = len(df)

# ======================================================
# 5. GRAPH (SINGLE COLOR)
# ======================================================
chart_path = os.path.join(BASE_DIR, "error_distribution.png")

plt.figure(figsize=(7, 5))
error_counts.plot(kind="bar", color="#2563eb")
plt.title("HTTP Error Code Distribution")
plt.xlabel("HTTP Status Code")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig(chart_path)
plt.close()

# ======================================================
# 6. HTML REPORT (CENTERED + COLORFUL + DOWNLOAD)
# ======================================================
html_path = os.path.join(BASE_DIR, "report.html")

html_content = f"""
<!DOCTYPE html>
<html>
<head>
<title>Server Log Analysis Dashboard</title>

<style>
body {{
    margin: 0;
    font-family: Segoe UI, Arial;
    background: #f9fafb;
    color: #111827;
}}

header {{
    background: linear-gradient(90deg,#2563eb,#22c55e,#ec4899);
    color: white;
    padding: 22px;
    text-align: center;
    font-size: 26px;
}}

.container {{
    max-width: 1200px;
    margin: auto;
    padding: 40px;
}}

.cards {{
    display: flex;
    justify-content: center;
    gap: 40px;
    margin: 40px 0;
}}

.card {{
    width: 260px;
    background: white;
    border-radius: 16px;
    padding: 30px;
    text-align: center;
    box-shadow: 0 10px 25px rgba(0,0,0,0.08);
}}

.card h4 {{
    margin-bottom: 12px;
}}

.card h1 {{
    font-size: 42px;
}}

.blue {{ color: #2563eb; }}
.red {{ color: #dc2626; }}

.section {{
    margin-top: 50px;
    display: flex;
    flex-direction: column;
    align-items: center;
}}

table {{
    width: 80%;
    border-collapse: collapse;
    background: white;
    box-shadow: 0 10px 25px rgba(0,0,0,0.06);
}}

th {{
    background: #eff6ff;
    color: #2563eb;
    padding: 12px;
}}

td {{
    padding: 12px;
    border-bottom: 1px solid #e5e7eb;
    text-align: center;
}}

.chart {{
    margin-top: 30px;
    text-align: center;
}}

.chart img {{
    max-width: 100%;
    border-radius: 12px;
}}

button {{
    background: #22c55e;
    color: white;
    border: none;
    padding: 14px 30px;
    border-radius: 10px;
    font-size: 16px;
    cursor: pointer;
}}

button:hover {{
    background: #16a34a;
}}
</style>

<script>
function downloadReport() {{
    const content = document.documentElement.outerHTML;
    const blob = new Blob([content], {{ type: "text/html" }});
    const url = URL.createObjectURL(blob);

    const a = document.createElement("a");
    a.href = url;
    a.download = "Log_Analysis_Report.html";
    a.click();

    URL.revokeObjectURL(url);
}}
</script>
</head>

<body>

<header>
🚀 Log File Analyzer Dashboard
</header>

<div class="container">

<div class="cards">
    <div class="card">
        <h4>Total Requests</h4>
        <h1 class="blue">{total_requests}</h1>
    </div>
    <div class="card">
        <h4>Total Errors</h4>
        <h1 class="red">{total_errors}</h1>
    </div>
</div>

<div class="section">
<h3>Error-wise Frequency</h3>
<table>
<tr><th>Error Code</th><th>Count</th></tr>
{''.join(f"<tr><td>{c}</td><td>{v}</td></tr>" for c,v in error_counts.items())}
</table>
</div>

<div class="section">
<h3>Top 5 IPs Causing Errors</h3>
<table>
<tr><th>IP Address</th><th>Error Count</th></tr>
{''.join(f"<tr><td>{ip}</td><td>{cnt}</td></tr>" for ip,cnt in top_ips.items())}
</table>
</div>

<div class="chart">
<h3>HTTP Error Distribution</h3>
<img src="error_distribution.png">
</div>

<div class="section">
<button onclick="downloadReport()">⬇ Download Report</button>
</div>

</div>
</body>
</html>
"""

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)

# ======================================================
# 7. OPEN REPORT IN BROWSER
# ======================================================
webbrowser.open(f"file:///{html_path.replace(os.sep, '/')}")
