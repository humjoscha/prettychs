import requests
from datetime import datetime

# Define the endpoint and payload
url = "http://127.0.0.1:5000/send_coi_reminder"
payload = {"vendor_id": 7}  # Replace with actual vendor ID if needed

try:
    # Send the POST request
    response = requests.post(url, json=payload)
    status = response.status_code
    result = response.json()
except Exception as e:
    status = "ERROR"
    result = {"message": str(e)}

# Print to console
print("Status:", status)
print("Response:", result)

# Log to file with timestamp
timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
log_entry = f"[{timestamp}] Vendor ID: {payload['vendor_id']} | Status: {status} | Response: {result}\n"

with open("manual_reminder_log.txt", "a") as log_file:
    log_file.write(log_entry)