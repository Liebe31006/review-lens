# 리뷰렌즈 (ReviewLens) - 실행 방법 (Mac 기준)

## 준비물
- app.py
- reviews.csv
이 두 파일을 같은 폴더 안에 넣어주세요. (예: 바탕화면의 review-ai 폴더)

## 실행 순서 (터미널에 한 줄씩 복사 → 붙여넣기 → 엔터)

1. 파일이 있는 폴더로 이동
   cd ~/Desktop/review-ai

2. 가상환경 만들기 (한 번만)
   python3 -m venv venv

3. 가상환경 켜기
   source venv/bin/activate

4. 필요한 도구 설치 (한 번만, 1~2분 소요)
   pip install streamlit transformers torch

5. 앱 실행
   streamlit run app.py

→ 자동으로 웹 브라우저가 열립니다.
→ 맨 처음 "분석하기"를 누르면 AI 모델을 한 번 다운로드합니다(몇 분).
   이후부터는 바로 작동합니다.

## 끌 때
터미널에서 Control + C 를 누르면 앱이 종료됩니다.

## 자주 나는 오류
- "python3: command not found" → https://www.python.org 에서 Python을 설치하세요.
- "externally-managed-environment" → 2~3번(가상환경) 과정을 건너뛰면 납니다. 꼭 venv를 켜고 설치하세요.
