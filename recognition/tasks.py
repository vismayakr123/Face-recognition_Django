from celery import shared_task
import time
import datetime
import pytz  # Import pytz for timezone handling
import cv2
import os

IST = pytz.timezone('Asia/Kolkata')  # Define IST timezone

@shared_task
def capture_photo_task(hour, start_time, end_time, folder_location):
    """
    Continuously captures photos every second from start_time to end_time (IST).
    Saves them to the specified folder location.
    """

    # Get current time in IST
    current_time = datetime.datetime.now(pytz.utc).astimezone(IST).time()

    # Convert start_time and end_time to IST time objects
    start_time = datetime.datetime.strptime(str(start_time), "%H:%M:%S").time()
    end_time = datetime.datetime.strptime(str(end_time), "%H:%M:%S").time()

    # Convert start_time and end_time to datetime with IST timezone
    start_time_ist = IST.localize(datetime.datetime.combine(datetime.date.today(), start_time))
    end_time_ist = IST.localize(datetime.datetime.combine(datetime.date.today(), end_time))

    # If current time is before start time, wait until start time
    if datetime.datetime.now(IST) < start_time_ist:
        wait_seconds = (start_time_ist - datetime.datetime.now(IST)).total_seconds()
        print(f"Waiting for {wait_seconds} seconds until start time in IST...")
        time.sleep(wait_seconds)

    print(f"📸 Starting photo capture for Hour {hour} from {start_time} to {end_time} (IST)...")

    # Ensure folder exists
    os.makedirs(folder_location, exist_ok=True)

    cap = cv2.VideoCapture(0)  # Open default camera

    while datetime.datetime.now(IST) <= end_time_ist:
        current_time = datetime.datetime.now(IST).strftime("%H:%M:%S")
        file_name = f"{folder_location}/photo_{datetime.datetime.now(IST).strftime('%Y%m%d_%H%M%S')}.jpg"

        ret, frame = cap.read()
        if ret:
            cv2.imwrite(file_name, frame)
            print(f"✅ Photo saved at {file_name} (Captured at {current_time} IST)")
        else:
            print("⚠️ Failed to capture photo.")

        time.sleep(1)  # Capture photo every second

    cap.release()
    cv2.destroyAllWindows()
    
    print(f"🛑 Stopped capturing photos for Hour {hour} at {datetime.datetime.now(IST).strftime('%H:%M:%S')} IST")
    return {"hour": hour, "photo_folder": folder_location}
