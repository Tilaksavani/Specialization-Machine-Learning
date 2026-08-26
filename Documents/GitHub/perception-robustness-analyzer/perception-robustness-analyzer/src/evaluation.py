import numpy as np


def pixel_agreement(reference_mask, test_mask):
    """
    Percentage of pixels whose predicted class
    remains unchanged.
    """

    if reference_mask.shape != test_mask.shape:
        raise ValueError("Masks must have the same dimensions.")

    agreement = np.mean(reference_mask == test_mask)

    return float(agreement * 100)


def class_iou(reference_mask, test_mask, class_id):
    """
    Calculate Intersection over Union for one class.
    """

    reference = reference_mask == class_id
    test = test_mask == class_id

    intersection = np.logical_and(
        reference,
        test
    ).sum()

    union = np.logical_or(
        reference,
        test
    ).sum()

    if union == 0:
        return None

    return intersection / union


def mean_iou(reference_mask, test_mask):
    """
    Calculate mean IoU across semantic classes
    appearing in either mask.

    Background class 0 is excluded.
    """

    class_ids = np.union1d(
        np.unique(reference_mask),
        np.unique(test_mask)
    )

    ious = []

    for class_id in class_ids:

        # Ignore background
        if class_id == 0:
            continue

        iou = class_iou(
            reference_mask,
            test_mask,
            class_id
        )

        if iou is not None:
            ious.append(iou)

    if not ious:
        return 0.0

    return float(np.mean(ious) * 100)