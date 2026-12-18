"""Build the frontend before running modal deploy modal_app.py."""

import modal

app = modal.App("stata-navigation")
image = (
    modal.Image.debian_slim(python_version="3.12")
    .env({"OMP_NUM_THREADS": "2", "MODEL_PATH": "/root/enhanced.pt"})
    .pip_install(
        "torch==2.8.0",
        "torchvision==0.23.0",
        index_url="https://download.pytorch.org/whl/cpu",
    )
    .pip_install("Flask", "pillow-heif", "requests")
    .run_commands(
        "python -c \"import torch; torch.hub.load('facebookresearch/dinov2:main',"
        " 'dinov2_vitb14', trust_repo=True)\""
    )
    .add_local_file("enhanced.pt", "/root/enhanced.pt")
    .add_local_file("model.py", "/root/model.py")
    .add_local_file("routing.py", "/root/routing.py")
    .add_local_file("destinations.json", "/root/destinations.json")
    .add_local_file("server.py", "/root/server.py")
    .add_local_dir("dist", "/root/dist")
)


@app.function(
    image=image,
    cpu=2,
    memory=4096,
    min_containers=0,
    max_containers=1,
    scaledown_window=60,
)
@modal.wsgi_app()
def web():
    from server import production

    return production()
