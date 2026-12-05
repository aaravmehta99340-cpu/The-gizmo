import cv2
from ultralytics import YOLO


class OfflineYoloTracker:
    """100% Offline YOLOv8-Nano object tracker for Raspberry Pi."""

    def __init__(self, model_path="yolov8n.pt", simulation=True):
        self.simulation = simulation
        self.model = None if simulation else YOLO(model_path)

    def find_object(self, target_name="bottle", camera_index=0):
        target_name = target_name.lower().strip()

        if self.simulation:
            return {
                "found": True,
                "label": target_name,
                "confidence": 0.91,
                "x_offset_norm": 0.12,  # -1.0 (left) to +1.0 (right)
            }

        cap = cv2.VideoCapture(camera_index)
        ok, frame = cap.read()
        cap.release()
        if not ok or frame is None:
            return {"found": False, "error": "Camera not detected"}

        frame_width = frame.shape[1]
        center_x = frame_width / 2.0
        results = self.model.predict(frame, verbose=False)[0]

        for box in results.boxes:
            label = self.model.names[int(box.cls[0])].lower()
            conf = float(box.conf[0])
            if target_name in label and conf >= 0.45:
                x1, _, x2, _ = box.xyxy[0].tolist()
                obj_center_x = (x1 + x2) / 2.0
                offset = round((obj_center_x - center_x) / center_x, 3)
                return {
                    "found": True,
                    "label": label,
                    "confidence": round(conf, 2),
                    "x_offset_norm": offset,
                }

        return {"found": False, "label": target_name}


if __name__ == "__main__":
    tracker = OfflineYoloTracker(simulation=True)
    print(tracker.find_object("bottle"))
