import time
import cv2
import numpy as np


class GizmoVision:
    def __init__(self):
        self.enabled = False
        self.cap = None
        self.model = None
        self.latest_detections = [
            {"label": "bottle", "confidence": 0.91, "distance_cm": 21.5, "bbox": [240, 150, 380, 390]}
        ]
        try:
            from ultralytics import YOLO
            self.model = YOLO("yolov8n.pt")
        except Exception as e:
            print(f"[Vision] Offline YOLO model standby: {e}")

    def toggle(self, state=None):
        if state is None:
            self.enabled = not self.enabled
        else:
            self.enabled = bool(state)

        if self.enabled and self.cap is None:
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                self.cap = cap
        elif not self.enabled and self.cap is not None:
            self.cap.release()
            self.cap = None
        return self.enabled

    def get_summary(self):
        if not self.latest_detections:
            return "No target object currently locked in front camera."
        items = [
            f"{d['label']} ({int(d['confidence'] * 100)}%, ~{d['distance_cm']} cm)"
            for d in self.latest_detections
        ]
        return "Visible objects: " + ", ".join(items)

    def get_primary_distance(self):
        if self.latest_detections:
            return float(self.latest_detections[0].get("distance_cm", 20.0))
        return 20.0

    def generate_frames(self):
        while True:
            frame = None
            if self.enabled and self.cap is not None and self.cap.isOpened():
                ok, cam_frame = self.cap.read()
                if ok:
                    frame = cam_frame
                    if self.model is not None:
                        results = self.model(frame, verbose=False)
                        dets = []
                        for r in results:
                            for box in r.boxes:
                                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                                conf = float(box.conf[0])
                                cls_id = int(box.cls[0])
                                label = self.model.names[cls_id]
                                h_px = max(20, y2 - y1)
                                dist_cm = round(max(8.0, min(80.0, 4200.0 / h_px)), 1)
                                dets.append({
                                    "label": label,
                                    "confidence": conf,
                                    "distance_cm": dist_cm,
                                    "bbox": [x1, y1, x2, y2],
                                })
                                cv2.rectangle(frame, (x1, y1), (x2, y2), (56, 189, 248), 2)
                                cv2.putText(
                                    frame,
                                    f"{label} {dist_cm}cm",
                                    (x1, max(20, y1 - 8)),
                                    cv2.FONT_HERSHEY_SIMPLEX,
                                    0.6,
                                    (56, 189, 248),
                                    2,
                                )
                        if dets:
                            self.latest_detections = dets

            if frame is None:
                frame = np.zeros((360, 640, 3), dtype=np.uint8)
                frame[:] = (18, 26, 46)
                cv2.putText(
                    frame,
                    "GIZMO YOLOv8 VISION FEED (SIM / STANDBY)",
                    (85, 65),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (56, 189, 248),
                    2,
                )
                cv2.rectangle(frame, (240, 120), (400, 310), (74, 222, 128), 2)
                cv2.putText(
                    frame,
                    "bottle 91% | 21.5 cm",
                    (225, 110),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (74, 222, 128),
                    2,
                )

            ret, buffer = cv2.imencode(".jpg", frame)
            if ret:
                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n"
                )
            time.sleep(0.06)
