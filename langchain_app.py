# ---------- SETUP ----------
import os
import re
import json
import streamlit as st
from PIL import Image

# Google Gemini + LangChain
import google.generativeai as genai
from langchain.prompts import ChatPromptTemplate

# ✅ Configure your Gemini API key
API_KEY = "AIzaSyBBtqKidqyKxQZAR_kP2h-5XGVDhPkWuQE"
GOOGLE_API_KEY = "AIzaSyBBtqKidqyKxQZAR_kP2h-5XGVDhPkWuQE"
genai.configure(api_key=API_KEY)

# ✅ Initialize Gemini multimodal model
model = genai.GenerativeModel("gemini-2.0-flash")

# ---------- Helper: JSON Cleaner ----------
def clean_json(text: str):
    """Cleans markdown fences and safely parses JSON."""
    text = re.sub(r"^```json|```$", "", text.strip(), flags=re.MULTILINE)
    text = text.strip()
    try:
        return json.loads(text)
    except Exception as e:
        return {"error": f"JSON parse failed: {e}", "raw_output": text}


# ---------- LangChain Prompt ----------
invoice_prompt = ChatPromptTemplate.from_template("""
You are an intelligent document parser specialized in invoice understanding.

Analyze the uploaded invoice image and extract the following fields in JSON format:
{{
  "vendor_name": str,
  "invoice_number": str,
  "invoice_date": str,
  "due_date": str,
  "total_amount": str,
  "tax_amount": str,
  "currency": str,
  "items": [
      {{"description": str, "quantity": str, "unit_price": str, "total": str}}
  ]
}}

If a field is missing or unreadable, put "N/A".
Return JSON only (no extra text).
""")

# ---------- Streamlit UI ----------
st.set_page_config(page_title="AI Invoice Data Extractor", layout="centered")
st.title("📄 AI Invoice Data Extractor")
st.write("Upload an invoice image (photo, scan, or PDF snapshot) and extract structured data automatically!")

uploaded_image = st.file_uploader("📤 Upload invoice image", type=["jpg", "jpeg", "png"])
if st.button("🔍 Extract Data"):
    if uploaded_image:
        image = Image.open(uploaded_image)

        with st.spinner("Analyzing invoice using Gemini 2.0 flash..."):
            # 1️⃣ Build the prompt using LangChain
            final_prompt = invoice_prompt.format()

            # 2️⃣ Send text + image together to Gemini
            response = model.generate_content([final_prompt, image])

            # 3️⃣ Clean JSON output
            result = clean_json(response.text)

        # ---------- Display Results ----------
        st.subheader("📊 Extracted Invoice Data")
        st.json(result)
    else:
        st.warning("⚠️ Please upload an invoice image first.")
