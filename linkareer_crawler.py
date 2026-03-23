from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def crawl_linkareer(search_url):
    print(f"URL: {search_url}")
    
    # Chrome options for headless environment
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    
    try:
        print("Connecting to Linkareer...")
        driver.get(search_url)
        time.sleep(5) # Give it enough time to load the list

        # Extracting links
        print("Finding cover letter links...")
        links = driver.find_elements(By.XPATH, "//a[contains(@href, '/cover-letter/') and not(contains(@href, 'search'))]")
        urls = list(set([link.get_attribute('href') for link in links]))
        
        print(f"Found {len(urls)} links. Starting data extraction...")

        cover_letters = []
        # Limit to 10 for testing/speed, can be increased
        for i, url in enumerate(urls[:15]):
            print(f"[{i+1}/{len(urls)}] Crawling: {url}")
            driver.get(url)
            time.sleep(3)
            
            try:
                # Basic info extraction
                # Try multiple selectors as backup
                title_els = driver.find_elements(By.CSS_SELECTOR, "h1.basic-info")
                title = title_els[0].text if title_els else "No Title Found"
                
                spec_els = driver.find_elements(By.CSS_SELECTOR, "h3.spec-info")
                spec = spec_els[0].text if spec_els else "No Spec Found"
                
                content_els = driver.find_elements(By.CSS_SELECTOR, "article")
                content = content_els[0].text if content_els else "No Content Found"
                
                cover_letters.append({
                    '제목': title,
                    '합격스펙': spec,
                    '자소서본문': content,
                    '출처URL': url
                })
                print(f"  Success: {title[:20]}...")
            except Exception as e:
                print(f"  Error on {url}: {e}")

        if cover_letters:
            df = pd.DataFrame(cover_letters)
            filename = BASE_DIR / 'linkareer_results.csv'
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            print(f"\nSaved {len(cover_letters)} items to {filename}")
        else:
            print("No data collected.")

    finally:
        driver.quit()

if __name__ == "__main__":
    url = "https://linkareer.com/cover-letter/search?tab=public_institutions&sort=PASSED_AT"
    if len(sys.argv) > 1:
        url = sys.argv[1]
    crawl_linkareer(url)
