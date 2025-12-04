# ---------- SETUP ----------
import os
import re
import json
import streamlit as st
from PIL import Image
import google.generativeai as genai

#  Set the API key
API_KEY = "AIzaSyBBtqKidqyKxQZAR_kP2h-5XGVDhPkWuQE"
# os.environ["GOOGLE_API_KEY"] = API_KEY
genai.configure(api_key=API_KEY)

#  Initialize Gemini 2.0 flash (multimodal)
model = genai.GenerativeModel("gemini-2.0-flash")

# ---------- Helper ----------
def clean_json(text: str):
    text = re.sub(r"^```json|```$", "", text.strip(), flags=re.MULTILINE)
    text = text.strip()
    try:
        return json.loads(text)
    except Exception as e:
        return {"error": f"JSON parse failed: {e}", "raw_output": text}


# ---------- UI ----------
st.set_page_config(page_title="AI Product Review Analyzer", layout="centered")
st.title(" AI Product Review Analyzer")
st.write("Upload a product image and enter your review below:")

uploaded_image = st.file_uploader("📸 Upload product image", type=["jpg", "jpeg", "png"])
user_review = st.text_area("📝 Write your review here")

if st.button(" Analyze"):
    if uploaded_image and user_review:
        image = Image.open(uploaded_image)

        with st.spinner("Analyzing with gemini-2.0-flash..."):
            prompt = (
                "You are an expert product analyst. "
                "Analyze the uploaded image and the given text review together. "
                "Return JSON with the following fields:\n"
                "{\n"
                '  "product_category": str,\n'
                '  "sentiment": "Positive | Neutral | Negative",\n'
                '  "summary": str,\n'
                '  "recommendations": [list of short improvement ideas]\n'
                "}\n\n"
                f"Review: {user_review}"
            )

            #  Multimodal input: [text, image]
            response = model.generate_content([prompt, image])

            result = clean_json(response.text)

        st.subheader(" gemini-2.0-flash Analysis")
        st.json(result)
    else:
        st.warning("Please upload an image and enter a review to continue.")
