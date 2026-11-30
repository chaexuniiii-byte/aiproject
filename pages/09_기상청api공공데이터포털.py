
import streamlit as st
import requests
import random
import html
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import unquote

# =========================================================
# 1. 기본 설정
# =========================================================

st.set_page_config(
    page_title="우리 동네 날씨",
    page_icon="🌤️",
    layout="wide"
)

KST = ZoneInfo("Asia/Seoul")

API_URL = (
    "https://apis.data.go.kr/1360000/"
    "VilageFcstInfoService_2.0"
)

# =========================================================
# 2. 지역별 기상청 격자 좌표
# =========================================================

REGIONS = {
    "서울특별시": {
        "종로구": (60, 127), "중구": (60, 127),
        "용산구": (60, 126), "성동구": (61, 127),
        "광진구": (62, 126), "동대문구": (61, 127),
        "중랑구": (62, 128), "성북구": (61, 127),
        "강북구": (61, 128), "도봉구": (61, 129),
        "노원구": (61, 129), "은평구": (59, 128),
        "서대문구": (59, 127), "마포구": (59, 127),
        "양천구": (58, 126), "강서구": (58, 126),
        "구로구": (58, 125), "금천구": (59, 124),
        "영등포구": (58, 126), "동작구": (59, 125),
        "관악구": (59, 125), "서초구": (61, 125),
        "강남구": (61, 126), "송파구": (62, 126),
        "강동구": (62, 126)
    },

    "부산광역시": {
        "중구": (97, 74), "서구": (97, 74),
        "동구": (98, 75), "영도구": (98, 74),
        "부산진구": (97, 75), "동래구": (98, 76),
        "남구": (98, 75), "북구": (96, 76),
        "해운대구": (99, 75), "사하구": (96, 74),
        "금정구": (98, 77), "강서구": (96, 76),
        "연제구": (98, 76), "수영구": (99, 75),
        "사상구": (96, 75), "기장군": (100, 77)
    },

    "대구광역시": {
        "중구": (89, 90), "동구": (90, 91),
        "서구": (88, 90), "남구": (89, 90),
        "북구": (89, 91), "수성구": (89, 90),
        "달서구": (87, 89), "달성군": (86, 88),
        "군위군": (91, 106)
    },

    "인천광역시": {
        "중구": (54, 125), "동구": (54, 125),
        "미추홀구": (54, 124), "연수구": (55, 123),
        "남동구": (56, 124), "부평구": (55, 125),
        "계양구": (56, 126), "서구": (55, 126),
        "강화군": (51, 130), "옹진군": (54, 124)
    },

    "광주광역시": {
        "동구": (60, 74), "서구": (59, 74),
        "남구": (59, 73), "북구": (59, 75),
        "광산구": (57, 74)
    },

    "대전광역시": {
        "동구": (68, 100), "중구": (68, 100),
        "서구": (67, 100), "유성구": (67, 101),
        "대덕구": (68, 101)
    },

    "울산광역시": {
        "중구": (102, 84), "남구": (102, 84),
        "동구": (104, 83), "북구": (103, 85),
        "울주군": (101, 83)
    },

    "세종특별자치시": {
        "세종시": (66, 103)
    },

    "경기도": {
        "수원시": (60, 121), "성남시": (63, 124),
        "의정부시": (61, 130), "안양시": (59, 123),
        "부천시": (57, 125), "광명시": (58, 125),
        "평택시": (62, 114), "동두천시": (61, 134),
        "안산시": (58, 121), "고양시": (57, 128),
        "과천시": (60, 124), "구리시": (62, 127),
        "남양주시": (64, 128), "오산시": (62, 118),
        "시흥시": (57, 123), "군포시": (59, 122),
        "의왕시": (60, 122), "하남시": (64, 126),
        "용인시": (64, 119), "파주시": (56, 131),
        "이천시": (68, 121), "안성시": (65, 115),
        "김포시": (55, 128), "화성시": (57, 119),
        "광주시": (65, 123), "양주시": (61, 131),
        "포천시": (64, 134), "여주시": (71, 121),
        "연천군": (61, 138), "가평군": (69, 133),
        "양평군": (69, 125)
    },

    "강원특별자치도": {
        "춘천시": (73, 134), "원주시": (76, 122),
        "강릉시": (92, 131), "동해시": (97, 127),
        "태백시": (95, 119), "속초시": (87, 141),
        "삼척시": (98, 125), "홍천군": (75, 130),
        "횡성군": (77, 125), "영월군": (86, 119),
        "평창군": (84, 123), "정선군": (89, 123),
        "철원군": (65, 139), "화천군": (72, 139),
        "양구군": (77, 139), "인제군": (80, 138),
        "고성군": (85, 145), "양양군": (88, 138)
    },

    "충청북도": {
        "청주시": (69, 106), "충주시": (76, 114),
        "제천시": (81, 118), "보은군": (73, 103),
        "옥천군": (71, 99), "영동군": (74, 97),
        "증평군": (71, 110), "진천군": (68, 111),
        "괴산군": (74, 111), "음성군": (72, 113),
        "단양군": (84, 115)
    },

    "충청남도": {
        "천안시": (63, 110), "공주시": (63, 102),
        "보령시": (54, 100), "아산시": (60, 110),
        "서산시": (51, 110), "논산시": (62, 97),
        "계룡시": (65, 99), "당진시": (54, 112),
        "금산군": (69, 95), "부여군": (59, 99),
        "서천군": (55, 94), "청양군": (57, 103),
        "홍성군": (55, 106), "예산군": (58, 107),
        "태안군": (48, 109)
    },

    "전북특별자치도": {
        "전주시": (63, 89), "군산시": (56, 92),
        "익산시": (60, 91), "정읍시": (58, 83),
        "남원시": (68, 80), "김제시": (59, 88),
        "완주군": (63, 89), "진안군": (68, 88),
        "무주군": (72, 93), "장수군": (70, 85),
        "임실군": (66, 84), "순창군": (63, 79),
        "고창군": (56, 80), "부안군": (56, 87)
    },

    "전라남도": {
        "목포시": (50, 67), "여수시": (73, 66),
        "순천시": (70, 70), "나주시": (56, 71),
        "광양시": (73, 70), "담양군": (61, 78),
        "곡성군": (66, 77), "구례군": (69, 75),
        "고흥군": (66, 62), "보성군": (62, 66),
        "화순군": (61, 72), "장흥군": (59, 64),
        "강진군": (57, 63), "해남군": (54, 61),
        "영암군": (56, 66), "무안군": (52, 71),
        "함평군": (51, 72), "영광군": (52, 77),
        "장성군": (57, 77), "완도군": (57, 56),
        "진도군": (48, 59), "신안군": (50, 66)
    },

    "경상북도": {
        "포항시": (102, 94), "경주시": (100, 91),
        "김천시": (80, 96), "안동시": (91, 106),
        "구미시": (84, 96), "영주시": (89, 111),
        "영천시": (95, 93), "상주시": (81, 102),
        "문경시": (81, 106), "경산시": (91, 90),
        "의성군": (90, 101), "청송군": (96, 103),
        "영양군": (97, 108), "영덕군": (102, 103),
        "청도군": (91, 86), "고령군": (83, 87),
        "성주군": (83, 91), "칠곡군": (85, 93),
        "예천군": (86, 107), "봉화군": (90, 113),
        "울진군": (102, 115), "울릉군": (127, 127)
    },

    "경상남도": {
        "창원시": (90, 77), "진주시": (81, 75),
        "통영시": (87, 68), "사천시": (80, 71),
        "김해시": (95, 77), "밀양시": (92, 83),
        "거제시": (90, 69), "양산시": (97, 79),
        "의령군": (83, 78), "함안군": (86, 77),
        "창녕군": (87, 83), "고성군": (85, 71),
        "남해군": (77, 68), "하동군": (74, 73),
        "산청군": (76, 72), "함양군": (74, 82),
        "거창군": (77, 86), "합천군": (81, 84)
    },

    "제주특별자치도": {
        "제주시": (53, 38),
        "서귀포시": (52, 33)
    }
}


