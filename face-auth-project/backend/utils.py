import numpy as np
import cv2
import face_recognition

# --- Image & Embedding helpers ---

def image_bytes_to_bgr(image_bytes: bytes):
    np_img = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(np_img, cv2.IMREAD_COLOR)
    return img

def get_face_embedding(image_bytes: bytes):
    img = image_bytes_to_bgr(image_bytes)
    if img is None:
        return None, "Invalid image"
    # Convert BGR to RGB for face_recognition
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    boxes = face_recognition.face_locations(rgb, model="hog")  # or "cnn" if you have CUDA/dlib compiled
    if len(boxes) == 0:
        return None, "No face detected"
    # Take the largest face to avoid background faces
    areas = [(b[2]-b[0])*(b[1]-b[3]) for b in boxes]
    main_idx = int(np.argmax(areas))
    encodings = face_recognition.face_encodings(rgb, [boxes[main_idx]])
    if len(encodings) == 0:
        return None, "Failed to compute embedding"
    return np.array(encodings[0], dtype=np.float32), None


def l2_distance(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.linalg.norm(a - b))
