import os
import cv2
import time
import django
from datetime import datetime
from django.utils.timezone import make_aware

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'face_recognition.settings')  # Update to your settings module
django.setup()

from recognition.models import Attendance  # Import your Attendance model

def capture_image(save_path):
    cam = cv2.VideoCapture(0)
    ret, frame = cam.read()
    if ret:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        cv2.imwrite(save_path, frame)
        print(f"Image saved to {save_path}")
    else:
        print("Failed to capture image.")
    cam.release()
    cv2.destroyAllWindows()

def main():
    today = datetime.today().date()
    now = datetime.now()
    
    attendance_entries = Attendance.objects.filter(date=today).distinct('hour')
    
    for entry in attendance_entries:
        start_time = entry.start_time
        hour = entry.hour
        aware_start_time = make_aware(datetime.combine(today, start_time))
        seconds_until_start = (aware_start_time - now).total_seconds()

        if seconds_until_start > 0:
            print(f"Waiting until {start_time} to capture photo for hour {hour}...")
            time.sleep(seconds_until_start)

        # Capture and save the image
        folder = f"captured_images/{today}/{hour}"
        timestamp = datetime.now().strftime("%H%M%S")
        image_path = os.path.join(folder, f"{entry.student.register_number}_{timestamp}.jpg")
        capture_image(image_path)

if __name__ == "__main__":
    main()
