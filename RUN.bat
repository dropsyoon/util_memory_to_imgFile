@echo off
:: 1. 현재 배치 파일이 있는 폴더로 작업 디렉토리 강제 이동
cd /d "%~dp0"

:: 2. 가상환경 내의 파이썬 인터프리터를 직접 호출 (가장 확실한 방법)
uv run python main.py

pause