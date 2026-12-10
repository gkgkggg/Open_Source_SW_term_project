import argparse
from pathlib import Path
import cv2
from safeframe import (
    SemanticObjectDetector,
    PrivacyAnonymizer,
    draw_detection_overlay,
    build_comparison_banner,
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="SafeFrame-CV: Automated Privacy Anonymization CLI"
    )
    parser.add_argument("--input", type=str, required=True, help="Path to input image")
    parser.add_argument(
        "--output", type=str, default="outputs/anonymized.jpg", help="Path to output image"
    )
    parser.add_argument(
        "--demo", type=str, default="outputs/demo_comparison.jpg", help="Path to 3-panel demo image"
    )
    parser.add_argument(
        "--mode", type=str, choices=["mosaic", "blur"], default="mosaic", help="Anonymization style"
    )
    parser.add_argument("--block-size", type=int, default=14, help="Mosaic pixel block size")
    parser.add_argument("--threshold", type=float, default=0.45, help="Detection confidence threshold")
    return parser.parse_args()


def main():
    args = parse_args()
    input_path = Path(args.input)
    if not input_path.exists():
        raise FileNotFoundError(f"Input image not found: {input_path}")

    image_bgr = cv2.imread(str(input_path))
    if image_bgr is None:
        raise ValueError(f"Failed to decode image: {input_path}")

    detector = SemanticObjectDetector(threshold=args.threshold)
    detections = detector.detect(image_bgr)

    anonymizer = PrivacyAnonymizer(mode=args.mode, block_size=args.block_size)
    anonymized_bgr, masked_regions = anonymizer.anonymize(image_bgr, detections)

    detected_bgr = draw_detection_overlay(image_bgr, detections, masked_regions)
    comparison_bgr = build_comparison_banner(image_bgr, detected_bgr, anonymized_bgr)

    output_path = Path(args.output)
    demo_path = Path(args.demo)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    demo_path.parent.mkdir(parents=True, exist_ok=True)

    cv2.imwrite(str(output_path), anonymized_bgr)
    cv2.imwrite(str(demo_path), comparison_bgr)

    print(f"[SafeFrame-CV] Detected objects: {len(detections)}")
    print(f"[SafeFrame-CV] Masked regions: {len(masked_regions)}")
    print(f"[SafeFrame-CV] Saved result to: {output_path}")
    print(f"[SafeFrame-CV] Saved comparison demo to: {demo_path}")


if __name__ == "__main__":
    main()