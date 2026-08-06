import torch
import numpy as np
from segment_anything import sam_model_registry
from segment_anything.utils.onnx import SamOnnxModel
from onnxruntime.quantization import quantize_dynamic, QuantType

# === Load model
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

checkpoint = str(config.SAM_CHECKPOINT)
sam = sam_model_registry["vit_h"](checkpoint=checkpoint)
sam.to("cpu")

# === Prepare ONNX wrapper
onnx_model = SamOnnxModel(sam, return_single_mask=True)

# === Dummy inputs
image_embeddings = torch.randn(1, 256, 64, 64, dtype=torch.float32)
point_coords = torch.randn(1, 1, 2, dtype=torch.float32)
point_labels = torch.ones(1, 1, dtype=torch.int64)
mask_input = torch.randn(1, 1, 256, 256, dtype=torch.float32)
has_mask_input = torch.tensor([1.0], dtype=torch.float32)  # ✅ FIXED

orig_im_size = torch.tensor([1024, 1024], dtype=torch.int64)

# === Export
torch.onnx.export(
    onnx_model,
    (image_embeddings, point_coords, point_labels, mask_input, has_mask_input, orig_im_size),
    "sam_onnx_example.onnx",
    input_names=[
        "image_embeddings", "point_coords", "point_labels",
        "mask_input", "has_mask_input", "orig_im_size"
    ],
    output_names=["masks", "iou_predictions"],
    dynamic_axes={"image_embeddings": {0: "batch"}},
    opset_version=17,
)

# === Quantize ONNX
quantize_dynamic(
    model_input="sam_onnx_example.onnx",
    model_output="sam_onnx_quantized_example.onnx",
    per_channel=False,
    reduce_range=False,
    weight_type=QuantType.QUInt8,
)


print("✅ Export + quantization complete.")
