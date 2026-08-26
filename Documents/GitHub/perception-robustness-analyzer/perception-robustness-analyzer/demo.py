import cv2
import matplotlib.pyplot as plt
import csv

from src.evaluation import (
    pixel_agreement,
    mean_iou,
)

from src.corruptions import (
    darken_image,
    blur_image,
    low_contrast_image,
    motion_blur_image,
)

from pathlib import Path

from src.segmentation import SemanticSegmenter


DATA_DIR = Path("data/images")
RESULTS_DIR = Path("results")

RESULTS_DIR.mkdir(exist_ok=True)


image_files = [
    "street1.jpg",
    "street2.jpg",
    "street3.jpg",
]


print("Loading segmentation model...")

segmenter = SemanticSegmenter()

experiment_results = []

for filename in image_files:

    print("\n" + "=" * 50)
    print(f"Processing: {filename}")

    image_path = DATA_DIR / filename

    image = cv2.imread(str(image_path))

    if image is None:
        print(f"ERROR: Could not load {image_path}")
        continue


    # Run semantic segmentation.
    mask = segmenter.predict(image)

    # Determine detected classes.
    classes = segmenter.get_detected_classes(mask)

    print("Detected classes:")

    for class_name in classes:
        print(f" - {class_name}")


    # Create visualization overlay.
    overlay = segmenter.create_overlay(
        image,
        mask
    )

    original_rgb = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )


    # Show original + segmentation.
    fig, axes = plt.subplots(
        1,
        2,
        figsize=(14, 6)
    )

    axes[0].imshow(original_rgb)
    axes[0].set_title("Original Image")
    axes[0].axis("off")

    axes[1].imshow(overlay)
    axes[1].set_title("Semantic Segmentation")
    axes[1].axis("off")

    plt.tight_layout()


    output_name = (
        RESULTS_DIR /
        f"{Path(filename).stem}_baseline.png"
    )

    plt.savefig(
        output_name,
        dpi=150,
        bbox_inches="tight"
    )

    print(f"Saved: {output_name}")

    # -------------------------------------------------
    # Create corrupted variants
    # -------------------------------------------------
    dark_image = darken_image(image)
    blur_img = blur_image(image)
    low_contrast_img = low_contrast_image(image)
    motion_blur_img = motion_blur_image(image)

    corruption_dict = {
        "dark": dark_image,
        "blur": blur_img,
        "low_contrast": low_contrast_img,
        "motion_blur": motion_blur_img,
    }

    print("\nRobustness evaluation:")

    for corruption_name, corrupted_image in corruption_dict.items():

        print(
            f"  Testing {corruption_name}..."
        )

        # Run semantic segmentation
        corrupted_mask = segmenter.predict(
            corrupted_image
        )

        # Compare with original prediction
        agreement = pixel_agreement(
            mask,
            corrupted_mask
        )

        miou = mean_iou(
            mask,
            corrupted_mask
        )

        corrupted_classes = (
            segmenter.get_detected_classes(
                corrupted_mask
            )
        )

        print(
            f"    Pixel agreement: {agreement:.2f}%"
        )

        print(
            f"    Mean IoU: {miou:.2f}%"
        )

        print(
            f"    Classes: {', '.join(corrupted_classes)}"
        )

        experiment_results.append({
            "image": filename,
            "condition": corruption_name,
            "pixel_agreement": agreement,
            "mean_iou": miou,
            "classes": ", ".join(
                corrupted_classes
            ),
        })

    # Save corrupted images
    for corruption_name, corrupted_image in corruption_dict.items():

        corrupted_output_path = (
            RESULTS_DIR /
            f"{Path(filename).stem}_{corruption_name}.jpg"
        )

        cv2.imwrite(
            str(corrupted_output_path),
            corrupted_image
        )

        print(f"Saved corrupted image: {corrupted_output_path}")


    # Show corrupted variants
    fig2, axes2 = plt.subplots(
        1,
        5,
        figsize=(22, 5)
    )

    axes2[0].imshow(original_rgb)
    axes2[0].set_title("Original")
    axes2[0].axis("off")

    axes2[1].imshow(
        cv2.cvtColor(dark_image, cv2.COLOR_BGR2RGB)
    )
    axes2[1].set_title("Dark")
    axes2[1].axis("off")

    axes2[2].imshow(
        cv2.cvtColor(blur_img, cv2.COLOR_BGR2RGB)
    )
    axes2[2].set_title("Blur")
    axes2[2].axis("off")

    axes2[3].imshow(
        cv2.cvtColor(low_contrast_img, cv2.COLOR_BGR2RGB)
    )
    axes2[3].set_title("Low Contrast")
    axes2[3].axis("off")

    axes2[4].imshow(
        cv2.cvtColor(
            motion_blur_img,
            cv2.COLOR_BGR2RGB
        )
    )

    axes2[4].set_title("Motion Blur")
    axes2[4].axis("off")

    plt.tight_layout()

    corrupted_grid_path = (
        RESULTS_DIR /
        f"{Path(filename).stem}_corruptions.png"
    )

    plt.savefig(
        corrupted_grid_path,
        dpi=150,
        bbox_inches="tight"
    )

    print(f"Saved corruption grid: {corrupted_grid_path}")

    plt.show()


print("\nBaseline segmentation complete.")

csv_path = RESULTS_DIR / "robustness_results.csv"

with open(
    csv_path,
    "w",
    newline="",
    encoding="utf-8"
) as csvfile:

    fieldnames = [
        "image",
        "condition",
        "pixel_agreement",
        "mean_iou",
        "classes",
    ]

    writer = csv.DictWriter(
        csvfile,
        fieldnames=fieldnames
    )

    writer.writeheader()

    for result in experiment_results:
        writer.writerow(result)


print("\n" + "=" * 50)
print("Robustness experiment complete.")
print(f"Results saved to: {csv_path}")