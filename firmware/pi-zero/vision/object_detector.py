import threading
import queue
import json
import os

class ObjectDetector:
    def __init__(self):
        self.running = False
        self.detection_queue = queue.Queue()
        self.thread = None

    def start(self):
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        try:
            import tflite_runtime.interpreter as tflite
            model_path = os.path.join(os.path.dirname(__file__), "models", "coco_ssd_mobilenet_v1_1.0_quant.tflite")
            labels_path = os.path.join(os.path.dirname(__file__), "models", "coco_labels.txt")

            if not os.path.exists(model_path):
                print("[VISION] Model not found, using simulation")
                return

            interpreter = tflite.Interpreter(model_path=model_path)
            interpreter.allocate_tensors()
            input_details = interpreter.get_input_details()
            output_details = interpreter.get_output_details()

            import picamera
            camera = picamera.PiCamera()
            camera.resolution = (320, 320)

            while self.running:
                import numpy as np
                frame = np.empty((320, 320, 3), dtype=np.uint8)
                camera.capture(frame, format="rgb")
                frame = np.expand_dims(frame, axis=0).astype(np.uint8)

                interpreter.set_tensor(input_details[0]["index"], frame)
                interpreter.invoke()

                boxes = interpreter.get_tensor(output_details[0]["index"])[0]
                classes = interpreter.get_tensor(output_details[1]["index"])[0]
                scores = interpreter.get_tensor(output_details[2]["index"])[0]

                for i in range(len(scores)):
                    if scores[i] > 0.5:
                        class_id = int(classes[i])
                        label = self._label_for(class_id)
                        self.detection_queue.put({
                            "label": label,
                            "confidence": float(scores[i]),
                            "box": boxes[i].tolist(),
                        })

        except ImportError:
            print("[VISION] tflite_runtime not available, using fallback")
        except Exception as e:
            print(f"[VISION] Error: {e}")

    def _label_for(self, class_id):
        labels = ["person", "bicycle", "car", "motorcycle", "airplane", "bus",
                  "train", "truck", "boat", "traffic light", "fire hydrant",
                  "stop sign", "parking meter", "bench", "bird", "cat", "dog",
                  "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe"]
        return labels[class_id] if class_id < len(labels) else "unknown"

    def get_detection(self):
        try:
            return self.detection_queue.get_nowait()
        except queue.Empty:
            return None

    def stop(self):
        self.running = False
