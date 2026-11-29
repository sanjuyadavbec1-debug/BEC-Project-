
import streamlit as st
from PIL import Image
import io

from image_processing import (
    grayscale,
    blur,
    edge_detection,
    sharpening,
    brightness,
    contrast,
    rotation,
    resizing,
    inversion
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="PragyanAI Image Processing Studio",
    page_icon="",
    layout="wide"
)


# --------------------------------------------------
# APPLICATION HEADER
# --------------------------------------------------

st.title(" PragyanAI Image Processing Studio")
st.image("PragyanAI_Transperent.png")
st.markdown("""
Explore fundamental Digital Image Processing techniques
using Python, Pillow and Streamlit.

**Upload → Process → Preview → Download**
""")

st.divider()


# --------------------------------------------------
# SIDEBAR - IMAGE UPLOAD
# --------------------------------------------------

st.sidebar.header(" Image Processing Controls")

uploaded_file = st.sidebar.file_uploader(
    "Upload an Image",
    type=["jpg", "jpeg", "png", "bmp", "webp"]
)


# --------------------------------------------------
# PROCESSING OPERATION
# --------------------------------------------------

operation = st.sidebar.selectbox(
    "Select Image Processing Operation",
    [
        "Original",
        "Grayscale",
        "Blur",
        "Edge Detection",
        "Sharpening",
        "Brightness",
        "Contrast",
        "Rotation",
        "Resizing",
        "Inversion"
    ]
)


# --------------------------------------------------
# OPERATION PARAMETERS
# --------------------------------------------------

processed_image = None

intensity = 50
angle = 90
width = 500
height = 500

if operation == "Blur":

    intensity = st.sidebar.slider(
        "Blur Intensity",
        min_value=1,
        max_value=20,
        value=5
    )

elif operation == "Sharpening":

    intensity = st.sidebar.slider(
        "Sharpening Intensity",
        min_value=1.0,
        max_value=5.0,
        value=2.0,
        step=0.5
    )

elif operation == "Brightness":

    intensity = st.sidebar.slider(
        "Brightness",
        min_value=0.0,
        max_value=3.0,
        value=1.5,
        step=0.1
    )

elif operation == "Contrast":

    intensity = st.sidebar.slider(
        "Contrast",
        min_value=0.0,
        max_value=3.0,
        value=1.5,
        step=0.1
    )

elif operation == "Rotation":

    angle = st.sidebar.slider(
        "Rotation Angle",
        min_value=0,
        max_value=360,
        value=90,
        step=15
    )

elif operation == "Resizing":

    width = st.sidebar.number_input(
        "New Width",
        min_value=1,
        max_value=4000,
        value=500
    )

    height = st.sidebar.number_input(
        "New Height",
        min_value=1,
        max_value=4000,
        value=500
    )


# --------------------------------------------------
# IMAGE PROCESSING FUNCTION
# --------------------------------------------------

def apply_processing(image, operation):

    if operation == "Original":
        return image.copy()

    elif operation == "Grayscale":
        return grayscale(image)

    elif operation == "Blur":
        return blur(image, intensity)

    elif operation == "Edge Detection":
        return edge_detection(image)

    elif operation == "Sharpening":
        return sharpening(image, intensity)

    elif operation == "Brightness":
        return brightness(image, intensity)

    elif operation == "Contrast":
        return contrast(image, intensity)

    elif operation == "Rotation":
        return rotation(image, angle)

    elif operation == "Resizing":
        return resizing(image, int(width), int(height))

    elif operation == "Inversion":
        return inversion(image)

    return image.copy()


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

if uploaded_file is not None:

    try:

        original_image = Image.open(uploaded_file).convert("RGB")

        processed_image = apply_processing(
            original_image,
            operation
        )

        # ------------------------------------------
        # ORIGINAL AND PROCESSED IMAGE
        # ------------------------------------------

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("📷 Original Image")

            st.image(
                original_image,
                use_container_width=True
            )

        with col2:

            st.subheader(" Processed Image")

            st.image(
                processed_image,
                use_container_width=True
            )

        st.divider()

        # ------------------------------------------
        # IMAGE INFORMATION
        # ------------------------------------------

        st.subheader(" Image Information")

        info1, info2, info3, info4 = st.columns(4)

        info1.metric(
            "Original Width",
            f"{original_image.width} px"
        )

        info2.metric(
            "Original Height",
            f"{original_image.height} px"
        )

        info3.metric(
            "Processed Width",
            f"{processed_image.width} px"
        )

        info4.metric(
            "Processed Height",
            f"{processed_image.height} px"
        )

        st.write("Selected Operation:", operation)

        st.divider()

        # ------------------------------------------
        # DOWNLOAD PROCESSED IMAGE
        # ------------------------------------------

        output_buffer = io.BytesIO()

        processed_image.save(
            output_buffer,
            format="PNG"
        )

        st.download_button(
            label=" Download Processed Image",
            data=output_buffer.getvalue(),
            file_name="pragyanai_processed_image.png",
            mime="image/png",
            use_container_width=True
        )

    except Exception as e:

        st.error(f"Error processing image: {e}")

else:

    # ----------------------------------------------
    # WELCOME SCREEN
    # ----------------------------------------------

    st.info(
        "Please upload an image using the sidebar "
        "to start image processing."
    )

    st.subheader("Available Image Processing Operations")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        **1. Grayscale**

        Convert a colour image into grayscale.

        **2. Blur**

        Reduce image details using Gaussian Blur.

        **3. Edge Detection**

        Identify boundaries and edges.
        """)

    with col2:
        st.markdown("""
        **4. Sharpening**

        Enhance image details.

        **5. Brightness**

        Increase or decrease image brightness.

        **6. Contrast**

        Adjust differences between light and dark regions.
        """)

    with col3:
        st.markdown("""
        **7. Rotation**

        Rotate an image by a selected angle.

        **8. Resizing**

        Change image dimensions.

        **9. Inversion**

        Invert image colours.
        """)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    """
    <div style="text-align:center;">
        <p><b>PragyanAI</b> | Python & Computer Vision Lab</p>
        <p>Learn • Experiment • Build • Deploy</p>
    </div>
    """,
    unsafe_allow_html=True
)