# =========================================================
# 3. API 인증키
# =========================================================

try:
    API_KEY = unquote(str(st.secrets["kma_api"]).strip())
except Exception:
    st.error(
        "API 인증키를 찾을 수 없습니다. "
        "Streamlit Cloud → Settings → Secrets에서 "
        "kma_api를 확인해주세요."
    )
    st.stop()


# =========================================================
# 4. 기상청 API 공통 요청
# =========================================================

def request_weather(endpoint, params):

    request_params = {
        **params,
        "serviceKey": API_KEY,
        "pageNo": 1,
        "numOfRows": 1000,
        "dataType": "JSON"
    }

    try:
        response = requests.get(
            f"{API_URL}/{endpoint}",
            params=request_params,
            timeout=20
        )

        response.raise_for_status()

        try:
            data = response.json()
        except ValueError:
            raise Exception(
                "API 응답을 JSON으로 읽을 수 없습니다. "
                "인증키와 API 활용 신청 상태를 확인해주세요."
            )

        header = data.get("response", {}).get("header", {})

        if header.get("resultCode") != "00":
            raise Exception(
                header.get("resultMsg", "기상청 API 오류")
            )

        return (
            data.get("response", {})
            .get("body", {})
            .get("items", {})
            .get("item", [])
        )

    except requests.exceptions.Timeout:
        raise Exception("기상청 API 응답 시간이 초과되었습니다.")

    except requests.exceptions.RequestException as e:
        raise Exception(f"기상청 서버 연결 오류: {e}")


