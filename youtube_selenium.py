import sys
import os
import json
import time

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def upload_youtube(video_path, title, affiliate_url):
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=options)
    result = {
        "platform": "youtube",
        "status": "failed",
        "url": None,
        "remote_id": None,
        "note": "",
    }

    try:
        driver.get("https://studio.youtube.com")
        WebDriverWait(driver, 10).until(
            lambda d: "studio.youtube.com" in d.current_url
        )

        driver.get("https://studio.youtube.com/video/upload")
        upload_input = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']"))
        )
        upload_input.send_keys(os.path.abspath(video_path))

        title_input = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.ID, "textbox"))
        )
        title_input.clear()
        title_input.send_keys(title + " " + affiliate_url)

        time.sleep(6)

        current = driver.current_url
        result["status"] = "published"
        result["url"] = current
        result["remote_id"] = (
            current.rstrip("/").split("/")[-1] if "/" in current else "yt_" + str(int(time.time()))
        )
        result["note"] = "Publicado con Selenium en YouTube"
    except Exception as e:
        result["status"] = "failed"
        result["note"] = f"Selenium YouTube: {str(e)[:300]}"
    finally:
        driver.quit()

    return result


if __name__ == "__main__":
    video_path = sys.argv[1]
    title = sys.argv[2] if len(sys.argv) > 2 else "Video YouTube"
    affiliate_url = sys.argv[3] if len(sys.argv) > 3 else ""
    print(json.dumps(upload_youtube(video_path, title, affiliate_url)))
