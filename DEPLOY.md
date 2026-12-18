# Hosting StataNav

## Deploy to Modal

The live demo uses Modal. Place the trusted trained checkpoint at
`enhanced.pt` in the project root. Git ignores this file. The deployment
uploads it to Modal alongside the Python backend and the built frontend.

```sh
npm ci
npm run build
python3 -m venv .venv
.venv/bin/pip install modal==1.7.1
.venv/bin/modal setup
.venv/bin/modal deploy modal_app.py
```

Sign in once per machine. Check your workspace spending limit before
deploying. For subsequent releases, rebuild the frontend and rerun the
deploy command. Open the URL printed by Modal and check `/health`.

## Self-host with Docker

The Docker image serves the React build and Flask API on one origin. It loads
the trained model at startup. No Colab session or ngrok tunnel is required.
The standalone Stata-Demo.html is an older simulation and is excluded.

## Start the service

Use a Linux Docker host with a persistent disk. Start with 2 CPU cores and
4 GB RAM and measure latency and memory with actual phone photos before launch.
The single worker handles one prediction at a time.

Copy the trusted checkpoint from Google Drive
(`Stata_Navigation/stata_checkpoints/enhanced.pt`) to the project folder
on the host. Keep it out of Git and make sure the container user can read it.
Run from the project folder on the host.

```sh
test -s enhanced.pt &&
docker build -t statanav . &&
docker run -d --name statanav --restart unless-stopped \
  --mount type=bind,src="$PWD/enhanced.pt",dst=/models/enhanced.pt,readonly \
  -p 127.0.0.1:8080:8080 statanav
docker logs statanav
curl --fail http://127.0.0.1:8080/health
```

The image downloads the DINOv2 ViT-B/14 backbone during build. A checkpoint
using a different backbone requires network access on first start.
For a managed container host, mount the checkpoint at the same path or set
MODEL_PATH to the host's private file location. Use the assigned PORT and
configure a minimum of one running instance with a health check at /health.

## Before sharing

Use the host's HTTPS endpoint or an HTTPS reverse proxy to the loopback
port. Set upload limits and rate limits at the proxy. Avoid logging photo
bodies. Flask parses uploads using temporary storage and the app does not
save photos after the request. Verify the host's own retention settings.

Test a known Stata photo with a known starting point and orientation.

```sh
curl --fail -F photo=@stata.jpg -F destination=GG http://127.0.0.1:8080/api/navigate
```

Check the route against the building and confirm the destination is
Basement Women's Restroom. Test from a phone over HTTPS with Colab closed.
The model estimates location and can be wrong. The graph includes stairs.

## Development checks

Run `npm ci`, `npm run lint` and `npm run build`. In a Python environment
with Flask and Pillow installed, run `python -m unittest`. Tests inject
a fixed location and exercise real routing without loading the checkpoint.
For live development, run the container with host port 5000 instead of
8080 and use `npm run dev`. Vite forwards /api to port 5000.
