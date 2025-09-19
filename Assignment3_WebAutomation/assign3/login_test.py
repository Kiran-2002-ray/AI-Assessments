import os
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright
import google.generativeai as genai

# --- Load environment variables ---
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# --- AI validation using Gemini ---
def ai_validate(page_text):
    prompt = f"""Check if this login was successful based on the text below.
Reply only with PASS if login succeeded or FAIL if not.

Text:
{page_text}"""
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    return response.text.strip()

# --- Fallback validation ---
def simple_validate(page_text):
    return "PASS" if "Welcome to the Secure Area" in page_text else "FAIL"

# --- Run multiple test cases in one browser session ---
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    tests = [
        ("PASS", "tomsmith", "SuperSecretPassword!"),  # valid
        ("FAIL", "tomsmith", "WrongPassword!")         # invalid
    ]

    for label, username, password in tests:
        page.goto("https://the-internet.herokuapp.com/login")

        # Fill credentials
        page.fill('input#username', username)
        page.fill('input#password', password)
        page.click('button[type="submit"]')

        # Get page content after login
        page_text = page.inner_text("body")

        # Validate via AI with fallback
        try:
            result = ai_validate(page_text)
        except Exception as e:
            print(" Gemini validation failed, fallback check:", e)
            result = simple_validate(page_text)

        print(f"Expected: {label} → Got: {result}")

    browser.close()
