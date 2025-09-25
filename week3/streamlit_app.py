import io
from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(page_title="경제활동 통합", layout="wide")


@st.cache_data(show_spinner=False)
def load_csv(csv_path: Path) -> pd.DataFrame:
    encodings = ["utf-8-sig", "cp949", "euc-kr", "utf-8"]
    last_err = None
    for enc in encodings:
        try:
            return pd.read_csv(csv_path, encoding=enc)
        except Exception as e:
            last_err = e
    raise RuntimeError(f"CSV 읽기 실패: {last_err}")


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    csv_path = base_dir / "경제활동_통합.csv"

    st.sidebar.title("옵션")
    st.sidebar.write(f"데이터 파일: `{csv_path.name}`")

    if not csv_path.exists():
        st.error(f"파일이 존재하지 않습니다: {csv_path}")
        st.stop()

    with st.spinner("데이터 불러오는 중..."):
        df = load_csv(csv_path)

    st.title("경제활동 통합 데이터 뷰어")
    st.caption(str(csv_path))

    # 기본 정보
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("행 수", f"{len(df):,}")
    with c2:
        st.metric("열 수", f"{df.shape[1]:,}")
    with c3:
        st.metric("결측치 수", f"{int(df.isna().sum().sum()):,}")

    # 컬럼 표기와 타입 확인
    with st.expander("열 정보 (dtype)", expanded=False):
        st.write(pd.DataFrame({"dtype": df.dtypes.astype(str)}))

    # 필터
    st.sidebar.subheader("필터")
    filtered = df.copy()

    # 연도 컬럼 자동 탐지 및 필터
    def detect_year_column(frame: pd.DataFrame) -> str | None:
        name_candidates = ["연도", "년도", "year", "Year"]
        for c in frame.columns:
            for key in name_candidates:
                if key.lower() in str(c).lower():
                    return c
        # 값 기반 추정: 4자리 정수, 1900~2100 범위, 고유값이 너무 많지 않음
        for c in frame.columns:
            s = frame[c]
            if pd.api.types.is_integer_dtype(s) or pd.api.types.is_numeric_dtype(s):
                vals = pd.to_numeric(s, errors="coerce").dropna().astype(int)
                if len(vals) == 0:
                    continue
                uniq = pd.Series(vals.unique())
                if uniq.between(1900, 2100).mean() > 0.95 and uniq.size <= 200:
                    return c
        return None

    year_col = detect_year_column(df)
    if year_col and year_col in df.columns:
        years = (
            pd.to_numeric(df[year_col], errors="coerce")
            .dropna()
            .astype(int)
            .sort_values()
            .unique()
            .tolist()
        )
        default_years = [max(years)] if years else []
        sel_years = st.sidebar.multiselect("연도", options=years, default=default_years)
        if sel_years:
            filtered = filtered[pd.to_numeric(filtered[year_col], errors="coerce").astype('Int64').isin(sel_years)]

    # 문자열(범주형) 다중 선택 필터
    cat_cols = [c for c in df.columns if df[c].dtype == "object" or str(df[c].dtype).startswith("category")]
    for col in cat_cols:
        uniq = pd.Series(df[col].dropna().unique()).astype(str).sort_values().tolist()
        if 0 < len(uniq) <= 2000:
            sel = st.sidebar.multiselect(f"{col}", options=uniq)
            if sel:
                filtered = filtered[filtered[col].astype(str).isin(sel)]

    # 숫자 범위 필터
    num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    for col in num_cols[:10]:  # 과도한 UI 방지: 상위 10개만
        min_v, max_v = float(df[col].min()), float(df[col].max())
        if min_v == max_v:
            continue
        sel_min, sel_max = st.sidebar.slider(f"{col} 범위", min_value=min_v, max_value=max_v, value=(min_v, max_v))
        filtered = filtered[(filtered[col] >= sel_min) & (filtered[col] <= sel_max)]

    # 텍스트 검색
    search = st.sidebar.text_input("텍스트 검색 (모든 열)")
    if search:
        mask = filtered.apply(lambda s: s.astype(str).str.contains(search, case=False, na=False))
        filtered = filtered[mask.any(axis=1)]

    # 열 선택(가시성)
    with st.sidebar.expander("열 표시/숨김"):
        show_cols = st.multiselect("표시할 열", options=list(filtered.columns), default=list(filtered.columns))
    view_df = filtered[show_cols] if show_cols else filtered

    st.subheader("데이터")
    st.dataframe(view_df, use_container_width=True)

    # 간단 차트
    st.subheader("요약 차트")
    if num_cols:
        default_num = num_cols[0]
        cand_cats = [c for c in df.columns if c not in num_cols]
        x_col = st.selectbox("그룹(가로축)", options=["(없음)"] + cand_cats, index=0)
        y_col = st.selectbox("값(세로축)", options=num_cols, index=num_cols.index(default_num))
        agg_func = st.selectbox("집계함수", options=["sum", "mean", "median", "max", "min"], index=0)
        top_n = st.slider("Top N (막대 수)", min_value=1, max_value=50, value=10)

        plot_df = filtered.copy()
        if x_col != "(없음)":
            plot_df = plot_df.groupby(x_col, dropna=False)[y_col].agg(agg_func).reset_index()
            plot_df = plot_df.sort_values(by=y_col, ascending=False).head(top_n)
            st.bar_chart(plot_df, x=x_col, y=y_col, use_container_width=True)
        else:
            st.bar_chart(plot_df[[y_col]], use_container_width=True)
    else:
        st.info("숫자형 열이 없어 차트를 표시하지 않습니다.")

    # 다운로드
    st.subheader("다운로드")
    csv_bytes = view_df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
    st.download_button(
        label="필터된 데이터 CSV 다운로드",
        data=io.BytesIO(csv_bytes),
        file_name="경제활동_통합_filtered.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    main()
