from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time
import random
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def upgrade_crawler(base_url, target_count=65):
    filename = BASE_DIR / 'linkareer.csv'
    legacy_filename = BASE_DIR / 'linkareer_results.csv'

    existing_frames = []
    if os.path.exists(filename):
        existing_frames.append(pd.read_csv(filename))
    if os.path.exists(legacy_filename):
        existing_frames.append(pd.read_csv(legacy_filename))

    if existing_frames:
        df_existing = pd.concat(existing_frames, ignore_index=True)
        if '출처URL' in df_existing.columns:
            df_existing = df_existing.drop_duplicates(subset=['출처URL'], keep='first')
        seen_urls = set(df_existing['출처URL'].dropna().tolist())
        cover_letters = df_existing.to_dict('records')
        pd.DataFrame(cover_letters).to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"기존 데이터 {len(seen_urls)}개 로드 완료.")
    else:
        seen_urls = set()
        cover_letters = []
        print("신규 수집 시작.")

    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36")
    
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    
    new_count = 0
    # 페이지를 충분히 훑도록 루프를 돌립니다.
    for page in range(1, 15): 
        if new_count >= target_count:
            break
            
        current_search_url = f"{base_url}&page={page}"
        print(f"\n--- {page}페이지 진입 중... ---")
        driver.get(current_search_url)
        time.sleep(7) # 검색 로딩 대기
        
        links = driver.find_elements(By.XPATH, "//a[contains(@href, '/cover-letter/') and not(contains(@href, 'search'))]")
        urls = [link.get_attribute('href') for link in links]
        new_urls = [u for u in urls if u not in seen_urls]
        
        if not new_urls:
            print(f"  {page}페이지에는 새로운 자소서가 없습니다. 다음 페이지로 넘어갑니다.")
            continue
            
        print(f"  새 자소서 {len(new_urls)}개 발견!")
        for url in new_urls:
            if new_count >= target_count:
                break
                
            print(f"[{new_count+1}/{target_count}] 수집: {url}")
            driver.get(url)
            time.sleep(random.uniform(5, 8))
            
            try:
                title = driver.find_element(By.CSS_SELECTOR, "h1.basic-info").text
                spec = driver.find_element(By.CSS_SELECTOR, "h3.spec-info").text
                content = driver.find_element(By.CSS_SELECTOR, "article").text
                
                cover_letters.append({
                    '제목': title, '합격스펙': spec, '자소서본문': content, '출처URL': url
                })
                seen_urls.add(url)
                new_count += 1
                
                # 매번 저장 (안전 제일!)
                pd.DataFrame(cover_letters).to_csv(filename, index=False, encoding='utf-8-sig')
            except:
                print(f"  ❌ 건너뜀 (내용 없음)")

    driver.quit()
    print(f"\n🎉 목표 달성! 전체 {len(cover_letters)}개 수집 완료!")

if __name__ == "__main__":
    SEARCH_URL = "https://linkareer.com/cover-letter/search?tab=public_institutions&sort=PASSED_AT"
    upgrade_crawler(SEARCH_URL, target_count=65)
