import cv2
import numpy as np


def draw_detection_overlay(image_bgr, detections, masked_regions):
    canvas = image_bgr.copy()
    for det in detections:
        x1, y1, x2, y2 = det["box"]
        label_text = f"{det['label']} {det['score']:.2f}"
        cv2.rectangle(canvas, (x1, y1), (x2, y2), (255, 165, 0), 2)
        cv2.putText(
            canvas,
            label_text,
            (x1, max(18, y1 - 6)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 165, 0),
            2,
        )

    for region in masked_regions:
        x1, y1, x2, y2 = region["box"]
        cv2.rectangle(canvas, (x1, y1), (x2, y2), (0, 200, 83), 2)

    return canvas


def build_comparison_banner(original_bgr, detected_bgr, anonymized_bgr, max_width=640):
    panels = []
    titles = ["1. Original", "2. HF + OpenCV Detection", "3. Anonymized Output"]

    for img, title in zip([original_bgr, detected_bgr, anonymized_bgr], titles):
        h, w = img.shape[:2]
        scale = max_width / float(w)
        resized = cv2.resize(img, (max_width, int(h * scale)), interpolation=cv2.INTER_AREA)
        header = np.full((40, max_width, 3), 30, dtype=np.uint8)
        cv2.putText(
            header,
            title,
            (12, 27),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2,
        )
        panels.append(np.vstack([header, resized]))

    min_h = min(p.shape[0] for p in panels)
    aligned = [p[:min_h, :] for p in panels]
    return np.hstack(aligned)