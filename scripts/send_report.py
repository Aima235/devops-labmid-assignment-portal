import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

REPORT_FILE = "report.json"
RECEIVER_URL = "http://host.docker.internal:5001/report"

try:
    with open(REPORT_FILE, "r", encoding="utf-8") as file:
        report = json.load(file)

    data = json.dumps(report).encode("utf-8")

    request = Request(
        RECEIVER_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urlopen(request, timeout=30) as response:
        print("Report sent successfully.")
        print("HTTP status:", response.status)
        print(response.read().decode("utf-8"))

except (URLError, HTTPError, OSError, ValueError) as error:
    print("Could not send report:", error)
    raise