# =========================================================
# 5. API 발표시각 계산
# =========================================================

def get_ncst_time():

    now = datetime.now(KST)

    if now.minute < 10:
        now -= timedelta(hours=1)

    return now.replace(
        minute=0,
        second=0,
        microsecond=0
    )


def get_fcst_time():

    now = datetime.now(KST)

    hours = [2, 5, 8, 11, 14, 17, 20, 23]

    for hour in reversed(hours):

        base = now.replace(
            hour=hour,
            minute=0,
            second=0,
            microsecond=0
        )

        if now >= base + timedelta(minutes=10):
            return base

    yesterday = now - timedelta(days=1)

    return yesterday.replace(
        hour=23,
        minute=0,
        second=0,
        microsecond=0
    )


# =========================================================
# 6. 현재 실황 데이터
# =========================================================

@st.cache_data(ttl=600)
def get_current_weather(nx, ny, api_key):

    base = get_ncst_time()

    items = request_weather(
        "getUltraSrtNcst",
        {
            "base_date": base.strftime("%Y%m%d"),
            "base_time": base.strftime("%H%M"),
            "nx": nx,
            "ny": ny
        }
    )

    result = {}

    for item in items:
        result[item["category"]] = item["obsrValue"]

    return result


# =========================================================
# 7. 단기예보 데이터
# =========================================================

@st.cache_data(ttl=1800)
def get_forecast(nx, ny, api_key):

    base = get_fcst_time()

    items = request_weather(
        "getVilageFcst",
        {
            "base_date": base.strftime("%Y%m%d"),
            "base_time": base.strftime("%H%M"),
            "nx": nx,
            "ny": ny
        }
    )

    result = {}

    for item in items:

        key = (
            item["fcstDate"],
            item["fcstTime"],
            item["category"]
        )

        result[key] = item["fcstValue"]

    return result


# =========================================================
# 8. 예보값 검색
# =========================================================

def forecast_value(data, date, time, category):

    key = (
        date.strftime("%Y%m%d"),
        time,
        category
    )

    return data.get(key, None)


def nearest_forecast(data, category):

    now = datetime.now(KST)
    candidates = []

    for (date_str, time_str, cat), value in data.items():

        if cat != category:
            continue

        try:
            dt = datetime.strptime(
                date_str + time_str,
                "%Y%m%d%H%M"
            ).replace(tzinfo=KST)

            candidates.append((abs((dt - now).total_seconds()), value))

        except ValueError:
            continue

    if not candidates:
        return None

    candidates.sort(key=lambda x: x[0])

    return candidates[0][1]


# =========================================================
# 9. 날씨 상태 판정
# =========================================================

def weather_status(pty, sky, temp):

    pty = str(pty or "0")
    sky = str(sky or "1")

    if pty in ["3", "7"]:
        return "snow"

    if pty in ["2", "6"]:
        return "snow" if temp <= 1 else "rain"

    if pty in ["1", "4", "5"]:
        return "rain"

    if sky == "4":
        return "cloudy"

    if sky == "3":
        return "cloudy"

    return "sunny"


def weather_description(weather):

    descriptions = {
        "sunny": ("☀️", "맑음"),
        "cloudy": ("☁️", "구름 많음 / 흐림"),
        "rain": ("🌧️", "비"),
        "snow": ("❄️", "눈")
    }

    return descriptions.get(
        weather,
        ("🌤️", "날씨 정보 없음")
    )


def precipitation_text(value):

    if value is None:
        return "정보 없음"

    if str(value) == "강수없음":
        return "없음"

    return str(value)


# =========================================================
# 10. 최고 / 최저 기온
# =========================================================

def get_high_low(data, day):

    date_str = day.strftime("%Y%m%d")

    high = None
    low = None
    temperatures = []

    for (d, t, category), value in data.items():

        if d != date_str:
            continue

        if category == "TMX":
            try:
                high = float(value)
            except ValueError:
                pass

        elif category == "TMN":
            try:
                low = float(value)
            except ValueError:
                pass

        elif category == "TMP":
            try:
                temperatures.append(float(value))
            except ValueError:
                pass

    # 최고 / 최저 발표 자료가 아직 없으면
    # 시간별 예보값으로 보완
    if high is None and temperatures:
        high = max(temperatures)

    if low is None and temperatures:
        low = min(temperatures)

    return high, low


# =========================================================
# 11. 날씨별 눈사람 상태
# =========================================================

