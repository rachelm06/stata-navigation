FROM node:22-bookworm-slim AS ui
WORKDIR /ui
COPY package*.json ./
RUN npm ci
COPY index.html vite.config.js destinations.json ./
COPY src src
COPY public public
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OMP_NUM_THREADS=2 PORT=8080 MODEL_PATH=/models/enhanced.pt TORCH_HOME=/app/torch-cache
RUN pip install --no-cache-dir torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir Flask gunicorn pillow-heif requests && \
    useradd -m navigator && mkdir /app/torch-cache && chown navigator /app/torch-cache
USER navigator
RUN python -c "import torch; torch.hub.load('facebookresearch/dinov2:main', 'dinov2_vitb14', trust_repo=True)"
COPY --from=ui /ui/dist dist
COPY server.py model.py routing.py destinations.json ./
CMD ["sh","-c","exec gunicorn --bind 0.0.0.0:$PORT --workers 1 --timeout 120 'server:production()'"]
