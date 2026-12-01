
import streamlit as st
from google import genai
from google.genai import types
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from xml.sax.saxutils import escape
from io import BytesIO
import streamlit.components.v1 as components
import json


# ==================================================
# 1. 기본 설정
# ==================================================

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
    color: #777;
    font-size: 16px;
    margin-bottom: 30px;
}

.info-box {
    background-color: #F0F5FA;
    padding: 18px;
    border-radius: 12px;
    color: #334B68;
    margin-bottom: 20px;
}

.section-title {
    font-size: 21px;
    font-weight: 700;
    color: #334B68;
    margin-top: 25px;
    margin-bottom: 12px;
}

.result-box {
    background-color: #F7F9FC;
    border: 1px solid #DCE5EF;
    padding: 22px;
    border-radius: 12px;
    line-height: 2;
    white-space: pre-wrap;
    font-size: 16px;
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# 2. Gemini API 키 불러오기
# ==================================================

def get_api_key():

    # 사용자가 설정한 gemini_api를 가장 먼저 확인
    possible_keys = [
        "gemini_api",
        "GEMINI_API_KEY",
        "gemini_api_key"
    ]

    for key_name in possible_keys:
        try:
            value = st.secrets.get(key_name)

            if value and str(value).strip():
                return str(value).strip()

        except Exception:
            pass

    # 혹시 [gemini] 섹션으로 저장한 경우도 확인
    try:
        gemini_section = st.secrets.get("gemini")

        if gemini_section:
            value = gemini_section.get("api_key")

            if value and str(value).strip():
                return str(value).strip()

    except Exception:
        pass

    return None


API_KEY = get_api_key()

# 사용할 Gemini 모델
MODEL_NAME = "gemini-3.8-flash"


# ==================================================
# 3. 30개 고급 어휘
# ==================================================

WORD_GROUPS = {
    "① 새로운 경험과 만남": [
        "조우하다",
        "마주하다",
        "접하다",
        "매료되다",
        "발을 디디다"
    ],

    "② 과정 속 감정과 몰입": [
        "고스란히",
        "밀려오다",
        "잦아들다",
        "동화되다",
        "고무되다",
        "일렁이다",
        "몰두하다"
    ],

    "③ 깊은 생각과 깨달음": [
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

    "④ 변화와 다짐": [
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


# ==================================================
# 4. Gemini 소감문 생성
# ==================================================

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
        opinion_text = (
            "개인적인 소감이 입력되지 않았습니다. "
            "교육 주제를 바탕으로 일반적인 학습 경험과 "
            "성찰을 자연스럽게 구성하세요."
        )

    prompt = f"""
당신은 전문적인 교육 소감문을 작성하는 작가입니다.

다음 조건을 바탕으로 수준 높은 한국어 소감문을 작성하세요.

[교육명]
{education_name}

[목표 글자 수]
공백 포함 약 {target_length}자

[선택한 고급 어휘]
{words_text}

[개인 소감]
{opinion_text}

[작성 지침]

1. 격식 있고 전문적인 문체를 사용하세요.
2. 진솔하고 감성적인 표현을 적절히 섞으세요.
3. 교육 내용을 단순히 나열하지 마세요.
4. 교육을 통해 얻은 깨달음과 변화를 중심으로 작성하세요.
5. 선택한 어휘를 최대한 자연스럽게 활용하세요.
6. 모든 어휘를 억지로 사용할 필요는 없습니다.
7. 개인 소감이 있으면 핵심 내용을 살려 발전시키세요.
8. 개인 소감이 없으면 교육명에 어울리는 일반적인 소감문을 작성하세요.
9. 도입, 교육 과정에서 느낀 점, 깨달음, 향후 실천 다짐을 자연스럽게 연결하세요.
10. 확인되지 않은 교육 내용을 사실처럼 만들어내지 마세요.
11. 공식적인 교육 결과 보고서에 제출할 수 있는 수준으로 작성하세요.
12. 제목이나 부연 설명 없이 소감문 본문만 출력하세요.
13. 공백과 문장부호를 포함해 {target_length}자에 최대한 가깝게 작성하세요.
14. 지나치게 짧거나 길지 않도록 분량을 조절하세요.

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
        raise ValueError("Gemini 응답이 비어 있습니다.")

    return response.text.strip()


# ==================================================
# 5. PDF 만들기
# ==================================================

def create_pdf(education_name, review_text):

    buffer = BytesIO()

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

    for paragraph in review_text.split("\n"):

        if paragraph.strip():

            story.append(
                Paragraph(
                    escape(paragraph.strip()),
                    body_style
                )
            )

        else:
            story.append(Spacer(1, 6))

    doc.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ==================================================
# 6. 글자 수 계산
# ==================================================

def count_characters(text):
    return len(text)


# ==================================================
# 7. 화면 제목
# ==================================================

st.markdown(
    '<div class="main-title">✍️ AI 교육 소감문 작성소</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    'Gemini AI와 함께 깊이 있는 교육 소감문을 완성해 보세요.'
    '</div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="info-box">
📚 교육명과 글자 수를 입력하고 고급 어휘를 선택하면
AI가 전문적이면서도 진솔한 소감문을 작성합니다.
</div>
""", unsafe_allow_html=True)


# ==================================================
# 8. 교육 정보 입력
# ==================================================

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


# ==================================================
# 9. 단어 선택
# ==================================================

st.markdown(
    '<div class="section-title">💎 2. 고급 어휘 선택</div>',
    unsafe_allow_html=True
)

st.caption(
    "30개 단어 중 최소 5개, 최대 15개를 선택하세요."
)

if "selected_words" not in st.session_state:
    st.session_state.selected_words = []

for group_name, words in WORD_GROUPS.items():

    with st.expander(group_name, expanded=True):

        for word in words:

            is_checked = word in st.session_state.selected_words

            checked = st.checkbox(
                word,
                value=is_checked,
                key=f"check_{word}"
            )

            if checked and word not in st.session_state.selected_words:
                st.session_state.selected_words.append(word)

            elif not checked and word in st.session_state.selected_words:
                st.session_state.selected_words.remove(word)

            # 15개 초과 선택 방지
            if checked and len(st.session_state.selected_words) > 15:

                st.session_state.selected_words.remove(word)

                st.session_state[f"check_{word}"] = False

                st.warning("최대 15개까지만 선택할 수 있습니다.")

                st.rerun()


selected_words = st.session_state.selected_words

word_count = len(selected_words)

col1, col2 = st.columns(2)

with col1:
    st.metric("선택한 단어", f"{word_count} / 15개")

with col2:
    if 5 <= word_count <= 15:
        st.success("선택 개수가 적절합니다.")
    else:
        st.warning("최소 5개, 최대 15개를 선택하세요.")


# ==================================================
# 10. 개인 소감 입력
# ==================================================

st.markdown(
    '<div class="section-title">📝 3. 나만의 경험과 소감</div>',
    unsafe_allow_html=True
)

personal_opinion = st.text_area(
    "개인 소감 (선택사항)",
    placeholder="예: 평소 어렵게 생각했던 인공지능에 대해 이해할 수 있었고, 실제 업무에도 활용할 수 있겠다는 생각이 들었다.",
    height=130
)


# ==================================================
# 11. 소감문 생성
# ==================================================

st.markdown("---")

generate_button = st.button(
    "✨ AI 소감문 생성하기",
    type="primary",
    use_container_width=True
)

if generate_button:

    if not API_KEY:

        st.error(
            "Gemini API 키를 찾지 못했습니다. "
            "Streamlit Secrets에 gemini_api가 정확히 설정되어 있는지 확인하세요."
        )

    elif not education_name.strip():

        st.warning("교육명을 입력해주세요.")

    elif not 5 <= word_count <= 15:

        st.warning("단어를 최소 5개, 최대 15개 선택해주세요.")

    else:

        try:

            with st.spinner(
                "🤖 Gemini AI가 소감문을 작성하고 있습니다..."
            ):

                result = generate_review(
                    education_name.strip(),
                    int(target_length),
                    selected_words,
                    personal_opinion
                )

            st.session_state.review_result = result
            st.session_state.review_education = education_name.strip()

            st.success("소감문 작성이 완료되었습니다! 🎉")

        except Exception as e:

            st.error("소감문 생성 중 오류가 발생했습니다.")

            st.exception(e)


# ==================================================
# 12. 생성 결과
# ==================================================

if "review_result" in st.session_state:

    review = st.session_state.review_result
    review_education = st.session_state.review_education

    st.markdown("---")

    st.markdown(
        '<div class="section-title">📖 4. 완성된 교육 소감문</div>',
        unsafe_allow_html=True
    )

    actual_length = count_characters(review)

    st.metric(
        "실제 글자 수 (공백 포함)",
        f"{actual_length:,}자"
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

        <p id="copyStatus" style="color:green;"></p>

        <script>
        const textToCopy = {copy_text};

        document.getElementById("copyBtn").onclick = async function() {{
            try {{
                await navigator.clipboard.writeText(textToCopy);
                document.getElementById("copyStatus").innerText =
                    "복사가 완료되었습니다!";
            }} catch(e) {{
                document.getElementById("copyStatus").innerText =
                    "자동 복사에 실패했습니다.";
            }}
        }};
        </script>
        """,
        height=75
    )

    # TXT 다운로드
    st.download_button(
        "📄 TXT 파일 다운로드",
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
            "📕 PDF 파일 다운로드",
            data=pdf_data,
            file_name="교육_소감문.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    except Exception as e:

        st.error("PDF 생성 중 오류가 발생했습니다.")

        st.exception(e)

    # 다시 생성
    st.markdown("---")

    if st.button(
        "🔄 새로운 소감문 다시 생성하기",
        use_container_width=True
    ):

        st.session_state.pop("review_result", None)
        st.session_state.pop("review_education", None)

        st.rerun()


# ==================================================
# 13. 하단
# ==================================================

st.markdown("---")

st.markdown("""
<div style="text-align:center;color:#888;font-size:13px;">
    ✨ AI Education Review Writer<br>
    Gemini AI 기반 교육 소감문 작성 서비스
</div>
""", unsafe_allow_html=True)
