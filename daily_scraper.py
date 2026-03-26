import os
import datetime
import sys
import time
from pathlib import Path

# 스크립트 위치 기준으로 경로를 고정해 실행 위치에 영향받지 않도록 합니다.
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))
os.chdir(BASE_DIR)

from linkareer_upgrade_2 import upgrade_crawler

# 설정
SEARCH_URL = "https://linkareer.com/cover-letter/search?tab=public_institutions&sort=PASSED_AT"
DAILY_TARGET = 20
DATE_FILE = BASE_DIR / "last_run_date.txt"
LOG_FILE = BASE_DIR / "scraper_log.log"

def run_daily():
    today = datetime.date.today().isoformat()
    
    # 로그 시작 표시
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n[{today} {datetime.datetime.now().strftime('%H:%M:%S')}] 데일리 스크래퍼 실행 시도\n")

    # 오늘 이미 실행했는지 확인
    if DATE_FILE.exists():
        with open(DATE_FILE, "r") as f:
            last_date = f.read().strip()
            if last_date == today:
                msg = f"[{today}] 이미 오늘 분량 수집을 완료했습니다. 종료합니다.\n"
                print(msg)
                with open(LOG_FILE, "a", encoding="utf-8") as f:
                    f.write(msg)
                return

    # 수집 시작 (최대 3회 재시도)
    max_retries = 3
    for attempt in range(max_retries):
        print(f"[{today}] 수집 시도 {attempt + 1}/{max_retries} (목표: {DAILY_TARGET}개)...")
        try:
            # upgrade_crawler 실행 (성공 시 내부에서 결과 저장)
            upgrade_crawler(SEARCH_URL, target_count=DAILY_TARGET, start_page=1)
            
            # 성공 시 날짜 기록
            with open(DATE_FILE, "w") as f:
                f.write(today)
            
            success_msg = f"[{today}] 수집 및 날짜 기록 완료.\n"
            print(success_msg)
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(success_msg)
            return
                
        except Exception as e:
            error_msg = f"[{today}] 시도 {attempt + 1} 중 오류 발생: {str(e)}\n"
            print(error_msg)
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(error_msg)
            
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 60
                print(f"{wait_time}초 후 재시도합니다...")
                time.sleep(wait_time)
            else:
                print("최대 재시도 횟수를 초과했습니다.")

if __name__ == "__main__":
    run_daily()
