import os
import torch, torch.nn as nn, torch.nn.functional as F
from torchvision import transforms
from PIL import ImageOps

try:
    from pillow_heif import register_heif_opener

    register_heif_opener()
except ImportError:
    pass


FEAT_DIMS = {"dinov2_vits14": 384, "dinov2_vitb14": 768, "dinov2_vitl14": 1024}
MEAN, STD = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]
eval_tf = transforms.Compose(
    [
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(MEAN, STD),
    ]
)


class DinoAPI(nn.Module):
    def __init__(self, num_nodes, num_orients, backbone_name):
        super().__init__()
        self.backbone = torch.hub.load(
            "facebookresearch/dinov2:main", backbone_name, trust_repo=True
        )
        for p in self.backbone.parameters():
            p.requires_grad = False
        self.backbone.eval()
        feat_dim = FEAT_DIMS[backbone_name]
        self.trunk = nn.Sequential(
            nn.LayerNorm(feat_dim),
            nn.Linear(feat_dim, 768),
            nn.GELU(),
            nn.Dropout(0.2),
            nn.Linear(768, 512),
            nn.GELU(),
            nn.Dropout(0.2),
        )
        self.node_head = nn.Linear(512, num_nodes)
        self.orient_head = nn.Linear(512, num_orients)

    def forward(self, x):
        with torch.no_grad():
            feats = self.backbone(x)
        h = self.trunk(feats)
        return self.node_head(h), self.orient_head(h)


dev = "cuda" if torch.cuda.is_available() else "cpu"

ckpt_path = os.environ.get("MODEL_PATH", "enhanced.pt")
ckpt = torch.load(ckpt_path, map_location=dev, weights_only=True)
node_labels = ckpt["node_labels"]
orient_labels = ckpt["orient_labels"]

api_model = DinoAPI(len(node_labels), len(orient_labels), ckpt["backbone_name"]).to(dev)
api_model.trunk.load_state_dict(ckpt["trunk"])
api_model.node_head.load_state_dict(ckpt["node_head"])
api_model.orient_head.load_state_dict(ckpt["orient_head"])
api_model.eval()
print(f"Model loaded on {dev} (val acc: {ckpt['val_node_acc']:.3f})")


@torch.no_grad()
def predict_image(image):
    img = ImageOps.exif_transpose(image).convert("RGB")
    x = eval_tf(img).unsqueeze(0).to(dev)
    np_, op_ = api_model(x)
    np_ = F.softmax(np_, 1)[0].cpu()
    op_ = F.softmax(op_, 1)[0].cpu()
    return {
        "node": node_labels[int(np_.argmax())],
        "orientation": orient_labels[int(op_.argmax())],
        "confidence": round(float(np_.max()), 3),
    }
