import cv2
import matplotlib.pyplot as plt
from pathlib import Path

from src.segmentation import SemanticSegmenter
from src.corruptions import motion_blur_image


DATA_DIR = Path("data/images")
RESULTS_DIR = Path("results")

RESULTS_DIR.mkdir(exist_ok=True)


# ---------------------------------------------------
# Load model
# ---------------------------------------------------

segmenter = SemanticSegmenter()


# ---------------------------------------------------
# Load street2
# ---------------------------------------------------

image = cv2.imread(
    str(DATA_DIR / "street2.jpg")
)

if image is None:
    raise FileNotFoundError(
        "Could not load street2.jpg"
    )


# ---------------------------------------------------
# Original prediction
# ---------------------------------------------------

original_mask = segmenter.predict(image)

original_overlay = segmenter.create_overlay(
    image,
    original_mask
)


# ---------------------------------------------------
# Motion-blurred prediction
# ---------------------------------------------------

blurred = motion_blur_image(image)

blurred_mask = segmenter.predict(
    blurred
)

blurred_overlay = segmenter.create_overlay(
    blurred,
    blurred_mask
)


# ---------------------------------------------------
# Convert images for Matplotlib
# ---------------------------------------------------

original_rgb = cv2.cvtColor(
    image,
    cv2.COLOR_BGR2RGB
)

blurred_rgb = cv2.cvtColor(
    blurred,
    cv2.COLOR_BGR2RGB
)


# ---------------------------------------------------
# Plot
# ---------------------------------------------------

fig, axes = plt.subplots(
    2,
    2,
    figsize=(14, 9)
)


axes[0, 0].imshow(original_rgb)
axes[0, 0].set_title("Original Image")
axes[0, 0].axis("off")


axes[0, 1].imshow(original_overlay)
axes[0, 1].set_title(
    "Original Segmentation"
)
axes[0, 1].axis("off")


axes[1, 0].imshow(blurred_rgb)
axes[1, 0].set_title(
    "Motion-Blurred Image"
)
axes[1, 0].axis("off")


axes[1, 1].imshow(blurred_overlay)
axes[1, 1].set_title(
    "Segmentation Under Motion Blur"
)
axes[1, 1].axis("off")


plt.suptitle(
    "Perception Failure Under Motion Blur",
    fontsize=16
)

plt.tight_layout()


output_path = (
    RESULTS_DIR /
    "motion_blur_failure_demo.png"
)

plt.savefig(
    output_path,
    dpi=200,
    bbox_inches="tight"
)

print(
    f"Saved failure demo to: {output_path}"
)

plt.show()