# StataNav: Single-Image Indoor Navigation for MIT Stata Center

**[Try the live demo](https://rachelwu423--stata-navigation-web.us-east.modal.run/)**

Vision-based indoor navigation system that localizes a user from a single smartphone photo and provides turn-by-turn directions — no GPS, Bluetooth, or dedicated hardware required.

**82.2% node accuracy · 90.0% orientation accuracy · 34 nodes · 2 floors**

---

## Overview

The MIT Stata Center (Building 32) is notoriously difficult to navigate due to its irregular floor plans and repeated architectural geometry. StataNav addresses this by framing indoor localization as a multi-task classification problem: given a single photo, predict which of 34 waypoints the user is at and which cardinal direction they are facing. A weighted topological graph and Dijkstra's algorithm then compute the shortest path to the user's selected destination, and a direction resolver converts the path into human-readable turn-by-turn instructions.

---

## How it works

1. **Localization** — A frozen DINOv2 ViT-B/14 backbone extracts image features. A lightweight two-layer classification head predicts the user's current node (34-way) and cardinal orientation (4-way) jointly.
2. **Routing** — Dijkstra's algorithm runs on a hand-built topological graph of 34 nodes and 37 weighted edges spanning the ground floor and basement.
3. **Direction resolution** — The compass bearing of each edge is compared against the predicted orientation and mapped to one of 8 direction bins (e.g. "turn slightly right", "turn sharp left") to produce step-by-step instructions.

---

## Repository structure

```
├── Stata_Navigation.ipynb   # Main Colab notebook: training + inference + navigation
├── data/                    # Dataset directory (see Data section below)
│   ├── A/ ... Z/            # Ground floor nodes
│   └── AA/ ... HH/          # Basement nodes
│       └── n/ e/ s/ w/      # Orientation subdirectories
├── checkpoints/             # Saved model weights (best.pt)
└── README.md
```


---

## Dataset

1,352 labeled images collected across 34 waypoints on the ground floor and basement of MIT Stata Center. Each image is labeled with a `(node, orientation)` pair. Data was collected across five sessions to capture lighting and occupancy variation:

- Morning, no people
- Afternoon, no people
- Morning, with people
- Afternoon, with people
- Night, no people

Images are organized as `data/<NODE>/<orientation>/` where orientation is one of `n`, `e`, `s`, `w`. Original HEIC files were converted to JPEG at quality 92.

---

## Model

| Configuration | Node Acc. | Orientation Acc. |
|---|---|---|
| Baseline (ViT-S/14, standard CE loss) | 74.4% | 79.6% |
| + Distance-weighted loss | 80.0% | 79.3% |
| + Larger backbone, deeper trunk, stronger augmentation | **82.2%** | **90.0%** |

The final model uses:
- **Backbone**: frozen DINOv2 ViT-B/14 (768-dim CLS token)
- **Trunk**: LayerNorm → Linear(768→768) → GELU → Dropout(0.2) → Linear(768→512) → GELU → Dropout(0.2)
- **Heads**: 34-way node classifier, 4-way orientation classifier
- **Loss**: combined distance-weighted cross-entropy — `L = 1.0 · L_CE + 0.5 · L_dist`

---

## Web interface

The full pipeline is served via a React frontend and Flask API backend. The user selects one of 22 named destinations, uploads a photo, and receives step-by-step directions with landmark references and stair indicators for cross-floor routes.

---

## Acknowledgements

Built for MIT 6.s058 Introduction to Computer Vision. Uses [DINOv2](https://github.com/facebookresearch/dinov2) by Meta AI Research.
