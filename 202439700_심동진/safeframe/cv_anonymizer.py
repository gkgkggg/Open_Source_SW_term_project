import os
import shutil
from pathlib import Path
import cv2


class PrivacyAnonymizer:
    def __init__(self, mode="mosaic", block_size=12):
        self.mode = mode
        self.block_size = max(4, block_size)
        xml_name = "haarcascade_frontalface_default.xml"
        cascade_path = os.path.join(cv2.data.haarcascades, xml_name)

        if os.name == "nt":
            public_xml = Path("C:/Users/Public") / xml_name
            if not public_xml.exists():
                shutil.copyfile(cascade_path, public_xml)
            cascade_path = str(public_xml)

        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        self.hog = cv2.HOGDescriptor()
        self.hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

    def _compute_iou(self, box_a, box_b):
        ax1, ay1, ax2, ay2 = box_a
        bx1, by1, bx2, by2 = box_b
        inter_x1 = max(ax1, bx1)
        inter_y1 = max(ay1, by1)
        inter_x2 = min(ax2, bx2)
        inter_y2 = min(ay2, by2)
        inter_w = max(0, inter_x2 - inter_x1)
        inter_h = max(0, inter_y2 - inter_y1)
        inter_area = inter_w * inter_h
        if inter_area == 0:
            return 0.0
        area_a = max(1, (ax2 - ax1) * (ay2 - ay1))
        area_b = max(1, (bx2 - bx1) * (by2 - by1))
        return inter_area / float(area_a + area_b - inter_area)

    def _detect_hog_pedestrians(self, image_bgr, existing_detections):
        img_h, img_w = image_bgr.shape[:2]
        rects, weights = self.hog.detectMultiScale(
            image_bgr, winStride=(8, 8), padding=(8, 8), scale=1.05
        )
        existing_people = [d["box"] for d in existing_detections if d["label"] == "person"]
        extra_people = []

        for (x, y, w, h), weight in zip(rects, weights):
            score = float(weight)
            if score < 0.45:
                continue
            if h < w * 1.4 or h < img_h * 0.15:
                continue
            cand_box = (int(x), int(y), int(x + w), int(y + h))
            if any(self._compute_iou(cand_box, p_box) > 0.3 for p_box in existing_people):
                continue
            extra_people.append({"label": "person", "score": round(score, 4), "box": cand_box})
            existing_people.append(cand_box)

        return extra_people

    def _apply_effect(self, roi):
        h, w = roi.shape[:2]
        if h == 0 or w == 0:
            return roi

        if self.mode == "blur":
            k_w = (w // 3) | 1
            k_h = (h // 3) | 1
            return cv2.GaussianBlur(roi, (max(15, k_w), max(15, k_h)), 0)

        small_w = max(1, w // self.block_size)
        small_h = max(1, h // self.block_size)
        temp = cv2.resize(roi, (small_w, small_h), interpolation=cv2.INTER_LINEAR)
        return cv2.resize(temp, (w, h), interpolation=cv2.INTER_NEAREST)

    def _refine_face_boxes(self, image_bgr, person_box):
        img_h, img_w = image_bgr.shape[:2]
        x1, y1, x2, y2 = person_box
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(img_w, x2), min(img_h, y2)

        person_roi = image_bgr[y1:y2, x1:x2]
        if person_roi.size == 0:
            return []

        person_w = x2 - x1
        person_h = y2 - y1
        fallback_box = [
            (
                x1 + int(person_w * 0.22),
                y1 + int(person_h * 0.03),
                x2 - int(person_w * 0.22),
                y1 + max(1, int(person_h * 0.25)),
            )
        ]

        if self.face_cascade.empty():
            return fallback_box

        gray = cv2.cvtColor(person_roi, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=4, minSize=(20, 20)
        )

        if len(faces) == 0:
            return fallback_box

        refined = []
        for fx, fy, fw, fh in faces:
            pad_x = int(fw * 0.15)
            pad_y = int(fh * 0.15)
            refined.append(
                (
                    x1 + fx - pad_x,
                    y1 + fy - pad_y,
                    x1 + fx + fw + pad_x,
                    y1 + fy + fh + pad_y,
                )
            )
        return refined

    def _refine_vehicle_plate_boxes(self, vehicle_box):
        x1, y1, x2, y2 = vehicle_box
        h = y2 - y1
        w = x2 - x1
        plate_y1 = y1 + int(h * 0.45)
        plate_y2 = y1 + int(h * 0.80)
        plate_x1 = x1 + int(w * 0.20)
        plate_x2 = x2 - int(w * 0.20)
        return [(plate_x1, plate_y1, plate_x2, plate_y2)]

    def anonymize(self, image_bgr, detections):
        output = image_bgr.copy()
        img_h, img_w = output.shape[:2]
        masked_regions = []

        hog_people = self._detect_hog_pedestrians(output, detections)
        all_detections = list(detections) + hog_people
        ordered_detections = sorted(
            all_detections, key=lambda d: 1 if d["label"] == "person" else 0
        )

        for det in ordered_detections:
            label = det["label"]
            box = det["box"]

            if label == "person":
                targets = self._refine_face_boxes(output, box)
                tag = "face"
            elif label in {"car", "truck", "bus", "motorcycle"}:
                targets = self._refine_vehicle_plate_boxes(box)
                tag = "plate_area"
            else:
                targets = [box]
                tag = label

            for tx1, ty1, tx2, ty2 in targets:
                tx1, ty1 = max(0, tx1), max(0, ty1)
                tx2, ty2 = min(img_w, tx2), min(img_h, ty2)
                if tx2 > tx1 and ty2 > ty1:
                    output[ty1:ty2, tx1:tx2] = self._apply_effect(output[ty1:ty2, tx1:tx2])
                    masked_regions.append({"type": tag, "box": (tx1, ty1, tx2, ty2)})

        return output, masked_regions