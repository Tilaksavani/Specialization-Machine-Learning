import cv2
import numpy as np


def darken_image(image_bgr, alpha=0.20):
    """
    Simulate severe low-light conditions.
    """
    dark = np.clip(
        image_bgr.astype(np.float32) * alpha,
        0,
        255
    ).astype(np.uint8)

    return dark


def blur_image(image_bgr, kernel_size=31):
    """
    Simulate severe defocus / image blur.
    """
    blurred = cv2.GaussianBlur(
        image_bgr,
        (kernel_size, kernel_size),
        0
    )

    return blurred


def low_contrast_image(image_bgr, alpha=0.30):
    """
    Reduce contrast by moving pixel intensities
    toward the global image mean.
    """

    image_float = image_bgr.astype(np.float32)

    mean_value = np.mean(
        image_float,
        axis=(0, 1),
        keepdims=True
    )

    low_contrast = (
        mean_value
        + alpha * (image_float - mean_value)
    )

    low_contrast = np.clip(
        low_contrast,
        0,
        255
    ).astype(np.uint8)

    return low_contrast

def motion_blur_image(image_bgr, kernel_size=25):
    """
    Simulate horizontal motion blur.
    """

    kernel = np.zeros(
        (kernel_size, kernel_size),
        dtype=np.float32
    )

    kernel[kernel_size // 2, :] = 1.0

    kernel /= kernel_size

    blurred = cv2.filter2D(
        image_bgr,
        -1,
        kernel
    )

    return blurred