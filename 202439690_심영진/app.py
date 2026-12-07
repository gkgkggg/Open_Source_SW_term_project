"""Run the local PhotoSketch web app: python app.py."""
from base64 import b64encode
from pathlib import Path
from time import perf_counter
import argparse

from flask import Flask, jsonify, render_template, request, send_file
from werkzeug.exceptions import RequestEntityTooLarge
from photosketch.core import MAX_FILE_BYTES, Settings, decode_image, encode_png, transform

ROOT = Path(__file__).resolve().parent


def create_app():
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_BYTES + 1024 * 1024

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/sample")
    def sample():
        return send_file(ROOT / "samples" / "ducks.jpg", mimetype="image/jpeg")

    @app.post("/api/transform")
    def process():
        upload = None
        try:
            upload = request.files.get("image")
            if upload is None or not upload.filename:
                raise ValueError("변환할 사진을 선택하세요.")
            try:
                strength = int(request.form.get("strength", "50"))
                texture = int(request.form.get("texture", "50"))
            except ValueError as exc:
                raise ValueError("강도와 질감은 0~100의 정수여야 합니다.") from exc
            settings = Settings(request.form.get("style", "pencil"), strength, texture)
            started = perf_counter()
            image = decode_image(upload.read(MAX_FILE_BYTES + 1))
            result = transform(image, settings)
            uri = lambda value: "data:image/png;base64," + b64encode(encode_png(value)).decode("ascii")
            return jsonify(original=uri(image), result=uri(result),
                           width=image.shape[1], height=image.shape[0],
                           milliseconds=round((perf_counter() - started) * 1000),
                           settings={"style": settings.style, "strength": settings.strength,
                                     "texture": settings.texture})
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        finally:
            if upload is not None:
                upload.close()

    @app.errorhandler(RequestEntityTooLarge)
    def too_large(_error):
        return jsonify(error="파일이 너무 큽니다. 20MB 이하의 사진을 선택하세요."), 413

    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PhotoSketch local web app")
    parser.add_argument("--port", type=int, default=5065)
    args = parser.parse_args()
    create_app().run(host="127.0.0.1", port=args.port, debug=False)
