import os
import tempfile

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as functional
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS
from huggingface_hub import hf_hub_download
from PIL import Image
from torchvision import models

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024  # 100 MB
allowed_origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "*").split(",")
    if origin.strip()
]
CORS(app, origins=allowed_origins)

model_id = "Naman712/Deep-fake-detection"
token = os.getenv("HUGGINGFACE_TOKEN")
if not token:
    raise RuntimeError(
        "HUGGINGFACE_TOKEN is required. Accept the model conditions at "
        "https://huggingface.co/Naman712/Deep-fake-detection, create a read token, "
        "and set it in backend/.env."
    )

class DeepFakeDetector(nn.Module):
    def __init__(self):
        super().__init__()
        backbone = models.resnext50_32x4d(weights=None)
        self.model = nn.Sequential(*list(backbone.children())[:-2])
        self.lstm = nn.LSTM(2048, 2048, 1, bidirectional=False, bias=False)
        self.dropout = nn.Dropout(0.4)
        self.linear1 = nn.Linear(2048, 2)
        self.pool = nn.AdaptiveAvgPool2d(1)

    def forward(self, inputs):
        batch_size, sequence_length, channels, height, width = inputs.shape
        inputs = inputs.view(batch_size * sequence_length, channels, height, width)
        features = self.model(inputs)
        features = self.pool(features).view(batch_size, sequence_length, 2048)
        sequence_output, _ = self.lstm(features, None)
        return self.dropout(self.linear1(sequence_output[:, -1, :]))


print("Loading model; the first download may take a while...")
weights_path = hf_hub_download(
    repo_id=model_id,
    filename="model_87_acc_20_frames_final_data.pt",
    token=token,
)
detector = DeepFakeDetector()
detector.load_state_dict(torch.load(weights_path, map_location="cpu", weights_only=True))
detector.eval()
print("Model loaded.")

frame_mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
frame_std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
class_labels = ("fake", "real")


def preprocess_video(path):
    capture = cv2.VideoCapture(path)
    try:
        total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if total_frames <= 0:
            raise ValueError("The uploaded video contains no readable frames.")

        frame_indices = np.linspace(0, total_frames - 1, min(20, total_frames), dtype=int)
        frames = []
        for frame_index in frame_indices:
            capture.set(cv2.CAP_PROP_POS_FRAMES, int(frame_index))
            success, frame = capture.read()
            if not success:
                continue

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame = Image.fromarray(frame).resize((112, 112))
            pixels = np.asarray(frame, dtype=np.float32) / 255.0
            pixels = (pixels - frame_mean) / frame_std
            frames.append(torch.from_numpy(pixels.transpose(2, 0, 1).copy()))

        if not frames:
            raise ValueError("The uploaded video contains no readable frames.")
        while len(frames) < 20:
            frames.append(frames[-1])
        return torch.stack(frames[:20]).unsqueeze(0)
    finally:
        capture.release()

@app.get("/health")
def health():
    return jsonify({"status": "ok", "model_loaded": True})

@app.post("/analyze")
def analyze():
    video = request.files.get("video")
    if video is None or not video.filename:
        return jsonify({"error": "Choose a video file."}), 400

    extension = os.path.splitext(video.filename)[1].lower()
    if extension not in {".mp4", ".mov", ".avi", ".webm"}:
        return jsonify({"error": "Use an MP4, MOV, AVI, or WebM video."}), 400

    temp_path = None
    try:
        # Use a generated filename; do not trust the uploaded filename.
        with tempfile.NamedTemporaryFile(suffix=extension, delete=False) as temp:
            temp_path = temp.name
            video.save(temp_path)

        inputs = preprocess_video(temp_path)
        with torch.inference_mode():
            logits = detector(inputs)
            probabilities = functional.softmax(logits[0], dim=0).tolist()

        predictions = [
            {"label": label, "score": float(probabilities[index])}
            for index, label in enumerate(class_labels)
        ]
        best = max(predictions, key=lambda item: item["score"])

        return jsonify({
            "label": best["label"],
            "score": float(best["score"]),
            "predictions": predictions,
        })
    except Exception as error:
        app.logger.exception("Video analysis failed")
        return jsonify({"error": str(error)}), 500
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)