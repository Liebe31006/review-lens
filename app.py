# -*- coding: utf-8 -*-
"""
리뷰렌즈 (ReviewLens)
여행지 리뷰를 AI로 분석해서 감성(긍정/중립/부정)을 매기고,
흩어진 리뷰를 한눈에 요약해 주는 서비스.

AI 기능: 다국어 감성분석 모델(nlptown/bert-base-multilingual-uncased-sentiment)
        -> 한국어/영어/프랑스어 리뷰를 별점 1~5로 자동 분류
"""

import pandas as pd
import streamlit as st
from transformers import pipeline

# ------------------------------------------------------------------
# 1. 페이지 기본 설정
# ------------------------------------------------------------------
st.set_page_config(page_title="리뷰렌즈 | AI 여행지 리뷰 분석", page_icon="🔎", layout="centered")

st.title("🔎 리뷰렌즈 (ReviewLens)")
st.caption("여행지 리뷰를 AI가 읽고, 감성을 분석해 한눈에 요약해 드립니다.")

# ------------------------------------------------------------------
# 2. AI 모델 불러오기
#    - @st.cache_resource: 앱이 켜져 있는 동안 모델을 한 번만 메모리에 올림
#    - 맨 처음 실행할 때만 모델 파일을 인터넷에서 내려받음(몇 분 걸릴 수 있음)
# ------------------------------------------------------------------
@st.cache_resource(show_spinner="AI 모델을 준비하는 중입니다... (처음 1회만 다운로드, 몇 분 소요)")
def load_model():
    return pipeline(
        "sentiment-analysis",
        model="nlptown/bert-base-multilingual-uncased-sentiment",
    )


def stars_to_label(stars: int) -> str:
    """별점(1~5)을 사람이 읽기 쉬운 감성 라벨로 변환."""
    if stars >= 4:
        return "긍정"
    if stars == 3:
        return "중립"
    return "부정"


def analyze(reviews, model):
    """리뷰 리스트를 받아 각 리뷰의 별점/감성/신뢰도를 계산."""
    rows = []
    for text in reviews:
        text = str(text).strip()
        if not text:
            continue
        # truncation=True: 너무 긴 리뷰는 모델이 처리 가능한 길이로 자동으로 자름
        result = model(text, truncation=True)[0]
        stars = int(result["label"].split()[0])  # 예: "5 stars" -> 5
        rows.append(
            {
                "리뷰": text,
                "별점": stars,
                "감성": stars_to_label(stars),
                "신뢰도": round(result["score"], 3),
            }
        )
    return pd.DataFrame(rows)


# ------------------------------------------------------------------
# 3. 분석할 리뷰 입력받기 (3가지 방법)
# ------------------------------------------------------------------
st.subheader("1단계 · 분석할 리뷰 넣기")

source = st.radio(
    "리뷰를 어떻게 넣을까요?",
    ["샘플 데이터 사용 (전주 한옥마을)", "직접 붙여넣기", "CSV 파일 올리기"],
    index=0,
)

reviews = []

if source == "샘플 데이터 사용 (전주 한옥마을)":
    try:
        sample = pd.read_csv("reviews.csv")
        reviews = sample["review"].tolist()
        st.info(f"샘플 리뷰 {len(reviews)}개를 불러왔습니다.")
        with st.expander("샘플 리뷰 미리 보기"):
            st.dataframe(sample, use_container_width=True)
    except Exception as e:
        st.error(f"reviews.csv 파일을 찾을 수 없습니다. app.py와 같은 폴더에 넣어주세요. ({e})")

elif source == "직접 붙여넣기":
    text_input = st.text_area(
        "리뷰를 한 줄에 하나씩 입력하세요.",
        height=200,
        placeholder="여기 진짜 좋았어요. 또 가고 싶어요.\n사람이 너무 많아서 정신없었어요.\n주차가 불편했어요.",
    )
    reviews = [line for line in text_input.split("\n") if line.strip()]

else:  # CSV 파일 올리기
    uploaded = st.file_uploader("'review' 라는 이름의 열이 있는 CSV 파일을 올려주세요.", type=["csv"])
    if uploaded is not None:
        df_up = pd.read_csv(uploaded)
        if "review" in df_up.columns:
            reviews = df_up["review"].tolist()
            st.info(f"리뷰 {len(reviews)}개를 불러왔습니다.")
        else:
            st.error("'review' 라는 이름의 열이 필요합니다.")

# ------------------------------------------------------------------
# 4. 분석 실행 및 결과 보여주기
# ------------------------------------------------------------------
st.subheader("2단계 · AI 분석 실행")

if st.button("🔍 분석하기", type="primary", use_container_width=True):
    if not reviews:
        st.warning("먼저 분석할 리뷰를 넣어주세요.")
    else:
        model = load_model()
        with st.spinner("AI가 리뷰를 읽고 있습니다..."):
            df = analyze(reviews, model)

        if df.empty:
            st.warning("분석할 내용이 없습니다.")
        else:
            # --- (1) 핵심 지표 ---
            total = len(df)
            avg_star = round(df["별점"].mean(), 2)
            pos_ratio = round((df["감성"] == "긍정").mean() * 100, 1)

            st.markdown("### 📊 분석 결과 요약")
            c1, c2, c3 = st.columns(3)
            c1.metric("총 리뷰 수", f"{total}개")
            c2.metric("평균 별점", f"{avg_star} / 5")
            c3.metric("긍정 비율", f"{pos_ratio}%")

            # --- (2) 한 줄 요약(자동 생성) ---
            if avg_star >= 4:
                verdict = "전반적으로 **매우 만족스러운** 여행지입니다. 방문을 추천합니다."
            elif avg_star >= 3:
                verdict = "**대체로 괜찮지만 호불호가 갈리는** 여행지입니다. 후기를 잘 살펴보세요."
            else:
                verdict = "**아쉬운 점이 많은** 여행지입니다. 방문 전 신중히 검토하세요."
            st.success("한 줄 요약 → " + verdict)

            # --- (3) 감성 분포 그래프 ---
            st.markdown("### 📈 감성 분포")
            counts = df["감성"].value_counts().reindex(["긍정", "중립", "부정"]).fillna(0)
            st.bar_chart(counts)

            # --- (4) 대표 리뷰 뽑기 ---
            st.markdown("### 💬 대표 리뷰")
            best = df.loc[df["별점"].idxmax()]
            worst = df.loc[df["별점"].idxmin()]
            st.write(f"👍 **가장 긍정적인 리뷰** (별점 {best['별점']})")
            st.info(best["리뷰"])
            st.write(f"👎 **가장 부정적인 리뷰** (별점 {worst['별점']})")
            st.error(worst["리뷰"])

            # --- (5) 리뷰별 상세 표 ---
            st.markdown("### 📋 리뷰별 상세 분석")
            st.dataframe(df, use_container_width=True)

st.divider()
st.caption("리뷰렌즈 · 관광경영 전공 AI 스타트업 프로젝트")
