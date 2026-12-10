import torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForObjectDetection


class SemanticObjectDetector:
    def __init__(self, model_name="hustvl/yolos-tiny", threshold=0.45, person_threshold=0.12):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.threshold = threshold
        self.person_threshold = person_threshold
        self.processor = AutoImageProcessor.from_pretrained(model_name)
        self.model = AutoModelForObjectDetection.from_pretrained(model_name).to(self.device)
        self.model.eval()
        self.target_labels = {
            "person",
            "car",
            "truck",
            "bus",
            "motorcycle",
            "cell phone",
            "laptop",
        }

    def detect(self, image_bgr):
        image_rgb = image_bgr[:, :, ::-1]
        pil_image = Image.fromarray(image_rgb)
        inputs = self.processor(images=pil_image, return_tensors="pt").to(self.device)

        with torch.no_grad():
            outputs = self.model(**inputs)

        min_threshold = min(self.threshold, self.person_threshold)
        target_sizes = torch.tensor([pil_image.size[::-1]], device=self.device)
        results = self.processor.post_process_object_detection(
            outputs, threshold=min_threshold, target_sizes=target_sizes
        )[0]

        detections = []
        for score, label_id, box in zip(results["scores"], results["labels"], results["boxes"]):
            label = self.model.config.id2label[label_id.item()]
            score_val = float(score.item())
            required_score = self.person_threshold if label == "person" else self.threshold
            if label in self.target_labels and score_val >= required_score:
                x1, y1, x2, y2 = [int(round(coord)) for coord in box.tolist()]
                detections.append(
                    {
                        "label": label,
                        "score": round(score_val, 4),
                        "box": (x1, y1, x2, y2),
                    }
                )
        return detections