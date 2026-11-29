
from PIL import Image, ImageFilter, ImageEnhance, ImageOps


# --------------------------------------------------
# 1. GRAYSCALE CONVERSION
# --------------------------------------------------

def grayscale(image):
    """
    Convert a colour image into grayscale.

    Input:
        image: PIL Image

    Output:
        Grayscale image converted to RGB format.
    """

    return ImageOps.grayscale(image).convert("RGB")


# --------------------------------------------------
# 2. GAUSSIAN BLUR
# --------------------------------------------------

def blur(image, intensity=5):
    """
    Apply Gaussian Blur to an image.

    Input:
        image: PIL Image
        intensity: Blur radius (1-20)

    Output:
        Blurred image.
    """

    return image.filter(
        ImageFilter.GaussianBlur(radius=intensity)
    )


# --------------------------------------------------
# 3. EDGE DETECTION
# --------------------------------------------------

def edge_detection(image):
    """
    Detect edges in an image using Pillow.

    Input:
        image: PIL Image

    Output:
        Image containing detected edges.
    """

    return image.filter(
        ImageFilter.FIND_EDGES
    )


# --------------------------------------------------
# 4. IMAGE SHARPENING
# --------------------------------------------------

def sharpening(image, intensity=2.0):
    """
    Enhance image sharpness.

    Input:
        image: PIL Image
        intensity: Sharpness enhancement factor

        0 = Blurred
        1 = Original
        Greater than 1 = Sharper

    Output:
        Sharpened image.
    """

    enhancer = ImageEnhance.Sharpness(image)

    return enhancer.enhance(intensity)


# --------------------------------------------------
# 5. BRIGHTNESS ADJUSTMENT
# --------------------------------------------------

def brightness(image, intensity=1.5):
    """
    Adjust image brightness.

    Input:
        image: PIL Image
        intensity: Brightness factor

        0 = Black
        1 = Original
        Greater than 1 = Brighter

    Output:
        Brightness-adjusted image.
    """

    enhancer = ImageEnhance.Brightness(image)

    return enhancer.enhance(intensity)


# --------------------------------------------------
# 6. CONTRAST ADJUSTMENT
# --------------------------------------------------

def contrast(image, intensity=1.5):
    """
    Adjust image contrast.

    Input:
        image: PIL Image
        intensity: Contrast factor

        0 = Solid grey image
        1 = Original
        Greater than 1 = Higher contrast

    Output:
        Contrast-adjusted image.
    """

    enhancer = ImageEnhance.Contrast(image)

    return enhancer.enhance(intensity)


# --------------------------------------------------
# 7. IMAGE ROTATION
# --------------------------------------------------

def rotation(image, angle=90):
    """
    Rotate an image by a specified angle.

    Input:
        image: PIL Image
        angle: Rotation angle in degrees

    Output:
        Rotated image.

    expand=True prevents clipping of the rotated image.
    """

    return image.rotate(
        angle,
        expand=True
    )


# --------------------------------------------------
# 8. IMAGE RESIZING
# --------------------------------------------------

def resizing(image, width=500, height=500):
    """
    Resize an image to specified dimensions.

    Input:
        image: PIL Image
        width: New image width
        height: New image height

    Output:
        Resized image.
    """

    return image.resize(
        (width, height),
        Image.Resampling.LANCZOS
    )


# --------------------------------------------------
# 9. IMAGE COLOUR INVERSION
# --------------------------------------------------

def inversion(image):
    """
    Invert image colours.

    Input:
        image: PIL Image

    Output:
        Image with inverted RGB colours.
    """

    rgb_image = image.convert("RGB")

    return ImageOps.invert(rgb_image)


# --------------------------------------------------
# END OF IMAGE PROCESSING MODULE
# --------------------------------------------------
