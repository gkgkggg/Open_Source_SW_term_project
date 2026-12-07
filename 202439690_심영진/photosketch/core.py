"""Reusable OpenCV image pipeline shared by the web app and CLI."""
from dataclasses import dataclass
import os

os.environ.setdefault("OPENCV_IO_MAX_IMAGE_PIXELS", "24000000")
import cv2
import numpy as np

MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_SIDE = 2200
STYLES = ("pencil", "ink", "cartoon")


@dataclass(frozen=True)
class Settings:
    style: str = "pencil"
    strength: int = 50
    texture: int = 50

    def __post_init__(self):
        if self.style not in STYLES:
            raise ValueError("지원하지 않는 스타일입니다.")
        for value in (self.strength, self.texture):
            if type(value) is not int or not 0 <= value <= 100:
                raise ValueError("강도와 질감은 0~100의 정수여야 합니다.")


def decode_image(data: bytes) -> np.ndarray:
    if not data or len(data) > MAX_FILE_BYTES:
        raise ValueError("20MB 이하의 이미지 파일을 선택하세요.")
    try:
        image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    except cv2.error as exc:
        raise ValueError("이미지를 읽지 못했습니다. JPG·PNG·WebP 파일을 확인하세요.") from exc
    if image is None:
        raise ValueError("이미지를 읽지 못했습니다. JPG·PNG·WebP 파일을 확인하세요.")
    height, width = image.shape[:2]
    if max(height, width) > MAX_SIDE:
        scale = MAX_SIDE / max(height, width)
        image = cv2.resize(image, (max(1, round(width * scale)),
                                  max(1, round(height * scale))), interpolation=cv2.INTER_AREA)
    if min(image.shape[:2]) < 3:
        raise ValueError("가로·세로가 각각 3픽셀 이상인 이미지를 선택하세요.")
    return image


def transform(image: np.ndarray, settings: Settings) -> np.ndarray:
    """Return a new BGR uint8 image; the caller's original stays intact."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    if settings.style == "pencil":
        # Remove fine sensor noise while retaining the boundaries of objects.
        smooth_gray = cv2.bilateralFilter(gray, 5, 25, 25)
        kernel = 7 + 2 * round(settings.texture / 5)
        blurred = cv2.GaussianBlur(255 - smooth_gray, (kernel, kernel), 0)
        sketch = cv2.divide(smooth_gray, np.maximum(255 - blurred, 1), scale=256)
        # A stronger gamma curve makes faint strokes clearer on white paper.
        gamma = 1.2 + settings.strength / 18
        sketch = np.uint8(np.rint(255 * (sketch / 255.0) ** gamma))
        return cv2.cvtColor(sketch, cv2.COLOR_GRAY2BGR)
    block = 9 + 2 * round(settings.texture / 10)
    edges = cv2.adaptiveThreshold(
        cv2.medianBlur(gray, 3), 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, block, 18 - settings.strength * 0.14)
    if settings.style == "ink":
        return cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    smooth = cv2.bilateralFilter(image, 9, 40 + settings.texture, 40 + settings.texture)
    # Lift shadows and modestly increase saturation before simplifying colors.
    hsv = cv2.cvtColor(smooth, cv2.COLOR_BGR2HSV)
    brightness_lut = np.uint8(np.rint(255 * (np.arange(256) / 255.0) ** 0.88))
    hsv[:, :, 2] = cv2.LUT(hsv[:, :, 2], brightness_lut)
    hsv[:, :, 1] = np.uint8(np.clip(np.rint(hsv[:, :, 1] * 1.08), 0, 255))
    bright = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    step = 12 + settings.texture // 5
    # Round to the nearest color level; flooring every channel darkened photos.
    colors = np.uint8(np.clip(((bright.astype(np.uint16) + step // 2) // step) * step, 0, 255))
    smooth_gray = cv2.cvtColor(smooth, cv2.COLOR_BGR2GRAY)
    edges = cv2.adaptiveThreshold(
        smooth_gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, block, 18 - settings.strength * 0.14)
    # Shade outlines instead of replacing their pixels with solid black.
    line_brightness = 0.70 - settings.strength * 0.0046
    shade = line_brightness + (1 - line_brightness) * (edges[:, :, None] / 255.0)
    return np.uint8(np.rint(colors * shade))


def encode_png(image: np.ndarray) -> bytes:
    success, encoded = cv2.imencode(".png", image)
    if not success:
        raise ValueError("결과 이미지를 저장할 수 없습니다.")
    return encoded.tobytes()
