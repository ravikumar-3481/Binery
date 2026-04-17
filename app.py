import streamlit as st
import io
from PIL import Image

# -----------------------------------------------------------------------------
# Configuration and Styling
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Binary Image Converter",
    page_icon="🔄",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS to force-hide the sidebar and toggle button to fulfill the "no sidebar" requirement
# Also adding some modern styling for buttons and general layout.
custom_css = """
<style>
    /* Hide the sidebar and the collapse control completely */
    [data-testid="collapsedControl"] { display: none !important; }
    [data-testid="stSidebar"] { display: none !important; }
    
    /* Center text slightly */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
    }
    
    /* Custom tab text styling */
    button[data-baseweb="tab"] {
        font-size: 1.1rem !important;
        font-weight: 600 !important;
    }
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# Core Conversion Functions
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def image_to_binary_string(image_bytes):
    """Converts raw image bytes into a string of 0s and 1s."""
    return ''.join(format(byte, '08b') for byte in image_bytes)

@st.cache_data(show_spinner=False)
def binary_string_to_bytes(binary_str):
    """Converts a string of 0s and 1s back into raw bytes."""
    # Strip any whitespace/newlines that might have been introduced
    binary_str = binary_str.replace('\n', '').replace(' ', '')
    # Process the binary string in chunks of 8 bits
    return bytearray(int(binary_str[i:i+8], 2) for i in range(0, len(binary_str), 8))

# -----------------------------------------------------------------------------
# Main UI Application
# -----------------------------------------------------------------------------
st.title("🔄 Image & Binary Converter")
st.markdown("Convert your images to raw binary code (0s and 1s), and reconstruct images from binary text files. Fast, local, and secure.")

# Create tabs for the two main functionalities
tab1, tab2 = st.tabs(["🖼️ Image to Binary", "🔢 Binary to Image"])

# ==========================================
# TAB 1: Image -> Binary Code
# ==========================================
with tab1:
    st.subheader("Convert Image to Binary Code")
    
    uploaded_image = st.file_uploader("Select an Image", type=["png", "jpg", "jpeg", "webp", "gif", "bmp"])
    
    if uploaded_image is not None:
        # Display the uploaded image
        image = Image.open(uploaded_image)
        st.image(image, caption=f"Uploaded Image ({uploaded_image.name})", use_container_width=True)
        
        # State to track conversion
        if 'binary_data' not in st.session_state:
            st.session_state.binary_data = None
            st.session_state.binary_preview = None
            
        if st.button("🚀 Convert to Binary Code", type="primary", use_container_width=True):
            with st.spinner("Converting bytes to binary code..."):
                # Read raw bytes from the file buffer
                raw_bytes = uploaded_image.getvalue()
                
                # Convert to string of 0s and 1s
                binary_text = image_to_binary_string(raw_bytes)
                
                # Save to session state so it doesn't disappear on re-render
                st.session_state.binary_data = binary_text
                st.session_state.binary_preview = binary_text[:500] + "..." # Preview first 500 chars
                
                st.success("Conversion Successful!")
                
        # If conversion is done, show preview and download button
        if st.session_state.get('binary_data') is not None:
            st.markdown("### Binary Code Preview")
            st.code(st.session_state.binary_preview, language="text")
            
            # Download Button
            file_name = uploaded_image.name.split('.')[0] + "_binary.txt"
            st.download_button(
                label="⬇️ Download Binary File (.txt)",
                data=st.session_state.binary_data,
                file_name=file_name,
                mime="text/plain",
                use_container_width=True
            )

# ==========================================
# TAB 2: Binary Code -> Image
# ==========================================
with tab2:
    st.subheader("Reconstruct Image from Binary Code")
    st.markdown("Upload a `.txt` file containing purely 0s and 1s generated from this app.")
    
    uploaded_txt = st.file_uploader("Select Binary Text File", type=["txt"])
    
    if uploaded_txt is not None:
        if st.button("🖼️ Convert back to Image", type="primary", use_container_width=True):
            with st.spinner("Decoding binary strings to image bytes..."):
                try:
                    # Read the text file
                    binary_str = uploaded_txt.getvalue().decode("utf-8")
                    
                    # Convert string of '0' and '1' back to raw bytes
                    image_bytes = binary_string_to_bytes(binary_str)
                    
                    # Try to open the bytes as an image using PIL
                    img_buffer = io.BytesIO(image_bytes)
                    recovered_image = Image.open(img_buffer)
                    
                    st.success("Image successfully reconstructed!")
                    st.image(recovered_image, caption="Recovered Image", use_container_width=True)
                    
                except ValueError:
                    st.error("Error: The uploaded file contains invalid characters. Ensure it only contains 0s and 1s.")
                except Exception as e:
                    st.error(f"Error reconstructing the image. The binary data might be corrupted or incomplete. Details: {e}")
