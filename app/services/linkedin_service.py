from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from app.config import settings
from app.utils.helpers import setup_logger
import time
from pathlib import Path

logger = setup_logger(__name__)

def get_driver():
    """
    Configure and return a Chrome WebDriver (headless for production).
    """
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)

def post_to_linkedin(text: str, image_paths: list[str] = None, target: str = "profile", company_id: str = None) -> bool:
    """
    Post content to LinkedIn using Selenium with headless Chrome.
    Supports posting to personal profile or company page.
    Returns True if successful, False otherwise.
    """
    if not settings.LINKEDIN_EMAIL or not settings.LINKEDIN_PASSWORD:
        logger.error("LinkedIn credentials not set in .env")
        return False

    if target == "company" and not company_id:
        logger.error("Company ID is required for company posts")
        return False

    driver = get_driver()
    try:
        driver.get("https://www.linkedin.com/login")
        time.sleep(2)
        driver.find_element(By.ID, "username").send_keys(settings.LINKEDIN_EMAIL)
        driver.find_element(By.ID, "password").send_keys(settings.LINKEDIN_PASSWORD)
        driver.find_element(By.ID, "password").send_keys(Keys.RETURN)
        time.sleep(5)

        if target == "profile":
            driver.get("https://www.linkedin.com/feed/")
            time.sleep(5)

            share_box = driver.find_element(By.CLASS_NAME, "share-box-feed-entry__trigger")
            share_box.click()
            time.sleep(2)

        else:
            driver.get(f"https://www.linkedin.com/company/{company_id}/")
            time.sleep(5)

            try:
                share_button = driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Share')]")
                share_button.click()
                time.sleep(2)
            except:
                share_box = driver.find_element(By.CLASS_NAME, "share-box")
                share_box.click()
                time.sleep(2)

        editor = driver.find_element(By.CLASS_NAME, "ql-editor")
        editor.send_keys(text)

        if image_paths:
            for img_path in image_paths[:settings.MAX_IMAGES_PER_POST]:
                try:
                    image_button = driver.find_element(By.XPATH, "//button[contains(@aria-label, 'Add image')]")
                    image_button.click()
                    time.sleep(1)
                except:
                    pass
                upload_input = driver.find_element(By.XPATH, "//input[@type='file']")
                abs_path = str(Path(img_path).resolve())
                upload_input.send_keys(abs_path)
                time.sleep(2)

        post_button = driver.find_element(
            By.XPATH,
            "//button[contains(@aria-label,'Post')]"
        )
        post_button.click()
        time.sleep(5)

        logger.info(f"✅ Post published successfully on LinkedIn ({target})!")
        return True

    except Exception as e:
        logger.error(f"❌ Error during LinkedIn posting: {e}")
        return False
    finally:
        driver.quit()
