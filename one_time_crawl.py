import os
import sys
from pathlib import Path

# 작업 디렉토리 설정
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))
os.chdir(BASE_DIR)

from linkareer_upgrade_2 import upgrade_crawler

# 20건 추가 수집 설정
SEARCH_URL = "https://linkareer.com/cover-letter/search?tab=public_institutions&sort=PASSED_AT"
TARGET_COUNT = 20
START_PAGE = 1 # 1페이지부터 새 항목 탐색

print(f"--- 추가 20건 수집 시작 (목표 누적량 증가 예정) ---")
try:
    # 기존 데이터를 불러와 중복을 제외하고 20건을 새로 찾을 때까지 실행합니다.
    upgrade_crawler(SEARCH_URL, target_count=TARGET_COUNT, start_page=START_PAGE)
    print("--- 추가 20건 수집 완료 ---")
except Exception as e:
    print(f"오류 발생: {e}")
