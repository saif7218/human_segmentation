import os
os.environ["ORT_PROVIDERS"] = "CPUExecutionProvider"

import glob
from flask import Flask, render_template, request
from logger import logger

app = Flask(__name__)

logger.info("Loading model (U^2-Net cached, ready)...")
from prediction_pipeline import SinglePrediction
predictor = SinglePrediction()
logger.info("Ready!")

def clean_directory(directory):
    """Delete all files in a directory."""
    for f in glob.glob(os.path.join(directory, "*")):
        try:
            os.remove(f)
        except Exception:
            pass

@app.route("/", methods=["GET"])
def index():
    old_ui = request.args.get("old_ui")
    template_name = "index_old.html" if old_ui == "1" else "index.html"
    return render_template(template_name, upload=False)

@app.route("/segment", methods=["POST"])
def segment():
    if "file" not in request.files:
        return "No file uploaded", 400
    file = request.files["file"]
    if file.filename == "":
        return "Empty filename", 400

    # Clean both directories before new segmentation
    upload_dir = os.path.join("static", "uploads")
    results_dir = os.path.join("static", "results")
    os.makedirs(upload_dir, exist_ok=True)
    os.makedirs(results_dir, exist_ok=True)
    clean_directory(upload_dir)
    clean_directory(results_dir)

    filepath = os.path.join(upload_dir, file.filename)
    file.save(filepath)
    logger.info("Received file: " + file.filename)

    try:
        mask_path = predictor.predict(filepath)
    except Exception as e:
        logger.error("Segmentation error: " + str(e))
        return render_template("index.html", upload=False, error=True)

    maskfile = os.path.join("static", "results", os.path.splitext(file.filename)[0] + ".png")
    return render_template("index.html", upload=True, filename=file.filename, maskfile=maskfile)

if __name__ == "__main__":
    print("Starting server...")
    app.run(host="0.0.0.0", port=5000)
