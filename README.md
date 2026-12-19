# Deepfake Detection

Static frontend and Dockerized Flask/PyTorch backend.

## Backend

Deploy this repository as a Docker Hugging Face Space. Set these Space settings:

- Secret: `HUGGINGFACE_TOKEN`
- Variable: `ALLOWED_ORIGINS=https://MJ-20-4.github.io`

The Docker service listens on port 7860 and exposes `/health` and `/analyze`.

## Frontend

The GitHub Pages workflow publishes `frontend/` to the `MJ-20-4.github.io/Deepfake-detection-main/` site.

The frontend is configured for `MJ-20-04/deepfake-shield-api` at `https://MJ-20-04-deepfake-shield-api.hf.space`.
