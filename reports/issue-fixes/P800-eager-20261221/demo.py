import os
import torch
from sentence_transformers import SentenceTransformer

assert torch.cuda.is_available() and torch.cuda.device_count() == 1
model = SentenceTransformer(os.environ["P800_MODEL_PATH"], device="cuda:0")
model.eval().half()
with torch.no_grad():
    vec = model.encode(["FlagTree on P800", "Offline inference"], convert_to_tensor=True)
torch.cuda.synchronize()
assert vec.device.type == "cuda" and tuple(vec.shape) == (2, 384) and torch.isfinite(vec.cpu()).all()
print("SCRIPT OK", vec.shape, vec.dtype, vec.device)
