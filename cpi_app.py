import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide")
st.title("소비자물가지수(CPI) 인터랙티브 시각화")

uploaded_file = st.file_uploader("소비자물가지수 Excel 파일을 업로드하세요", type=["xlsx"])

if uploaded_file is not None:
    df = pd.read_excel(uploaded_file)

    df.columns = df.columns.str.strip()

    st.subheader("업로드한 원본 데이터")
    st.dataframe(df)

    # 필요한 열 확인
    required_cols = ["시점", "데이터"]
    for col in required_cols:
        if col not in df.columns:
            st.error(f"'{col}' 열이 없습니다. 엑셀 파일의 열 이름을 확인해주세요.")
            st.stop()

    # 시점과 데이터 정리
    df["시점"] = df["시점"].astype(str).str.strip()
    df["데이터"] = pd.to_numeric(df["데이터"], errors="coerce")

    df = df.dropna(subset=["시점", "데이터"])

    # 연도 추출
    df["연도"] = df["시점"].str.extract(r"(\d{4})")
    df = df.dropna(subset=["연도"])
    df["연도"] = df["연도"].astype(int)

    # 월별 자료 제외, 연도 자료만 사용
    # 예: 2017, 2018, 2019 또는 2017.0 형태만 허용
    yearly_df = df[df["시점"].str.match(r"^\d{4}(\.0)?$")].copy()

    if yearly_df.empty:
        st.error("연도별 자료를 찾을 수 없습니다. '시점' 열에 2017, 2018 같은 연도 값이 있는지 확인해주세요.")
        st.stop()

    # 같은 연도가 여러 개 있으면 평균 처리
    yearly_df = yearly_df.groupby("연도", as_index=False)["데이터"].mean()

    min_year = int(yearly_df["연도"].min())
    max_year = int(yearly_df["연도"].max())

    st.subheader("연도 범위 선택")

    selected_years = st.slider(
        "분석할 연도 범위를 선택하세요",
        min_value=min_year,
        max_value=max_year,
        value=(max(min_year, 2017), max_year)
    )

    filtered_df = yearly_df[
        (yearly_df["연도"] >= selected_years[0]) &
        (yearly_df["연도"] <= selected_years[1])
    ].copy()

    st.subheader(f"소비자물가지수 변화 ({selected_years[0]}년~{selected_years[1]}년)")

    fig1 = px.line(
        filtered_df,
        x="연도",
        y="데이터",
        markers=True,
        title=f"소비자물가지수 변화 ({selected_years[0]}년~{selected_years[1]}년)",
        labels={
            "연도": "연도",
            "데이터": "소비자물가지수(2020=100)"
        }
    )

    st.plotly_chart(fig1, use_container_width=True)

    # 전년 대비 상승률 계산
    filtered_df = filtered_df.sort_values("연도")
    filtered_df["전년 대비 상승률(%)"] = filtered_df["데이터"].pct_change() * 100

    st.subheader("전년 대비 소비자물가 상승률")

    fig2 = px.bar(
        filtered_df.dropna(),
        x="연도",
        y="전년 대비 상승률(%)",
        title="전년 대비 소비자물가 상승률",
        labels={
            "연도": "연도",
            "전년 대비 상승률(%)": "상승률(%)"
        }
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("탐구 질문")
    st.markdown("""
    - 소비자물가지수가 가장 크게 오른 시기는 언제인가요?
    - 2020년을 100으로 볼 때, 현재 물가는 얼마나 오른 것인가요?
    - 물가지수가 상승하면 같은 돈의 가치는 어떻게 변할까요?
    - 전년 대비 상승률이 높은 시기에는 어떤 사회적·경제적 사건이 있었을까요?
    """)

else:
    st.info("소비자물가지수 엑셀 파일을 업로드해주세요.")