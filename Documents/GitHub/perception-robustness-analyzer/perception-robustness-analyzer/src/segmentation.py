import cv2
import numpy as np
import torch

from PIL import Image
from torchvision.models.segmentation import (
    deeplabv3_resnet50,
    DeepLabV3_ResNet50_Weights,
)


class SemanticSegmenter:
    def __init__(self):
        """
        Load pretrained DeepLabV3-ResNet50.
        """

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        print(f"Using device: {self.device}")

        self.weights = DeepLabV3_ResNet50_Weights.DEFAULT

        self.model = deeplabv3_resnet50(
            weights=self.weights
        )

        self.model = self.model.to(self.device)
        self.model.eval()

        self.preprocess = self.weights.transforms()

        self.categories = self.weights.meta["categories"]

    def predict(self, image_bgr):
        """
        Run semantic segmentation.

        Returns a 2D mask where every pixel stores
        the predicted class ID.
        """

        original_height, original_width = image_bgr.shape[:2]

        image_rgb = cv2.cvtColor(
            image_bgr,
            cv2.COLOR_BGR2RGB
        )

        pil_image = Image.fromarray(image_rgb)

        input_tensor = self.preprocess(pil_image)
        input_batch = input_tensor.unsqueeze(0).to(self.device)

        with torch.no_grad():
            output = self.model(input_batch)["out"][0]

        mask = output.argmax(0)

        mask = (
            mask
            .cpu()
            .numpy()
            .astype(np.uint8)
        )

        # Resize mask back to original image size.
        mask = cv2.resize(
            mask,
            (original_width, original_height),
            interpolation=cv2.INTER_NEAREST
        )

        return mask

    def get_detected_classes(self, mask):
        """
        Return class names present in the prediction.
        """

        class_ids = np.unique(mask)

        classes = []

        for class_id in class_ids:

            if class_id < len(self.categories):
                classes.append(
                    self.categories[class_id]
                )

        return classes

    def create_overlay(self, image_bgr, mask):
        """
        Overlay semantic segmentation colors
        on top of the original image.
        """

        image_rgb = cv2.cvtColor(
            image_bgr,
            cv2.COLOR_BGR2RGB
        )

        # Reproducible colors for each class.
        rng = np.random.default_rng(42)

        colors = rng.integers(
            0,
            255,
            size=(len(self.categories), 3),
            dtype=np.uint8
        )

        # Keep background dark.
        colors[0] = [0, 0, 0]

        color_mask = colors[mask]

        overlay = (
            0.65 * image_rgb
            + 0.35 * color_mask
        ).astype(np.uint8)

        return overlay