from flask import Flask, request, jsonify
from PIL import Image
from routing import DESTS, directions


def create_app(predict):
    app = Flask(__name__, static_folder="dist", static_url_path="")
    app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024

    @app.get("/")
    def home():
        return app.send_static_file("index.html")

    @app.get("/health")
    def health():
        return {"ready": True}

    @app.errorhandler(413)
    def too_large(_):
        return jsonify(error="Please use a photo under 12 MB."), 413

    @app.post("/api/navigate")
    def navigate():
        dest = request.form.get("destination")
        photo = request.files.get("photo")
        if dest not in DESTS or not photo:
            return jsonify(error="Choose a destination and a photo."), 400
        try:
            with Image.open(
                photo.stream,
                formats=(
                    ["JPEG", "PNG", "WEBP", "HEIF"]
                    if "HEIF" in Image.OPEN
                    else ["JPEG", "PNG", "WEBP"]
                ),
            ) as image:
                if image.width * image.height > 24000000:
                    return jsonify(error="Use a photo of 24 megapixels or less."), 413
                image.load()
                pred = predict(image)
        except (OSError, ValueError, Image.DecompressionBombError):
            return jsonify(error="Cannot read photo. Try a JPEG or PNG."), 400
        return jsonify(
            prediction={"confidence": pred["confidence"]},
            directions=directions(pred["node"], pred["orientation"], dest),
        )

    return app


def production():
    from model import predict_image

    return create_app(predict_image)
