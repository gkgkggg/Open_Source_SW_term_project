"""Convert one photo without opening the browser."""
import argparse
from pathlib import Path
from photosketch.core import STYLES, Settings, decode_image, encode_png, transform


def main():
    parser = argparse.ArgumentParser(description="사진을 스케치 PNG로 변환합니다.")
    parser.add_argument("image", type=Path, help="원본 JPG/PNG/WebP 경로")
    parser.add_argument("-o", "--output", type=Path, default=Path("exports/sketch.png"))
    parser.add_argument("--style", choices=STYLES, default="pencil")
    parser.add_argument("--strength", type=int, default=50)
    parser.add_argument("--texture", type=int, default=50)
    parser.add_argument("--overwrite", action="store_true", help="기존 결과 파일 덮어쓰기 허용")
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".png":
            raise ValueError("출력 파일 확장자는 .png여야 합니다.")
        if args.image.resolve() == args.output.resolve():
            raise ValueError("원본 이미지와 다른 출력 경로를 선택하세요.")
        if args.output.exists() and not args.overwrite:
            raise ValueError("결과 파일이 이미 있습니다. 다른 이름 또는 --overwrite를 사용하세요.")
        if args.image.stat().st_size > 20 * 1024 * 1024:
            raise ValueError("20MB 이하의 사진을 선택하세요.")
        settings = Settings(args.style, args.strength, args.texture)
        image = decode_image(args.image.read_bytes())
        result = transform(image, settings)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("wb" if args.overwrite else "xb") as f:
            f.write(encode_png(result))
    except (ValueError, OSError) as exc:
        parser.exit(1, f"오류: {exc}\n")
    print(f"Saved {args.output} ({result.shape[1]} x {result.shape[0]}, {args.style})")


if __name__ == "__main__":
    main()
