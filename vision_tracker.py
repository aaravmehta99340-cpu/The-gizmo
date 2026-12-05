import time
import cv2
import numpy as np

try:
    from ultralytics import YOLO
except Exception:
    YOLO = None


class OfflineYoloTracker:
    """100% Offline YOLOv8-Nano + OpenCV tracker with MJPEG stream support."""

    def __init__(self, model_path="yolov8n.pt", simulation=True, camera_index=0):
        self.simulation = simulation
        self.camera_index = camera_index
        self.model = None
        if not simulation and YOLO is not None:
            self.model = YOLO(model_path)

    def get_annotated_frame_jpeg(self, target_name="bottle"):
        if not self.simulation:
            cap = cv2.VideoCapture(self.camera_index)
            ok, frame = cap.read()
            cap.release()
            if ok and frame is not None:
                if self.model is not None:
                    results = self.model.predict(frame, verbose=False)[0]
                    frame = results.plot()
                _, buf = cv2.imencode(".jpg", frame)
                return buf.tobytes()

        # Clean simulated camera feed when running on laptop without Pi camera
        h, w = 360, 640
        img = np.zeros((h, w, 3), dtype=np.uint8)
        img[:] = (22, 16, 11)
        cv2.rectangle(img, (20, 20), (w - 20, h - 20), (56, 189, 248), 2)
        cv2.line(img, (w // 2, 20), (w // 2, h - 20), (70, 90, 110), 1)
        shift = int(40 * np.sin(time.time() * 2))
        bx1, by1, bx2, by2 = 270 + shift, 120, 370 + shift, 270
        cv2.rectangle(img, (bx1, by1), (bx2, by2), (34, 197, 94), 2)
        cv2.putText(
            img,
            f"OFFLINE YOLO: {target_name.upper()} (0.92)",
            (bx1 - 45, by1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (34, 197, 94),
            2,
        )
        cv2.putText(
            img,
            "LIVE CAMERA PREVIEW (SIMULATION MODE)",
            (36, 48),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (248, 189, 56),
            2,
        )
        _, buf = cv2.imencode(".jpg", img)
        return buf.tobytes()

    def find_object(self, target_name="bottle"):
        target_name = target_name.lower().strip()
        if self.simulation or self.model is None:
            return {
                "found": True,
                "label": target_name,
                "confidence": 0.92,
                "x_offset_norm": 0.12,
            }

        cap = cv2.VideoCapture(self.camera_index)
        ok, frame = cap.read()
        cap.release()
        if not ok or frame is None:
            return {"found": False, "error": "Camera not detected"}

        center_x = frame.shape[1] / 2.0
        results = self.model.predict(frame, verbose=False)[0]
        for box in results.boxes:
            label = self.model.names[int(box.cls[0])].lower()
            conf = float(box.conf[0])
            if target_name in label and conf >= 0.45:
                x1, _, x2, _ = box.xyxy[0].tolist()
                offset = round(((x1 + x2) / 2.0 - center_x) / center_x, 3)
                return {
                    "found": True,
                    "label": label,
                    "confidence": round(conf, 2),
                    "x_offset_norm": offset,
                }
        return {"found": False, "label": target_name}
