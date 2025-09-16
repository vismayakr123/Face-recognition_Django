import os
import django
import cv2
import face_recognition
from datetime import date
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'face_recognition.settings')
django.setup()

from recognition.models import Student, Attendance, TimeTable

def load_known_faces():
    known_encodings = []
    known_ids = []

    for student in Student.objects.all():
        if student.profile_picture:
            image_path = student.profile_picture.path
            image = face_recognition.load_image_file(image_path)
            encoding = face_recognition.face_encodings(image)
            if encoding:
                known_encodings.append(encoding[0])
                known_ids.append(student.id)
    
    return known_encodings, known_ids

def mark_attendance_from_images():
    today = date.today()
    image_dir = f"media/captured_images/{today.strftime('%Y-%m-%d')}"

    known_encodings, known_ids = load_known_faces()

    if not os.path.exists(image_dir):
        print("No images found for today.")
        return

    for hour_folder in os.listdir(image_dir):
        hour_path = os.path.join(image_dir, hour_folder)

        for image_file in os.listdir(hour_path):
            image_path = os.path.join(hour_path, image_file)
            image = face_recognition.load_image_file(image_path)
            face_locations = face_recognition.face_locations(image)
            face_encodings = face_recognition.face_encodings(image, face_locations)

            for encoding in face_encodings:
                matches = face_recognition.compare_faces(known_encodings, encoding)
                if True in matches:
                    matched_idx = matches.index(True)
                    student_id = known_ids[matched_idx]
                    # Avoid duplicates
                    Attendance.objects.update_or_create(
                        student_id=student_id,
                        date=today,
                        hour=int(hour_folder),
                        defaults={'status': 'Present'}
                    )

    print("✅ Attendance marked from captured images.")

if __name__ == "__main__":
    mark_attendance_from_images()