def get_snowman_state(weather, temp):

    if weather == "snow":

        if temp <= 0:
            return "alive", "눈이 와서 신나요! ☃️"

        return "melting", "눈이 오지만 조금 따뜻해요."

    if weather == "rain":

        return "melting", "비를 맞아 녹고 있어요..."

    if temp >= 15:

        return "melted", "앗! 거의 다 녹아버렸어요!"

    if temp >= 8:

        return "melting", "너무 따뜻해서 녹고 있어요."

    if weather == "sunny" and temp >= 3:

        return "melting", "햇빛이 따뜻해요."

    return "alive", "아직 튼튼하게 살아 있어요!"


# =========================================================
# 12. 사실적인 눈사람 SVG
# =========================================================

def make_snowman(state):

    if state == "melted":

        return """
        <svg viewBox="0 0 180 150" width="100%" height="100%">
            <defs>
                <radialGradient id="water">
                    <stop offset="0%" stop-color="#d8f5ff"/>
                    <stop offset="75%" stop-color="#82cbe9"/>
                    <stop offset="100%" stop-color="#468cb4"/>
                </radialGradient>
            </defs>

            <ellipse cx="90" cy="115" rx="67" ry="17"
                fill="url(#water)" opacity="0.85"/>

            <path d="M40 112 Q90 96 140 112"
                fill="none" stroke="#eafaff" stroke-width="3"/>

            <path d="M91 91 L116 72 L125 77 Z"
                fill="#ed8b36"/>

            <circle cx="67" cy="105" r="5" fill="#292929"/>
            <circle cx="83" cy="99" r="3" fill="#292929"/>

            <text x="90" y="35" text-anchor="middle"
                font-size="15" fill="#5d8fa8">
                녹아버렸어요...
            </text>
        </svg>
        """

    return """
    <svg class="snowman-svg"
         viewBox="0 0 180 240"
         width="100%" height="100%">

    <defs>

        <radialGradient id="snowGradient"
            cx="30%" cy="22%" r="80%">
            <stop offset="0%" stop-color="#ffffff"/>
            <stop offset="48%" stop-color="#edf6fa"/>
            <stop offset="82%" stop-color="#c7d9e4"/>
            <stop offset="100%" stop-color="#8ea8b9"/>
        </radialGradient>

        <radialGradient id="faceGradient"
            cx="35%" cy="25%" r="80%">
            <stop offset="0%" stop-color="#ffffff"/>
            <stop offset="75%" stop-color="#e6f0f4"/>
            <stop offset="100%" stop-color="#b4c8d5"/>
        </radialGradient>

        <linearGradient id="carrotGradient"
            x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#ffcf62"/>
            <stop offset="50%" stop-color="#f18a25"/>
            <stop offset="100%" stop-color="#bd4d12"/>
        </linearGradient>

        <linearGradient id="scarfGradient"
            x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stop-color="#e34e55"/>
            <stop offset="100%" stop-color="#8e172e"/>
        </linearGradient>

        <filter id="snowShadow">
            <feGaussianBlur stdDeviation="3"/>
        </filter>

        <filter id="snowTexture">
            <feTurbulence type="fractalNoise"
                baseFrequency="0.7"
                numOctaves="2"
                seed="4"/>
            <feColorMatrix type="saturate" values="0"/>
            <feComponentTransfer>
                <feFuncA type="table"
                    tableValues="0 0.12"/>
            </feComponentTransfer>
        </filter>

    </defs>

    <ellipse cx="90" cy="226" rx="57" ry="8"
        fill="#65849b" opacity="0.3"
        filter="url(#snowShadow)"/>

    <!-- 팔 -->
    <path d="M48 125 L23 101 L14 89"
        fill="none" stroke="#725039"
        stroke-width="5" stroke-linecap="round"/>

    <path d="M132 125 L156 99 L164 83"
        fill="none" stroke="#725039"
        stroke-width="5" stroke-linecap="round"/>

    <path d="M14 89 L9 78 M14 89 L25 80"
        stroke="#725039" stroke-width="3"
        stroke-linecap="round"/>

    <!-- 몸통 -->
    <circle cx="90" cy="164" r="53"
        fill="url(#snowGradient)"
        stroke="#b8ccd7" stroke-width="1.5"/>

    <circle cx="90" cy="164" r="53"
        fill="#ffffff" filter="url(#snowTexture)"
        opacity="0.6"/>

    <!-- 가운데 -->
    <circle cx="90" cy="104" r="39"
        fill="url(#snowGradient)"
        stroke="#b8ccd7" stroke-width="1.5"/>

    <!-- 목도리 -->
    <path d="M54 91 Q90 105 126 91
             L127 102 Q90 117 53 103 Z"
        fill="url(#scarfGradient)"/>

    <path d="M112 100 L124 143 L109 147 L99 105 Z"
        fill="#b72d40"/>

    <path d="M115 115 L122 143"
        stroke="#f4a0a5" stroke-width="2"/>

    <!-- 얼굴 -->
    <circle cx="90" cy="49" r="29"
        fill="url(#faceGradient)"
        stroke="#b8ccd7" stroke-width="1.5"/>

    <!-- 모자 -->
    <path d="M64 29 L116 29 L110 12 L71 12 Z"
        fill="#273e56"/>

    <rect x="62" y="26" width="57" height="8"
        rx="4" fill="#d9e6ed"/>

    <circle cx="91" cy="8" r="8"
        fill="#c9dbe5"/>

    <!-- 눈 -->
    <ellipse cx="79" cy="47" rx="3.5" ry="4.5"
        fill="#202e38"/>

    <ellipse cx="101" cy="47" rx="3.5" ry="4.5"
        fill="#202e38"/>

    <circle cx="80" cy="45" r="1.2" fill="white"/>
    <circle cx="102" cy="45" r="1.2" fill="white"/>

    <!-- 코 -->
    <path d="M89 54 L118 62 L90 66 Z"
        fill="url(#carrotGradient)"
        stroke="#c86a1c" stroke-width="0.8"/>

    <!-- 입 -->
    <path d="M82 74 Q90 80 99 74"
        fill="none" stroke="#704b3c"
        stroke-width="2.5" stroke-linecap="round"/>

    <!-- 단추 -->
    <circle cx="90" cy="130" r="4" fill="#303d48"/>
    <circle cx="90" cy="150" r="4" fill="#303d48"/>
    <circle cx="90" cy="170" r="4" fill="#303d48"/>

    <!-- 눈 질감 하이라이트 -->
    <ellipse cx="68" cy="36" rx="8" ry="4"
        fill="white" opacity="0.55"/>

    <ellipse cx="63" cy="149" rx="11" ry="6"
        fill="white" opacity="0.4"/>

    <circle cx="53" cy="173" r="3"
        fill="#ffffff" opacity="0.6"/>

    </svg>
    """


