import streamlit as st
import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from .env file
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# Configure Gemini API with the loaded key
genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.0-flash")

# Streamlit UI
st.title("AI Text Summarizer")

# --- User Input: Text box ---
user_text = st.text_area("Write your text here...")

# --- File Upload: .txt files only ---
uploaded_file = st.file_uploader("Or upload a .txt file", type=["txt"])
if uploaded_file:
    # If file is uploaded, read and decode its content
    user_text = uploaded_file.read().decode("utf-8")

# --- AI Summary Generation ---
if user_text:
    # Prompt for the AI model
    prompt = f"""
    Summarize the following text in 3-4 lines.
    - Be clear and concise.
    - Rephrase ideas using new wording (avoid copying).
    - Keep meaning accurate and easy to understand.

    Text:
    {user_text}
    """

    # Try generating summary using Gemini API
    try:
        response = model.generate_content(prompt)
        summary_text = response.text if hasattr(response, "text") else " No summary returned by model."
    except Exception as e:
        summary_text = f" Error generating summary: {str(e)}"

    # Display original and summarized text
    with st.container():
        st.subheader("Original Text")
        st.write(user_text)

        st.subheader("AI Summary")
        st.write(summary_text)
