import cv2
import os
import psycopg2
from datetime import datetime, timedelta
import time

# Database connection details
DB_CONFIG = {
    'dbname': 'attendance_db',
    'user': 'postgres',
    'password': 'admin',
    'host': 'localhost',
    'port': '5432',
}

CAPTURE_DIR = "captured_images"
CAPTURE_DURATION_MINUTES = 1  # Global variable for capture duration

def create_directory_structure(hour):
    today = datetime.today().strftime("%y-%m-%d")
    hour_folder = f"hour_{hour}"
    dir_path = os.path.join(CAPTURE_DIR, today, hour_folder)
    os.makedirs(dir_path, exist_ok=True)
    return dir_path

def capture_frames(duration_minutes, save_dir):
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Failed to open webcam.")
        return

    end_time = datetime.now() + timedelta(minutes=duration_minutes)
    print(f"📷 Capturing frames to '{save_dir}' for {duration_minutes} minutes...")

    while datetime.now() < end_time:
        ret, frame = cap.read()
        if ret:
            timestamp = datetime.now().strftime("%H%M%S")
            filename = os.path.join(save_dir, f"image_{timestamp}.png")
            cv2.imwrite(filename, frame)
            print(f"✅ Saved: {filename}")
        else:
            print("⚠️ Frame not captured.")
        time.sleep(2)

    cap.release()
    print("✅ Finished capturing.\n")

def wait_until(target_time, hour):
    print(f"⏳ Waiting until start time: {target_time.strftime('%H:%M:%S')} for Hour {hour} ...")
    while datetime.now().time() < target_time:
        time.sleep(10)
    print(f"⏰ Start time for Hour {hour} reached.")

def main():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        today_str = datetime.today().strftime("%Y-%m-%d")

        # Fetch today's distinct hours and their start times
        cursor.execute("""
            SELECT DISTINCT hour, start_time 
            FROM recognition_attendance 
            WHERE date = %s 
            ORDER BY hour;
        """, (today_str,))
        hour_entries = cursor.fetchall()

        if not hour_entries:
            print(f"❌ No attendance entries for today ({today_str}).")
            return

        print("📋 Today's Schedule:")
        for hour, start_time in hour_entries:
            print(f"Hour: {hour} | Start Time: {start_time}")

        for hour, start_time in hour_entries:
            now = datetime.now()
            target_start = datetime.combine(now.date(), start_time)
            target_end = target_start + timedelta(minutes=CAPTURE_DURATION_MINUTES)

            # If current time > start_time + 15 minutes, skip capturing this hour
            if now >= target_end:
                print(f"⏭️ Skipping Hour {hour} | Already ended (end time: {target_end.time()})")
                continue
            elif now < target_start:
                # Wait until the start time
                wait_until(target_start.time(), hour)
                duration = CAPTURE_DURATION_MINUTES
            else:
                # We're within the capture window, but late
                remaining_time = (target_end - now).seconds // 60
                print(f"⏳ Started late for Hour {hour}, capturing for remaining {remaining_time} minutes.")
                duration = remaining_time

            print(f"\n🕒 Capturing for Hour {hour} | Start Time: {start_time}")
            save_path = create_directory_structure(hour)
            capture_frames(duration_minutes=duration, save_dir=save_path)

    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if conn:
            cursor.close()
            conn.close()

if __name__ == "__main__":
    main()