# =========================================================
# 13. 화면 디자인 CSS
# =========================================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        180deg,
        #eaf5ff 0%,
        #f6fbff 55%,
        #ffffff 100%
    );
    transition: background 2s;
}

.block-container {
    position: relative;
    z-index: 2;
    padding-top: 2rem;
    padding-bottom: 7rem;
}

.main-title {
    font-size: 38px;
    font-weight: 900;
    color: #174b75;
    text-align: center;
    margin-bottom: 5px;
}

.subtitle {
    text-align: center;
    color: #63809a;
    font-size: 15px;
    margin-bottom: 30px;
}

.weather-main {
    border-radius: 30px;
    padding: 30px;
    text-align: center;
    color: white;
    box-shadow: 0 15px 35px rgba(35, 78, 110, 0.18);
    margin: 20px 0;
    backdrop-filter: blur(10px);
}

.weather-location {
    font-size: 20px;
    font-weight: 700;
}

.weather-icon {
    font-size: 70px;
    margin: 12px;
}

.weather-temperature {
    font-size: 76px;
    font-weight: 900;
    line-height: 1.2;
}

.weather-condition {
    font-size: 23px;
    margin-top: 10px;
}

.weather-highlow {
    font-size: 20px;
    margin-top: 20px;
}

.section-title {
    font-size: 25px;
    font-weight: 900;
    color: #194e78;
    margin-top: 25px;
    margin-bottom: 12px;
}

.forecast-card {
    background: rgba(255,255,255,0.92);
    border: 1px solid #dceaf5;
    border-radius: 23px;
    padding: 18px 13px;
    box-shadow: 0 7px 22px rgba(30,70,100,0.07);
    height: 100%;
}

.forecast-heading {
    font-size: 21px;
    font-weight: 900;
    color: #214f74;
    text-align: center;
    margin-bottom: 15px;
}

.forecast-time {
    background: #f2f8fd;
    border-radius: 16px;
    padding: 13px 8px;
    margin-bottom: 12px;
    text-align: center;
}

.forecast-period {
    font-size: 15px;
    font-weight: 800;
    color: #315b7c;
}

.forecast-icon {
    font-size: 33px;
    margin: 5px;
}

.forecast-temp {
    font-size: 25px;
    font-weight: 900;
    color: #245e91;
}

.forecast-condition {
    font-size: 13px;
    color: #617d95;
    margin-bottom: 8px;
}

.forecast-info {
    font-size: 12px;
    line-height: 2;
    color: #45647e;
    text-align: left;
    border-top: 1px solid #dce8f2;
    padding-top: 7px;
}

.weather-scene {
    position: fixed;
    inset: 0;
    overflow: hidden;
    pointer-events: none;
    z-index: 1;
}

.particle {
    position: absolute;
    top: -30px;
    pointer-events: none;
}

