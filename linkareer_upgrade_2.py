from __future__ import annotations

import os
import random
import time
from pathlib import Path

import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

TITLE_COLUMN = "제목"
SPEC_COLUMN = "합격스펙"
CONTENT_COLUMN = "자소서본문"
URL_COLUMN = "출처URL"
LEGACY_URL_COLUMNS = [URL_COLUMN, "異쒖쿂URL"]
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = BASE_DIR / "linkareer.csv"
LEGACY_OUTPUT_FILE = BASE_DIR / "linkareer_results.csv"


def _load_existing_rows(filename: Path) -> tuple[list[dict[str, str]], set[str]]:
    source_files = [path for path in [filename, LEGACY_OUTPUT_FILE] if path.exists()]
    if not source_files:
        print("신규 수집을 시작합니다.")
        return [], set()

    try:
        frames: list[pd.DataFrame] = []
        for source_file in source_files:
            frames.append(pd.read_csv(source_file))

        df_existing = pd.concat(frames, ignore_index=True)
        url_column = next((column for column in LEGACY_URL_COLUMNS if column in df_existing.columns), None)
        if url_column is None:
            print(f"CSV에 URL 컬럼이 없습니다. 확인된 컬럼: {list(df_existing.columns)}")
            return [], set()

        if url_column != URL_COLUMN:
            df_existing = df_existing.rename(columns={url_column: URL_COLUMN})

        if URL_COLUMN in df_existing.columns:
            df_existing = df_existing.drop_duplicates(subset=[URL_COLUMN], keep="first")

        rows = df_existing.to_dict("records")
        seen_urls = {str(url).strip() for url in df_existing[URL_COLUMN].dropna().tolist() if str(url).strip()}
        print(f"기존 데이터 {len(seen_urls)}건을 불러왔습니다.")

        if filename != LEGACY_OUTPUT_FILE:
            _save_rows(rows, filename)

        return rows, seen_urls
    except Exception as e:
        print(f"기존 파일을 불러오는 중 오류 발생: {e}")
        return [], set()


def _build_driver() -> webdriver.Chrome:
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--remote-debugging-port=9222")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
    )
    return webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=chrome_options,
    )


def _save_rows(rows: list[dict[str, str]], filename: Path) -> None:
    pd.DataFrame(rows).to_csv(filename, index=False, encoding="utf-8-sig")


def _get_with_retry(driver: webdriver.Chrome, url: str, max_retries: int = 3) -> bool:
    for i in range(max_retries):
        try:
            driver.get(url)
            return True
        except Exception as e:
            wait_time = (i + 1) * 10 + random.uniform(1, 5)
            print(f"페이지 로드 실패 ({i+1}/{max_retries}): {e}. {wait_time:.1f}초 후 재시도...")
            time.sleep(wait_time)
    return False


def upgrade_crawler(base_url: str, target_count: int = 100, start_page: int = 1) -> None:
    cover_letters, seen_urls = _load_existing_rows(OUTPUT_FILE)
    driver = _build_driver()
    new_count = 0
    page = start_page

    try:
        while new_count < target_count:
            current_search_url = f"{base_url}&page={page}"
            print(f"\n--- {page}페이지 진입 중... ---")
            
            if not _get_with_retry(driver, current_search_url):
                print(f"{page}페이지 로드 실패로 건너뜁니다.")
                page += 1
                continue
                
            time.sleep(8)

            links = driver.find_elements(
                By.XPATH,
                "//a[contains(@href, '/cover-letter/') and not(contains(@href, 'search'))]",
            )
            urls = [link.get_attribute("href") for link in links if link.get_attribute("href")]
            new_urls = [url for url in urls if url not in seen_urls]

            if not urls:
                print(f"{page}페이지에 더 이상 데이터가 없어 수집을 종료합니다.")
                break

            if not new_urls:
                print(f"{page}페이지에는 신규 자소서가 없습니다. 다음 페이지로 이동합니다.")
                page += 1
                continue

            print(f"신규 자소서 {len(new_urls)}건을 찾았습니다.")
            for url in new_urls:
                if new_count >= target_count:
                    break

                print(f"[{new_count + 1}/{target_count}] 수집: {url}")
                
                if not _get_with_retry(driver, url):
                    print(f"상세 페이지 로드 실패: {url}")
                    continue
                    
                time.sleep(random.uniform(6, 10))

                try:
                    title = driver.find_element(By.CSS_SELECTOR, "h1.basic-info").text
                    spec = driver.find_element(By.CSS_SELECTOR, "h3.spec-info").text
                    content = driver.find_element(By.CSS_SELECTOR, "article").text
                except Exception as exc:
                    print(f"건너뜀: 내용 추출 실패 ({exc})")
                    continue

                cover_letters.append(
                    {
                        TITLE_COLUMN: title,
                        SPEC_COLUMN: spec,
                        CONTENT_COLUMN: content,
                        URL_COLUMN: url,
                    }
                )
                seen_urls.add(url)
                new_count += 1
                _save_rows(cover_letters, OUTPUT_FILE)

            page += 1
            if page > 100:
                print("안전 장치에 따라 100페이지에서 종료합니다.")
                break
    finally:
        driver.quit()
        print(f"\n작업 완료. 현재 누적 수집 수: {len(cover_letters)}건")


if __name__ == "__main__":
    SEARCH_URL = "https://linkareer.com/cover-letter/search?tab=public_institutions&sort=PASSED_AT"
    upgrade_crawler(SEARCH_URL, target_count=100, start_page=1)
