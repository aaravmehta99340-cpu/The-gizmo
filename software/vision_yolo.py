import io
import threading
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
        self._lock = threading.Lock()
        self.enabled = False
        self.cap = None
        self.model = None
        self.camera_error = None
        self.latest_detections = []
        try:
            from ultralytics import YOLO
            self.model = YOLO("yolov8n.pt")
        except Exception as e:
            print(f"[Vision] Offline YOLO model standby: {e}")

    def toggle(self, state=None):
        with self._lock:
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
                        self.camera_error = "No physical webcam detected; showing standby feed."
                        self.enabled = False
            elif not self.enabled and self.cap is not None:
                try:
                    self.cap.release()
                except Exception:
                    pass
                self.cap = None
                self.latest_detections = []
            elif not self.enabled:
                self.latest_detections = []
            return self.enabled

    def get_summary(self):
        with self._lock:
            dets = list(self.latest_detections)
            enabled = self.enabled
        if not dets:
            if not enabled:
                return "Camera standby (no live target locked)."
            return "No target object currently locked in front camera."
        items = [
            f"{d['label']} ({int(d['confidence'] * 100)}%, ~{d['distance_cm']} cm)"
            for d in dets
        ]
        return "Visible objects: " + ", ".join(items)

    def get_latest_detections(self):
        with self._lock:
            return list(self.latest_detections)

    def get_primary_distance(self):
        with self._lock:
            if self.latest_detections:
                return float(self.latest_detections[0].get("distance_cm", 20.0))
        return 20.0

    def _build_standby_jpeg(self, err_msg=None):
        if cv2 is not None and np is not None:
            frame = np.zeros((360, 640, 3), dtype=np.uint8)
            frame[:] = (36, 22, 15)  # BGR dark navy
            cv2.putText(
                frame,
                "GIZMO YOLOv8 VISION (STANDBY)",
                (125, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.76,
                (248, 189, 56),
                2,
            )
            cv2.rectangle(frame, (195, 130), (445, 255), (100, 116, 139), 2)
            cv2.putText(
                frame,
                "CAMERA OFF",
                (252, 200),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (148, 163, 184),
                2,
            )
            status_line = err_msg or "Click 'Camera ON' to start live webcam + YOLOv8"
            cv2.putText(
                frame,
                status_line[:58],
                (82, 325),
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
            draw.text((155, 70), "GIZMO YOLOv8 VISION (STANDBY)", fill=(56, 189, 248))
            draw.rectangle([195, 130, 445, 255], outline=(100, 116, 139), width=3)
            draw.text((265, 185), "CAMERA OFF", fill=(148, 163, 184))
            draw.text((90, 315), (err_msg or "Click 'Camera ON' to start live webcam")[:64], fill=(148, 163, 184))
            out = io.BytesIO()
            img.save(out, format="JPEG", quality=85)
            return out.getvalue()

        return b""

    def get_frame_jpeg(self):
        cam_frame = None
        err_msg = None
        with self._lock:
            err_msg = self.camera_error
            if self.enabled and self.cap is not None and cv2 is not None and self.cap.isOpened():
                ok, frame = self.cap.read()
                if ok and frame is not None:
                    cam_frame = frame
                else:
                    self.camera_error = "Webcam frame read failed; switching to standby."
                    err_msg = self.camera_error
                    self.enabled = False
                    try:
                        self.cap.release()
                    except Exception:
                        pass
                    self.cap = None
                    self.latest_detections = []

        if cam_frame is not None:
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
                    with self._lock:
                        self.latest_detections = dets
                except Exception as e:
                    print(f"[Vision] Inference warning: {e}")

            enc_ok, buf = cv2.imencode(".jpg", cam_frame)
            if enc_ok:
                return buf.tobytes()

        return self._build_standby_jpeg(err_msg)

    def generate_frames(self):
        try:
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
        except GeneratorExit:
            return

    def cleanup(self):
        with self._lock:
            if self.cap is not None:
                try:
                    self.cap.release()
                except Exception:
                    pass
                self.cap = None
            self.enabled = False
            self.latest_detections = []
