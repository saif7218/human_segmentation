import torch
from transformers import AutoModelForImageSegmentation

def load_model(device="cpu"):
    model = AutoModelForImageSegmentation.from_pretrained("BritishWerewolf/U-2-Net-Human-Seg")
    model.to(device).eval()
    return model
