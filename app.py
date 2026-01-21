import streamlit as st
import cv2
import numpy as np

from modules.image_processing import preprocess_image
from modules.ocr_engine import extract_text
from modules.text_extractor import extract_details
from modules.google_sheets import insert_data

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Visiting Card OCR System",
    page_icon="📇",
    layout="centered"
)

# ---------------- HEADER UI ----------------
st.markdown(
    """
    <h1 style='text-align:center;'>📇 Visiting Card OCR System</h1>
    <p style='text-align:center; color:gray;'>
    Automatic extraction of visiting card details using OCR & AI
    </p>
    """,
    unsafe_allow_html=True
)

st.divider()

# ---------------- UPLOAD SECTION ----------------
st.subheader("📤 Upload Visiting Card")

front_image = st.file_uploader(
    "Front side of visiting card (Required)",
    type=["jpg", "jpeg", "png"]
)

back_image = st.file_uploader(
    "Back side of visiting card (Optional)",
    type=["jpg", "jpeg", "png"]
)

st.divider()

# ---------------- PROCESS BUTTON ----------------
if st.button("🚀 Process Visiting Card", use_container_width=True):

    if front_image is None:
        st.error("❌ Front image is mandatory")
    else:
        with st.spinner("🔍 Processing card… Please wait"):
            ocr_results = []

            # ---------- FRONT IMAGE ----------
            front_bytes = np.frombuffer(front_image.read(), np.uint8)
            front_img = cv2.imdecode(front_bytes, cv2.IMREAD_COLOR)
            front_img = preprocess_image(front_img)

            ocr_results.extend(extract_text(front_img))

            # ---------- BACK IMAGE (OPTIONAL) ----------
            if back_image:
                back_bytes = np.frombuffer(back_image.read(), np.uint8)
                back_img = cv2.imdecode(back_bytes, cv2.IMREAD_COLOR)
                back_img = preprocess_image(back_img)

                ocr_results.extend(extract_text(back_img))

            # ---------- AUTO EXTRACTION ----------
            details = extract_details(ocr_results)

        # ---------------- OUTPUT UI ----------------
        st.success("✅ Extraction completed")

        st.subheader("📌 Extracted Details")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("👤 Name", details.get("name", ""))
            st.metric("🏢 Company", details.get("company", ""))

        with col2:
            st.metric("📞 Phone", details.get("phone", ""))
            st.metric("📧 Email", details.get("email", ""))

        st.text_area(
            "📍 Address",
            value=details.get("address", ""),
            height=80,
            disabled=True
        )

        st.divider()

        # ---------------- SAVE ----------------
        insert_data(details)

        st.success("☁️ Data automatically stored in Google Sheet")

        st.balloons()
