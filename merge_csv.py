import pandas as pd
import sys
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
file_windows = Path(
    os.environ.get(
        "LINKAREER_WINDOWS_CSV",
        "/mnt/c/Users/master/Downloads/ai/selfintro_mvp/linkareer/linkareer_results.csv",
    )
)
file_wsl = BASE_DIR / "linkareer_results.csv"

try:
    print("파일을 불러오는 중...")
    df_win = pd.read_csv(file_windows)
    df_wsl = pd.read_csv(file_wsl)
    
    print(f"Windows 파일 데이터 수: {len(df_win)}건")
    print(f"WSL(현재) 파일 데이터 수: {len(df_wsl)}건")

    # 두 데이터프레임 병합
    df_merged = pd.concat([df_win, df_wsl], ignore_index=True)
    
    # '출처URL'을 기준으로 중복 제거
    # 혹시 '출처URL' 컬럼이 없는 경우를 대비해 전체 컬럼 기준으로도 폴백
    if '출처URL' in df_merged.columns:
        df_final = df_merged.drop_duplicates(subset=['출처URL'], keep='first')
        print("URL 기준으로 중복을 제거했습니다.")
    else:
        df_final = df_merged.drop_duplicates(keep='first')
        print("전체 데이터를 기준으로 중복을 제거했습니다.")

    print(f"병합 및 중복 제거 후 최종 데이터 수: {len(df_final)}건")

    # 결과 저장 (현재 디렉토리의 파일 덮어쓰기)
    df_final.to_csv(file_wsl, index=False, encoding='utf-8-sig')
    print("병합 완료! 파일이 성공적으로 저장되었습니다.")

except Exception as e:
    print(f"오류 발생: {e}")
