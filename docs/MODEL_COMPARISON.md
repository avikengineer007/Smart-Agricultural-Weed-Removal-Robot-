# Lightweight Model Comparison & Licence Check

| Model | Task | Params | Licence | Notes |
|---|---|---:|---|---|
| **TinyWeedSegNet (custom PyTorch)** | 4-class Semantic Seg | ~15K | **BSD-3-Clause** (repo) | Ultra-fast on RTX 5050 & Jetson; stem centroid directly from mask; zero AGPL risk. |
| **Torchvision DeepLabV3-MobileNetV3-Large** | Semantic Seg | ~11M | **BSD-3-Clause** | Strong pretrained backbone; easy export to ONNX/TensorRT. |
| **YOLOv8n-seg (Ultralytics)** | Instance Seg | ~3.4M | **AGPL-3.0** (or commercial) | Great accuracy, but AGPL-3.0 requires open-sourcing or paid licence for commercial use. |

**Decision**: Use **TinyWeedSegNet** / **DeepLabV3-MobileNetV3** (BSD-3-Clause) for permissive licensing and direct mask-centroid stem localization.
