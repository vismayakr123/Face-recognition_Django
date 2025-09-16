import cv2
import os
import numpy as np
from insightface.app import FaceAnalysis
from datetime import datetime
import redis

# Setup Redis to store the embeddings
REDIS_HOST = 'localhost'
REDIS_PORT = 6379
REDIS_CONN = redis.StrictRedis(host=REDIS_HOST, port=REDIS_PORT)

# Initialize the face recognition model
class FaceRecognizer:
    def __init__(self):
        # Initialize the face recognition model with GPU support
        self.app = FaceAnalysis(name='buffalo_l', providers=['CUDAExecutionProvider'])
        self.app.prepare(ctx_id=0, det_size=(640, 640), det_thresh=0.5)

    def extract_embedding(self, image):
        # Extract face embeddings from the image
        results = self.app.get(image)
        embeddings = []
        for res in results:
            embeddings.append(res['embedding'])
        return embeddings

# Capture images and store embeddings
def capture_and_store_embeddings(student_id, capture_dir, num_images=20):
    # Initialize video capture (use the first webcam device)
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("❌ Failed to open webcam.")
        return

    print(f"📷 Capturing training images for student {student_id}...")
    recognizer = FaceRecognizer()
    embeddings = []

    count = 0
    while count < num_images:  # Capture a fixed number of images (e.g., 20)
        ret, frame = cap.read()
        if ret:
            # Preprocess the image (resize, etc.) if needed
            timestamp = datetime.now().strftime("%H%M%S")
            filename = os.path.join(capture_dir, f"{student_id}_{timestamp}.png")
            cv2.imwrite(filename, frame)  # Save the image
            print(f"✅ Saved: {filename}")

            # Extract embeddings from the captured image
            student_embeddings = recognizer.extract_embedding(frame)
            embeddings.extend(student_embeddings)

            count += 1
        else:
            print("⚠️ Frame not captured.")
        cv2.waitKey(1)  # Wait briefly between captures

    cap.release()
    print(f"✅ Finished capturing {num_images} images for student {student_id}.\n")

    # Save the embeddings to Redis (or database)
    save_embeddings(student_id, embeddings)

def save_embeddings(student_id, embeddings):
    # Convert list of embeddings to a numpy array
    embeddings = np.array(embeddings)

    # Store the embeddings in Redis with the student_id as the key
    # Store as binary (tobytes)
    REDIS_CONN.set(student_id, embeddings.tobytes())  # Store as binary data
    print(f"✅ Embeddings for student {student_id} saved to Redis.")

# Main entry point to capture and store face embeddings
def main():
    # Ask for student ID and create directory for storing images
    student_id = input("Enter student ID: ")
    capture_dir = f"captured_faces/{student_id}"
    os.makedirs(capture_dir, exist_ok=True)

    # Capture images and extract embeddings
    capture_and_store_embeddings(student_id, capture_dir)

if __name__ == "__main__":
    main()
