# Deepfake Shield

Deepfake Shield is a web application for checking whether a video may contain synthetic or manipulated media. It combines a static frontend with a Dockerized Flask and PyTorch backend.

## Live application

**[Open the live Deepfake Shield app](https://mj-20-4.github.io/Deepfake-detection-main/)**

The frontend is hosted on GitHub Pages. The backend API is intended to be hosted at:

**[View the Deepfake Shield backend API](https://MJ-20-04-deepfake-shield-api.hf.space/health)**

## Using the app

### 1. Select a video

Choose a supported video file, then select **Analyze now**.

![Video selection in the Deepfake Shield detection workspace](assets/screenshots/select-video.png)

### 2. Review the result

The report shows the overall risk, model confidence, and classification summary.

![Deepfake Shield detection result](assets/screenshots/detection-result.png)

## How to use the app

1. Open the [live application](https://mj-20-4.github.io/Deepfake-detection-main/).
2. Select **Upload a video** or open the detection workspace.
3. Choose an MP4, MOV, AVI, or WebM video.
4. Select **Analyze now**.
5. Review the uploaded preview, model classification, confidence score, and report summary.

The backend is a CPU-based model and may take several seconds or longer to analyze a video, especially after an idle Hugging Face Space starts.

## Project structure

- `frontend/` - Static HTML, CSS, and JavaScript application.
- `backend/app.py` - Flask API for video preprocessing and deepfake inference.
- `backend/requirements-deploy.txt` - Deployment dependencies without CUDA packages.
- `Dockerfile` - CPU-only PyTorch backend container.
- `.github/workflows/pages.yml` - GitHub Pages deployment workflow.

## Running locally

Start the backend:

```bash
cd backend
python -m pip install -r requirements.txt
export HUGGINGFACE_TOKEN="your-read-token"
python app.py
```

Serve the frontend separately:

```bash
python -m http.server 4173 --directory frontend
```

Open `http://127.0.0.1:4173`. Local frontend requests are automatically directed to `http://127.0.0.1:5000`.

Keep `HUGGINGFACE_TOKEN` and `.env` files out of Git. Production secrets belong in the hosting platform's environment settings.

## Backend deployment

Deploy this repository as a Docker Hugging Face Space:

1. Create a Docker Space named `deepfake-shield-api`.
2. Add `HUGGINGFACE_TOKEN` as a secret.
3. Add `ALLOWED_ORIGINS=https://MJ-20-4.github.io` as a variable.
4. Push the repository to the Space with the Docker SDK.

The Docker service listens on port 7860 and exposes:

- `GET /health`
- `POST /analyze`