.rain-drop {
    width: 2px;
    height: 23px;
    border-radius: 5px;
    background: linear-gradient(
        transparent,
        rgba(85,170,225,0.8)
    );
    animation: rainFall linear infinite;
}

.snow-flake {
    color: white;
    text-shadow: 0 0 7px #86bde4;
    animation: snowFall linear infinite;
}

@keyframes rainFall {
    0% {
        transform: translateY(-5vh);
        opacity: 0;
    }
    15% {
        opacity: 0.8;
    }
    100% {
        transform: translateY(110vh);
        opacity: 0.1;
    }
}

@keyframes snowFall {
    0% {
        transform: translate(0, -5vh) rotate(0deg);
        opacity: 0;
    }
    15% {
        opacity: 1;
    }
    50% {
        transform: translate(35px, 50vh) rotate(180deg);
    }
    100% {
        transform: translate(-20px, 110vh) rotate(360deg);
        opacity: 0.2;
    }
}

.sun-decoration {
    position: absolute;
    right: 12%;
    top: 12%;
    font-size: 75px;
    animation: sunGlow 4s infinite;
    filter: drop-shadow(0 0 22px #ffd36a);
}

@keyframes sunGlow {
    0%, 100% {
        transform: scale(0.95);
        opacity: 0.65;
    }
    50% {
        transform: scale(1.08);
        opacity: 1;
    }
}

.cloud-decoration {
    position: absolute;
    top: 12%;
    font-size: 65px;
    opacity: 0.35;
    animation: cloudMove 35s linear infinite;
}

@keyframes cloudMove {
    from { transform: translateX(-150px); }
    to { transform: translateX(110vw); }
}

/* 실제 눈사람 마스코트 */
.snowman-widget {
    position: fixed;
    width: 95px;
    height: 145px;
    right: 18px;
    bottom: 18px;
    z-index: 10;
    pointer-events: none;
    text-align: center;
    filter: drop-shadow(0 5px 8px rgba(0,0,0,0.17));
}

.snowman-svg {
    animation: snowmanMove 3s ease-in-out infinite;
    transform-origin: 50% 90%;
}

@keyframes snowmanMove {
    0%, 100% { transform: rotate(-2deg) translateY(0); }
    50% { transform: rotate(2deg) translateY(-4px); }
}

.snowman-widget.melting .snowman-svg {
    animation: snowmanMelt 9s ease-in-out infinite alternate;
}

@keyframes snowmanMelt {
    0% {
        transform: scaleY(1);
        filter: brightness(1);
    }
    100% {
        transform: scaleY(0.78);
        filter: brightness(1.05);
    }
}

.snowman-message {
    background: rgba(255,255,255,0.95);
    border-radius: 12px;
    padding: 5px 7px;
    color: #42657e;
    font-size: 10px;
    font-weight: 700;
    white-space: nowrap;
    box-shadow: 0 3px 10px rgba(0,0,0,0.1);
}

[data-testid="stMetric"] {
    background: white;
    border-radius: 16px;
    padding: 15px;
    border: 1px solid #e1edf5;
}

@media (max-width: 650px) {
    .main-title {
        font-size: 28px;
    }
    .weather-temperature {
        font-size: 58px;
    }
    .snowman-widget {
        width: 70px;
        height: 110px;
        right: 5px;
        bottom: 5px;
        opacity: 0.9;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 14. 날씨 애니메이션 화면 출력
# =========================================================

def show_weather_effect(weather):

    particles = ""

    if weather == "rain":

        for i in range(65):

            left = random.randint(0, 100)
            delay = random.uniform(0, 3)
            duration = random.uniform(0.8, 1.8)

            particles += f"""
            <div class="particle rain-drop"
                style="
                left:{left}%;
                animation-delay:-{delay:.2f}s;
                animation-duration:{duration:.2f}s;
                ">
            </div>
            """

    elif weather == "snow":

        for i in range(45):

            left = random.randint(0, 100)
            delay = random.uniform(0, 8)
            duration = random.uniform(5, 11)
            size = random.randint(9, 23)

            particles += f"""
            <div class="particle snow-flake"
                style="
                left:{left}%;
                font-size:{size}px;
                animation-delay:-{delay:.2f}s;
                animation-duration:{duration:.2f}s;
                ">
                ❄
            </div>
            """

    decoration = ""

    if weather == "sunny":
        decoration = '<div class="sun-decoration">☀️</div>'

    elif weather == "cloudy":
        decoration = """
        <div class="cloud-decoration">☁️</div>
        <div class="cloud-decoration"
            style="top:24%;animation-delay:-15s;">
            ☁️
        </div>
        """

    st.markdown(
        f"""
        <div class="weather-scene">
            {decoration}
            {particles}
        </div>
        """,
        unsafe_allow_html=True
    )


def show_snowman(state, message):

    svg = make_snowman(state)

    css_class = "melting" if state == "melting" else ""

    st.markdown(
        f"""
        <div class="snowman-widget {css_class}">
            {svg}
            <div class="snowman-message">
                {html.escape(message)}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# =========================================================
# 15. 메인 화면
# =========================================================

st.markdown(
    '<div class="main-title">🌤️ 우리 동네 날씨</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    '기상청이 알려주는 실시간 날씨와 3일 예보'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-title">📍 지역 선택</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:

    sido = st.selectbox(
        "시·도",
        list(REGIONS.keys())
    )

with col2:

    sigungu = st.selectbox(
        "시·군·구",
        list(REGIONS[sido].keys())
    )

nx, ny = REGIONS[sido][sigungu]

st.caption(f"선택한 지역: {sido} {sigungu}")

# =========================================================
# 16. 새로고침
# =========================================================

if st.button("🔄 최신 날씨 다시 가져오기", use_container_width=True):

    st.cache_data.clear()
    st.rerun()


# =========================================================
# 17. API 데이터 불러오기
# =========================================================

with st.spinner("🌤️ 기상청 날씨 데이터를 불러오는 중입니다..."):

    try:

        current = get_current_weather(nx, ny, API_KEY)
        forecast = get_forecast(nx, ny, API_KEY)

    except Exception as e:

        st.error(f"날씨 데이터를 가져오지 못했습니다.\n\n{e}")

        st.info(
            "공공데이터포털에서 기상청 단기예보 조회서비스의 "
            "활용 신청 상태와 인증키를 확인해주세요."
        )

        st.stop()


# =========================================================
# 18. 현재 기온 및 날씨 상태 계산
# =========================================================

now = datetime.now(KST)
today = now.date()

try:
    current_temp = float(current["T1H"])
except (KeyError, ValueError):
    st.error("현재 기온 자료가 없습니다. 잠시 후 다시 시도해주세요.")
    st.stop()

current_humidity = current.get("REH", "-")
current_wind = current.get("WSD", "-")
current_rain = current.get("RN1", "-")

current_pty = current.get("PTY", "0")

# 현재 시간과 가까운 예보에서 하늘 상태 가져오기
current_sky = nearest_forecast(forecast, "SKY") or "1"

# 현재 관측 강수 형태와 예보 하늘 상태를 결합
weather = weather_status(
    current_pty,
    current_sky,
    current_temp
)

icon, description = weather_description(weather)

# 오늘 최고 / 최저
high, low = get_high_low(forecast, today)

high_text = f"{high:.1f}" if high is not None else "자료 없음"
low_text = f"{low:.1f}" if low is not None else "자료 없음"

# 눈사람 상태
snowman_state, snowman_message = get_snowman_state(
    weather,
    current_temp
)

# 배경색
backgrounds = {
    "sunny": "linear-gradient(180deg,#b7e4ff,#f4fbff 65%,#ffffff)",
    "cloudy": "linear-gradient(180deg,#aebdca,#e9f0f5 65%,#ffffff)",
    "rain": "linear-gradient(180deg,#506e8b,#b6c9d9 65%,#f0f5f9)",
    "snow": "linear-gradient(180deg,#789fbd,#dcecf8 65%,#ffffff)"
}

st.markdown(
    f"""
    <style>
    .stApp {{
        background: {backgrounds[weather]} !important;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# 날씨 애니메이션
show_weather_effect(weather)

# 눈사람 출력
show_snowman(snowman_state, snowman_message)


# =========================================================
# 19. 오늘의 날씨 메인 카드
# =========================================================

st.markdown(
    f"""
    <div class="weather-main"
         style="
         background:linear-gradient(
             135deg,
             {'#f4b74e,#f9d68c' if weather == 'sunny' else
              '#657d94,#a9bdcf' if weather == 'cloudy' else
              '#345b83,#78a8cc' if weather == 'rain' else
              '#5b8eb7,#b8d9f0'}
         );
         ">

        <div class="weather-location">
            📍 {sido} {sigungu}
        </div>

        <div class="weather-icon">
            {icon}
        </div>

        <div class="weather-temperature">
            {current_temp:.1f}℃
        </div>

        <div class="weather-condition">
            {description}
        </div>

        <div class="weather-highlow">
            최고 {high_text}℃　
            <span style="opacity:0.6">|</span>
            최저 {low_text}℃
        </div>

        <div style="margin-top:20px;font-size:14px;opacity:0.9;">
            관측 기준: {now.strftime("%Y년 %m월 %d일 %H:%M")}
        </div>

    </div>
    """,
    unsafe_allow_html=True
)


# =========================================================
# 20. 현재 날씨 상세 정보
# =========================================================

st.markdown(
    '<div class="section-title">🌡️ 현재 날씨 상세 정보</div>',
    unsafe_allow_html=True
)

m1, m2, m3, m4 = st.columns(4)

m1.metric("현재 기온", f"{current_temp:.1f}℃")

m2.metric(
    "습도",
    f"{current_humidity}%"
)

m3.metric(
    "풍속",
    f"{current_wind} m/s"
)

m4.metric(
    "1시간 강수량",
    f"{current_rain} mm"
)


# =========================================================
# 21. 3일 예보 카드
# =========================================================

st.markdown("---")

st.markdown(
    '<div class="section-title">📅 앞으로 3일간의 날씨</div>',
    unsafe_allow_html=True
)

st.caption(
    "매일 아침 06시 · 정오 12시 · 저녁 18시 예보를 확인하세요."
)

days = [
    today,
    today + timedelta(days=1),
    today + timedelta(days=2)
]

time_slots = [
    ("아침", "0600"),
    ("정오", "1200"),
    ("저녁", "1800")
]

day_columns = st.columns(3)

for index, day in enumerate(days):

    if index == 0:
        day_title = "오늘"
    elif index == 1:
        day_title = "내일"
    else:
        day_title = "모레"

    with day_columns[index]:

        st.markdown(
            '<div class="forecast-card">',
            unsafe_allow_html=True
        )

        st.markdown(
            f"""
            <div class="forecast-heading">
                {day_title}<br>
                <span style="font-size:14px;font-weight:500;">
                    {day.strftime("%m월 %d일")}
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )

        for period, time_code in time_slots:

            temp_value = forecast_value(
                forecast, day, time_code, "TMP"
            )

            sky_value = forecast_value(
                forecast, day, time_code, "SKY"
            )

            pty_value = forecast_value(
                forecast, day, time_code, "PTY"
            )

            pop_value = forecast_value(
                forecast, day, time_code, "POP"
            )

            pcp_value = forecast_value(
                forecast, day, time_code, "PCP"
            )

            reh_value = forecast_value(
                forecast, day, time_code, "REH"
            )

            wsd_value = forecast_value(
                forecast, day, time_code, "WSD"
            )

            # 해당 시간의 날씨 판단
            slot_temp = None

            try:
                slot_temp = float(temp_value)
            except (ValueError, TypeError):
                slot_temp = current_temp

            slot_weather = weather_status(
                pty_value,
                sky_value,
                slot_temp
            )

            slot_icon, slot_description = weather_description(
                slot_weather
            )

            if temp_value is None:
                temp_display = "자료 없음"
            else:
                temp_display = f"{temp_value}℃"

            pop_display = (
                f"{pop_value}%"
                if pop_value is not None
                else "자료 없음"
            )

            pcp_display = precipitation_text(pcp_value)

            reh_display = (
                f"{reh_value}%"
                if reh_value is not None
                else "자료 없음"
            )

            wsd_display = (
                f"{wsd_value} m/s"
                if wsd_value is not None
                else "자료 없음"
            )

            # 과거 시간 표시
            slot_datetime = datetime.strptime(
                day.strftime("%Y%m%d") + time_code,
                "%Y%m%d%H%M"
            ).replace(tzinfo=KST)

            past_text = ""

            if slot_datetime < now - timedelta(minutes=90):
                past_text = (
                    '<div style="font-size:11px;color:#8799a8;">'
                    '이미 지난 시간'
                    '</div>'
                )

            st.markdown(
                f"""
                <div class="forecast-time">

                    <div class="forecast-period">
                        {period} · {time_code[:2]}시
                    </div>

                    <div class="forecast-icon">
                        {slot_icon}
                    </div>

                    <div class="forecast-temp">
                        {temp_display}
                    </div>

                    <div class="forecast-condition">
                        {slot_description}
                    </div>

                    {past_text}

                    <div class="forecast-info">
                        🌧️ 강수확률 : {pop_display}<br>
                        💧 강수량 : {pcp_display}<br>
                        💦 습도 : {reh_display}<br>
                        💨 풍속 : {wsd_display}
                    </div>

                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )


# =========================================================
# 22. 마무리 안내
# =========================================================

st.markdown("---")

st.info(
    "🌤️ 기상청 공공데이터포털의 단기예보 및 "
    "초단기실황 자료를 활용합니다. "
    "날씨 정보는 기상청 발표 시각에 따라 달라질 수 있습니다."
)

st.caption(
    "DATA SOURCE : 기상청 단기예보 조회서비스 2.0"
)

st.caption(
    "눈사람의 녹는 모습은 실제 눈사람의 물리적 변화를 "
    "그대로 측정한 것이 아니라 기온과 날씨에 따른 시각적 연출입니다."
)

