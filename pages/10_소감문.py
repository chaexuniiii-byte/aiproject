
import streamlit as st
from google import genai
from google.genai import types
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer
)
from xml.sax.saxutils import escape
from io import BytesIO
import streamlit.components.v1 as components
import json
import re


# --------------------------------------------------
# 1. 페이지 기본 설정
# --------------------------------------------------

st.set_page_config(
    page_title="AI 교육 소감문 작성소",
    page_icon="✍️",
    layout="wide"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Noto Sans KR', sans-serif;
    }

    .main-title {
        font-size: 35px;
        font-weight: 800;
        text-align: center;
        color: #334B68;
        margin-bottom: 8px;
    }

    .sub-title {
        text-align: center;
        color: #777777;
        font-size: 16px;
        margin-bottom: 30px;
    }

    .section-title {
        font-size: 21px;
        font-weight: 700;
        color: #334B68;
        margin-top: 20px;
        margin-bottom: 12px;
    }

    .info-box {
        background-color: #F0F5FA;
        padding: 16px;
        border-radius: 12px;
        margin-bottom: 15px;
        color: #334B68;
    }

    .result-box {
        background-color: #F7F9FC;
        border: 1px solid #DCE5EF;
        padding: 22px;
        border-radius: 12px;
        line-height: 2.0;
        white-space: pre-wrap;
        font-size: 16px;
    }

    div.stButton > button {
        border-radius: 10px;
        font-weight: 700;
        min-height: 45px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 2. Gemini API 설정
# --------------------------------------------------

def get_api_key():
    """Streamlit Secrets에서 Gemini API 키 가져오기"""

    try:
        if st.secrets.get("GEMINI_API_KEY"):
            return st.secrets["GEMINI_API_KEY"]

        if st.secrets.get("gemini_api_key"):
            return st.secrets["gemini_api_key"]

        if "gemini" in st.secrets:
            return st.secrets["gemini"]["api_key"]

    except Exception:
        return None

    return None


API_KEY = get_api_key()

# 필요하면 Streamlit Secrets의 GEMINI_MODEL로 변경 가능
MODEL_NAME = "gemini-3.8-flash"


# --------------------------------------------------
# 3. 소감문에 사용할 30개 단어
# --------------------------------------------------

WORD_GROUPS = {
    "① 새로운 경험과 만남": [
        "조우하다",
        "마주하다",
        "접하다",
        "매료되다",
        "발을 디디다"
    ],

    "② 감정과 몰입": [
        "고스란히",
        "밀려오다",
        "잦아들다",
        "동화되다",
        "고무되다",
        "일렁이다",
        "몰두하다"
    ],

    "③ 생각과 깨달음": [
        "성찰하다",
        "반추하다",
        "환기하다",
        "여운",
        "궤적",
        "직시하다",
        "관통하다",
        "함의",
        "통찰",
        "투영되다"
    ],

    "④ 변화와 미래": [
        "변곡점",
        "밑거름",
        "지평을 넓히다",
        "각인되다",
        "체화하다",
        "발돋움하다",
        "원동력",
        "지향하다"
    ]
}

ALL_WORDS = [
    word
    for group in WORD_GROUPS.values()
    for word in group
]


# --------------------------------------------------
# 4. Gemini 소감문 생성 함수
# --------------------------------------------------

def generate_review(
    education_name,
    target_length,
    selected_words,
    personal_opinion
):

    client = genai.Client(api_key=API_KEY)

    words_text = ", ".join(selected_words)

    if personal_opinion.strip():
        opinion_text = personal_opinion.strip()
    else:
        opinion_text = "사용자가 별도의 개인 소감을 입력하지 않았습니다. 교육 주제를 바탕으로 일반적인 학습 경험과 성찰을 자연스럽게 구성하세요."

    prompt = f"""
당신은 전문적인 교육 소감문을 작성하는 작가입니다.

아래 조건에 맞춰 수준 높은 한국어 교육 소감문을 작성하세요.

[교육 정보]
교육명: {education_name}

[목표 글자 수]
공백 포함 약 {target_length}자

[반드시 고려할 어휘]
{words_text}

[사용자의 개인 소감]
{opinion_text}

[작성 지침]

1. 격식 있고 전문적인 문체를 사용하세요.
2. 진솔하고 감성적인 표현을 적절히 섞으세요.
3. 교육 내용을 단순히 나열하지 말고 교육을 통해 얻은 깨달음과 변화를 중심으로 작성하세요.
4. 제시된 어휘를 최대한 자연스럽게 활용하세요.
5. 모든 단어를 억지로 사용하지 않아도 됩니다.
6. 단어의 의미와 문맥에 맞게 정확히 사용하세요.
7. 사용자가 입력한 개인 소감은 핵심 내용을 살리면서 더 세련되게 발전시키세요.
8. 개인 소감에 새로운 통찰과 성찰을 자연스럽게 추가하세요.
9. 개인 소감이 없으면 교육명에 어울리는 일반적인 학습 경험을 구성하세요.
10. 도입, 교육 과정에서 느낀 점, 깨달음, 향후 실천 다짐이 자연스럽게 연결되도록 작성하세요.
11. 지나치게 과장하거나 사실이 확인되지 않은 구체적인 교육 내용을 만들어내지 마세요.
12. 교육 보고서에 제출할 수 있는 완성도 높은 글을 작성하세요.
13. 제목이나 작성 과정에 대한 설명 없이 소감문 본문만 출력하세요.
14. 글자 수는 공백과 문장부호를 포함하여 약 {target_length}자를 목표로 하세요.
15. 목표 글자 수보다 지나치게 짧거나 길지 않도록 작성하세요.

소감문 본문만 출력하세요.
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.75,
            max_output_tokens=8192
        )
    )

    if not response.text:
        raise ValueError("Gemini가 소감문을 생성하지 못했습니다.")

    return response.text.strip()


# --------------------------------------------------
# 5. PDF 생성 함수
# --------------------------------------------------

def create_pdf(education_name, review_text):

    buffer = BytesIO()

    # 한글 지원 CID 폰트
    pdfmetrics.registerFont(
        UnicodeCIDFont("HYSMyeongJo-Medium")
    )

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=22 * mm,
        leftMargin=22 * mm,
        topMargin=22 * mm,
        bottomMargin=22 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "KoreanTitle",
        parent=styles["Title"],
        fontName="HYSMyeongJo-Medium",
        fontSize=19,
        leading=27,
        alignment=TA_CENTER,
        spaceAfter=20
    )

    body_style = ParagraphStyle(
        "KoreanBody",
        parent=styles["Normal"],
        fontName="HYSMyeongJo-Medium",
        fontSize=10.5,
        leading=20,
        spaceAfter=8
    )

    story = []

    story.append(
        Paragraph(
            escape(education_name) + " 소감문",
            title_style
        )
    )

    story.append(Spacer(1, 8))

    paragraphs = review_text.split("\n")

    for paragraph in paragraphs:

        if paragraph.strip():

            safe_text = escape(paragraph.strip())

            story.append(
                Paragraph(
                    safe_text,
                    body_style
                )
            )

        else:
            story.append(Spacer(1, 6))

    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# --------------------------------------------------
# 6. 글자 수 계산
# --------------------------------------------------

def count_characters(text):
    """공백과 줄바꿈을 포함한 글자 수"""
    return len(text)


# --------------------------------------------------
# 7. 화면 제목
# --------------------------------------------------

st.markdown(
    '<div class="main-title">✍️ AI 교육 소감문 작성소</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">Gemini AI와 함께 나만의 깊이 있는 교육 소감문을 완성해 보세요.</div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="info-box">
    📚 교육 내용을 입력하고 마음에 드는 고급 어휘를 선택하면
    AI가 전문적이면서도 진솔한 소감문을 작성해 드립니다.
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 8. 교육명 및 글자 수 입력
# --------------------------------------------------

st.markdown(
    '<div class="section-title">📌 1. 교육 정보 입력</div>',
    unsafe_allow_html=True
)

education_name = st.text_input(
    "어떤 교육에 대한 소감문인가요?",
    placeholder="예: 인공지능 활용 역량 강화 교육"
)

target_length = st.number_input(
    "원하는 소감문 글자 수 (공백 포함)",
    min_value=100,
    max_value=10000,
    value=1000,
    step=100
)


# --------------------------------------------------
# 9. 단어 선택
# --------------------------------------------------

st.markdown(
    '<div class="section-title">💎 2. 소감문에 사용할 고급 어휘 선택</div>',
    unsafe_allow_html=True
)

st.caption(
    "총 30개 단어 중 최소 5개, 최대 15개를 선택하세요."
)

selected_words = []

for group_name, words in WORD_GROUPS.items():

    with st.expander(group_name, expanded=True):

        chosen = st.multiselect(
            "원하는 단어를 선택하세요.",
            options=words,
            default=[],
            key=f"word_{group_name}",
            placeholder="단어를 선택하세요."
        )

        selected_words.extend(chosen)


# 선택 개수 표시
word_count = len(selected_words)

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "선택한 단어",
        f"{word_count} / 15개"
    )

with col2:
    if 5 <= word_count <= 15:
        st.success("선택 개수가 적절합니다.")
    else:
        st.warning("5~15개를 선택해야 합니다.")


# --------------------------------------------------
# 10. 개인 소감 입력
# --------------------------------------------------

st.markdown(
    '<div class="section-title">📝 3. 나만의 경험과 소감 입력</div>',
    unsafe_allow_html=True
)

st.caption(
    "선택사항입니다. 교육 중 기억에 남았던 내용이나 느낀 점을 간단히 적어주세요."
)

personal_opinion = st.text_area(
    "나의 소감 (선택사항)",
    placeholder="예: 평소 어렵게 생각했던 인공지능에 대해 이해할 수 있었고, 실제 업무에도 활용할 수 있겠다는 생각이 들었다.",
    height=130
)


# --------------------------------------------------
# 11. 소감문 생성
# --------------------------------------------------

st.markdown("---")

generate_button = st.button(
    "✨ AI 소감문 생성하기",
    type="primary",
    use_container_width=True
)

if generate_button:

    if not API_KEY:
        st.error(
            "Gemini API 키를 찾을 수 없습니다. "
            "Streamlit Secrets 설정을 확인하세요."
        )

    elif not education_name.strip():
        st.warning("교육명을 입력해주세요.")

    elif not 5 <= word_count <= 15:
        st.warning("단어를 최소 5개, 최대 15개 선택해주세요.")

    else:

        try:

            with st.spinner(
                "🤖 Gemini AI가 정성스럽게 소감문을 작성하고 있습니다..."
            ):

                result = generate_review(
                    education_name=education_name.strip(),
                    target_length=int(target_length),
                    selected_words=selected_words,
                    personal_opinion=personal_opinion
                )

            st.session_state["review_result"] = result
            st.session_state["review_education"] = education_name.strip()

            st.success("소감문 작성이 완료되었습니다! 🎉")

        except Exception as e:

            st.error(
                "소감문 생성 중 오류가 발생했습니다. "
                "API 키와 모델 설정을 확인해주세요."
            )

            st.exception(e)


# --------------------------------------------------
# 12. 생성 결과 표시
# --------------------------------------------------

if "review_result" in st.session_state:

    review = st.session_state["review_result"]
    review_education = st.session_state["review_education"]

    st.markdown("---")

    st.markdown(
        '<div class="section-title">📖 4. 완성된 교육 소감문</div>',
        unsafe_allow_html=True
    )

    actual_length = count_characters(review)

    st.metric(
        "실제 글자 수 (공백 포함)",
        f"{actual_length:,}자",
        delta=f"목표 {int(target_length):,}자"
    )

    st.markdown(
        '<div class="result-box">'
        + escape(review).replace("\n", "<br>")
        + '</div>',
        unsafe_allow_html=True
    )

    # 복사 기능
    st.markdown("### 📋 소감문 복사")

    copy_text = json.dumps(review, ensure_ascii=False)

    components.html(
        f"""
        <div style="font-family: sans-serif;">
            <button id="copyBtn"
                style="
                    width:100%;
                    padding:13px;
                    background:#334B68;
                    color:white;
                    border:none;
                    border-radius:9px;
                    font-size:15px;
                    font-weight:bold;
                    cursor:pointer;">
                📋 소감문 전체 복사하기
            </button>
            <p id="copyStatus"
                style="font-size:13px;color:#39865A;">
            </p>
        </div>

        <script>
            const textToCopy = {copy_text};

            document.getElementById("copyBtn").onclick = async function() {{
                try {{
                    await navigator.clipboard.writeText(textToCopy);
                    document.getElementById("copyStatus").innerText =
                        "복사가 완료되었습니다!";
                }} catch (error) {{
                    document.getElementById("copyStatus").innerText =
                        "자동 복사를 사용할 수 없습니다. 아래 결과를 직접 복사해주세요.";
                }}
            }};
        </script>
        """,
        height=75
    )

    # TXT 다운로드
    st.download_button(
        label="📄 TXT 파일 다운로드",
        data=review.encode("utf-8-sig"),
        file_name="교육_소감문.txt",
        mime="text/plain",
        use_container_width=True
    )

    # PDF 다운로드
    try:

        pdf_data = create_pdf(
            review_education,
            review
        )

        st.download_button(
            label="📕 PDF 파일 다운로드",
            data=pdf_data,
            file_name="교육_소감문.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    except Exception as e:

        st.error("PDF 생성 중 오류가 발생했습니다.")

        st.exception(e)

    # 다시 생성하기
    st.markdown("---")

    st.markdown("### 🔄 다른 소감문이 필요하신가요?")

    if st.button(
        "새로운 소감문 다시 생성하기",
        use_container_width=True
    ):

        st.session_state.pop("review_result", None)
        st.session_state.pop("review_education", None)

        st.rerun()


# --------------------------------------------------
# 13. 하단 안내
# --------------------------------------------------

st.markdown("---")

st.markdown("""
<div style="text-align:center;color:#888888;font-size:13px;">
    ✨ AI Education Review Writer<br>
    Gemini AI 기반 교육 소감문 작성 서비스
</div>
""", unsafe_allow_html=True)

