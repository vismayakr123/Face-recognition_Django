import os
import cv2
import numpy as np
from datetime import datetime
import psycopg2
from sklearn.metrics import pairwise
import sys
print("✅ sys.path in process_attendance.py:", sys.path)

import pandas as pd

import sys
print("✅ process_attendance.py is using Python:", sys.executable)

import redis  # this will fail if the wrong interpreter is used
import sys
print("✅ process_attendance.py is using Python:", sys.executable)

from insightface.app import FaceAnalysis  # this should now import successfully




# DB and Redis config
DB_CONFIG = {
    'dbname': 'attendance_db',
    'user': 'postgres',
    'password': 'admin',
    'host': 'localhost',
    'port': '5432',
}
REDIS_HOST = 'localhost'
REDIS_PORT = 6379
REDIS_HASH_NAME = 'salman_home'
CAPTURE_DIR = "captured_images"

# Initialize face recognizer
class FaceRecognizer:
    def __init__(self):
        self.app = FaceAnalysis(name='buffalo_l', providers=['CUDAExecutionProvider'])
        self.app.prepare(ctx_id=0, det_size=(640, 640), det_thresh=0.5)
        self.redis_conn = redis.StrictRedis(host=REDIS_HOST, port=REDIS_PORT)
        self.combined_df = self._load_embeddings()

    def _load_embeddings(self):
        data = self.redis_conn.hgetall(REDIS_HASH_NAME)
        df = pd.DataFrame(data.items(), columns=['key', 'features'])
        df['features'] = df['features'].apply(lambda x: np.frombuffer(x, dtype=np.float32))
        df['key'] = df['key'].str.decode('utf-8')
        df[['name', 'student_id']] = df['key'].str.split('#', expand=True)
        return df[['name', 'student_id', 'features']]

    def recognize(self, image):
        results = self.app.get(image)
        recognized_ids = set()
        for res in results:
            vec = res['embedding']
            matches = pairwise.cosine_similarity(np.stack(self.combined_df['features'].values), vec.reshape(1, -1)).flatten()
            best_idx = np.argmax(matches)
            if matches[best_idx] >= 0.45:
                student_id = self.combined_df.iloc[best_idx]['student_id']
                recognized_ids.add(student_id)
        return recognized_ids

# Process images
def process_images():
    today_str = datetime.today().strftime("%y-%m-%d")
    base_dir = os.path.join(CAPTURE_DIR, today_str)

    if not os.path.exists(base_dir):
        print(f"❌ No captured images found for today: {base_dir}")
        return

    recognizer = FaceRecognizer()

    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    for hour_folder in sorted(os.listdir(base_dir)):
        if not hour_folder.startswith("hour_"):
            continue
        hour = int(hour_folder.split('_')[1])
        path = os.path.join(base_dir, hour_folder)

        print(f"🔍 Processing Hour {hour}...")

        recognized_students = set()
        for img_file in sorted(os.listdir(path)):
            if img_file.endswith((".png", ".jpg")):
                img_path = os.path.join(path, img_file)
                img = cv2.imread(img_path)
                ids = recognizer.recognize(img)
                recognized_students.update(ids)

        # Update DB
        today_full = datetime.today().strftime("%Y-%m-%d")
        cur.execute("""
            SELECT student_id FROM recognition_attendance 
            WHERE date = %s AND hour = %s
        """, (today_full, hour))
        all_students = [r[0] for r in cur.fetchall()]

        for student_id in all_students:
            status = 'Present' if student_id in recognized_students else 'Absent'
            cur.execute("""
                UPDATE recognition_attendance
                SET status = %s
                WHERE student_id = %s AND hour = %s AND date = %s
            """, (status, student_id, hour, today_full))

        conn.commit()
        print(f"✅ Attendance updated for Hour {hour}.")

    cur.close()
    conn.close()

if __name__ == "__main__":
    process_images()
