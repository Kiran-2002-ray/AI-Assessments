import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError(" GEMINI_API_KEY not found in .env file")

genai.configure(api_key=GEMINI_API_KEY)

def ask_gemini_validation(page_text):
    prompt = f"""
    Here is the homepage text after login:
    {page_text}

    Does this confirm that login was successful? 
    Reply only with PASS or FAIL.
    """
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    return response.text.strip()

def run_login_test(username, password):
    driver = webdriver.Chrome()
    try:
        driver.get("https://www.saucedemo.com/")
        driver.find_element(By.ID, "user-name").send_keys(username)
        driver.find_element(By.ID, "password").send_keys(password)
        driver.find_element(By.ID, "login-button").click()

        try:
            # Wait for error message or inventory list to appear
            WebDriverWait(driver, 5).until(
                EC.any_of(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "h3[data-test='error']")),
                    EC.presence_of_element_located((By.CLASS_NAME, "inventory_list"))
                )
            )
        except:
            print(" Timeout waiting for login result")
            return "FAIL"

        # Check for error message
        error_elements = driver.find_elements(By.CSS_SELECTOR, "h3[data-test='error']")
        if error_elements:
            print(f" Login failed: {error_elements[0].text}")
            driver.save_screenshot("login_fail.png")
            return "FAIL"

        # Success - validate with Gemini
        page_text = driver.find_element(By.TAG_NAME, "body").text
        driver.save_screenshot("login_success.png")
        return ask_gemini_validation(page_text)
    finally:
        driver.quit()

if __name__ == "__main__":
    print("=== Test with valid credentials ===")
    result = run_login_test("standard_user", "secret_sauce")
    print("✅ Test Result:", result)

    print("\n=== Test with invalid credentials ===")
    result_fail = run_login_test("invalid_user", "invalid_pass")
    print("✅ Test Result (expected FAIL):", result_fail)
