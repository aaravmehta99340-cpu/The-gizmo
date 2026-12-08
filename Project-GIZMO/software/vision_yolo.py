import io
import time

try:
    import cv2
except Exception:
    cv2 = None

try:
    import numpy as np
except Exception:
    np = None

try:
    from PIL import Image, ImageDraw
except Exception:
    Image = None
    ImageDraw = None


class GizmoVision:
    def __init__(self):
        self.enabled = False
        self.cap = None
        self.model = None
        self.camera_error = None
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

        self.camera_error = None
        if self.enabled and self.cap is None:
            if cv2 is None:
                self.camera_error = "OpenCV (cv2) not installed; showing standby feed."
                self.enabled = False
            else:
                # CAP_DSHOW avoids slow/hanging webcam open on Windows laptops
                backend = getattr(cv2, "CAP_DSHOW", 0)
                cap = cv2.VideoCapture(0, backend)
                if not cap.isOpened():
                    cap.release()
                    cap = cv2.VideoCapture(0)
                if cap.isOpened():
                    self.cap = cap
                else:
                    cap.release()
                    self.camera_error = "No physical webcam detected; showing simulation feed."
                    self.enabled = False
        elif not self.enabled and self.cap is not None:
            try:
                self.cap.release()
            except Exception:
                pass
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

    def _build_standby_jpeg(self):
        if cv2 is not None and np is not None:
            frame = np.zeros((360, 640, 3), dtype=np.uint8)
            frame[:] = (36, 22, 15)  # BGR dark navy
            cv2.putText(
                frame,
                "GIZMO YOLOv8 VISION (SIM / STANDBY)",
                (92, 62),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.72,
                (248, 189, 56),
                2,
            )
            cv2.rectangle(frame, (240, 120), (400, 305), (128, 222, 74), 2)
            cv2.putText(
                frame,
                "bottle 91% | 21.5 cm",
                (225, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (128, 222, 74),
                2,
            )
            status_line = self.camera_error or "Click 'Camera ON' to start live webcam + YOLOv8"
            cv2.putText(
                frame,
                status_line[:58],
                (82, 340),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (184, 163, 148),
                1,
            )
            ok, buf = cv2.imencode(".jpg", frame)
            if ok:
                return buf.tobytes()

        if Image is not None and ImageDraw is not None:
            img = Image.new("RGB", (640, 360), (15, 22, 36))
            draw = ImageDraw.Draw(img)
            draw.text((130, 50), "GIZMO YOLOv8 VISION (SIM / STANDBY)", fill=(56, 189, 248))
            draw.rectangle([240, 115, 400, 300], outline=(74, 222, 128), width=3)
            draw.text((248, 95), "bottle 91% | 21.5 cm", fill=(74, 222, 128))
            out = io.BytesIO()
            img.save(out, format="JPEG", quality=85)
            return out.getvalue()

        return b""

    def get_frame_jpeg(self):
        if self.enabled and self.cap is not None and cv2 is not None and self.cap.isOpened():
            ok, cam_frame = self.cap.read()
            if ok and cam_frame is not None:
                if self.model is not None:
                    try:
                        results = self.model(cam_frame, verbose=False)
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
                                cv2.rectangle(cam_frame, (x1, y1), (x2, y2), (248, 189, 56), 2)
                                cv2.putText(
                                    cam_frame,
                                    f"{label} {dist_cm}cm",
                                    (x1, max(20, y1 - 8)),
                                    cv2.FONT_HERSHEY_SIMPLEX,
                                    0.6,
                                    (248, 189, 56),
                                    2,
                                )
                        if dets:
                            self.latest_detections = dets
                    except Exception as e:
                        print(f"[Vision] Inference warning: {e}")

                enc_ok, buf = cv2.imencode(".jpg", cam_frame)
                if enc_ok:
                    return buf.tobytes()

        return self._build_standby_jpeg()

    def generate_frames(self):
        while True:
            jpg = self.get_frame_jpeg()
            if jpg:
                header = (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n"
                    + f"Content-Length: {len(jpg)}\r\n\r\n".encode("ascii")
                )
                yield header + jpg + b"\r\n"
            time.sleep(0.08)
