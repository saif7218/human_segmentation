import os
import numpy as np
from PIL import Image
from rembg import remove
from logger import logger
from exceptions import HumanSegError

class SinglePrediction:
    def __init__(self):
        # rembg loads the model lazily on first call
        pass

    def predict(self, img_path):
        try:
            # Open input image
            input_image = Image.open(img_path).convert("RGB")
            
            # Remove background (returns RGBA with alpha channel as mask)
            output_image = remove(input_image)
            
            # Extract alpha channel as binary mask (0 or 255)
            mask = np.array(output_image)[:, :, 3]  # alpha channel
            mask = (mask > 128).astype(np.uint8) * 255
            
            # Save mask
            base = os.path.basename(img_path)
            name, _ = os.path.splitext(base)
            out_dir = os.path.join("static", "results")
            os.makedirs(out_dir, exist_ok=True)
            out_path = os.path.join(out_dir, name + ".png")
            Image.fromarray(mask).save(out_path)
            
            logger.info("Saved mask to " + out_path)
            return out_path
        except Exception as e:
            logger.error("Prediction failed: " + str(e), exc_info=True)
            raise HumanSegError("Failed to generate mask")
