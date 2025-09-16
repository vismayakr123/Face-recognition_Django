import schedule
import time
import requests

# Function to send a request to an endpoint
def send_request(endpoint):
    url = f"http://127.0.0.1:8000/recognition/{endpoint}/"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            print(f"✅ {endpoint} request successful at: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            print(f"❌ Failed to send {endpoint} request. Status code: {response.status_code}, Response: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"⚠️ An error occurred while sending {endpoint} request: {e}")

# Schedule tasks
schedule.every().day.at("20:59").do(send_request, "mark-attendance")  # Mark attendance at 7:00 AM
schedule.every().day.at("21:00").do(send_request, "schedule-attendance-task")  # Schedule attendance tasks at 7:05 AM

# Keep the script running
print("⏳ Scheduler started. Waiting for the scheduled times...")
while True:
    schedule.run_pending()
    time.sleep(10)  # Sleep to prevent high CPU usage
