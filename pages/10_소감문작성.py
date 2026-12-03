import streamlit as st
from google import genai
from google.genai import types

# 1. 페이지 기본 설정 (블리치 사신 보고서 컨셉)
st.set_page_config(
    page_title="호정 13대 임무 보고서 | 소감문 작성기",
    page_icon="⚔️",
    layout="wide"
)

# 2. 블리치 테마 커스텀 CSS (사패장 블랙 & 화이트 + 영압 포인트)
st.markdown("""
    <style>
    /* 전체 배경 및 기본 텍스트 */
    .stApp {
        background-color: #0E1117;
        color: #F0F2F6;
    }
    /* 메인 타이틀 스타일 */
    .bleach-title {
        font-size: 2.3rem;
        font-weight: 800;
        color: #FFFFFF;
        border-left: 6px solid #FF4B4B;
        padding-left: 15px;
        margin-bottom: 5px;
        letter-spacing: -0.5px;
    }
    .bleach-subtitle {
        font-size: 1rem;
        color: #A0AAB5;
        margin-bottom: 25px;
        padding-left: 21px;
    }
    /* 카테고리 헤더 스타일 */
    .category-box {
        background-color: #1A1F2B;
        border: 1px solid #2E3748;
        border-left: 4px solid #38BDF8;
        padding: 10px 15px;
        border-radius: 5px;
        margin-top: 15px;
        margin-bottom: 10px;
        font-weight: bold;
        color: #E2E8F0;
    }
    /* 버튼 스타일 (만해 발동 느낌) */
    div.stButton > button:first-child {
        background: linear-gradient(90deg, #1E293B 0%, #0F172A 100%);
        color: #38BDF8;
        border: 1px solid #38BDF8;
        font-weight: bold;
        font-size: 1.1rem;
        padding: 0.6rem 1.2rem;
        border-radius: 6px;
        transition: all 0.3s ease;
        width: 100%;
    }
    div.stButton > button:first-child:hover {
        background: #38BDF8;
        color: #0F172A;
        box-shadow: 0 0 15px rgba(56, 189, 248, 0.6);
    }
    </style>
""", unsafe_allow_html=True)

# 3. 헤더 영역
st.markdown('<div class="bleach-title">⚔️ 정령정 교육 이수 보고서 (소감문 작성기)</div>', unsafe_allow_html=True)
st.markdown('<div class="bleach-subtitle">영압(핵심 키워드)을 결집하여 격조 높은 소감문을 연성하십시오.</div>', unsafe_allow_html=True)

# 4. 30개 핵심 표현 데이터 구조화
PHRASES_DATA = {
    "1. 도입 및 시작할 때 (기대감, 설렘)": [
        "설레는 마음으로: 처음 시작할 때는 설렘과 함께 약간의 긴장감이 앞섰습니다.",
        "배움에 대한 갈증: 평소 관심이 많았던 분야였기에 큰 기대를 안고 참여하게 되었습니다.",
        "새로운 도전: 낯선 환경에 발을 내딛는 것이 쉽지는 않았지만 의미 있는 도전이었습니다.",
        "기회의 소중함: 이렇게 뜻깊은 자리에 함께할 수 있게 되어 진심으로 영광입니다.",
        "막막함에서 확신으로: 처음에는 막막한 기분이 들었지만 시간이 지날수록 확신이 생겼습니다."
    ],
    "2. 과정과 경험을 회상할 때 (배움, 어려움 극복)": [
        "이론에서 실전으로: 책으로만 접하던 지식을 직접 몸으로 부딪히며 체득할 수 있었습니다.",
        "시야의 확장: 이전에는 미처 보지 못했던 새로운 관점과 시각을 얻게 되었습니다.",
        "시행착오의 가치: 여러 번의 시행착오를 겪으며 문제 해결 능력을 기를 수 있었습니다.",
        "협업의 중요성: 혼자서는 해내기 어려운 일도 함께 힘을 모으니 가능해졌습니다.",
        "소통의 힘: 서로 다른 생각을 가진 사람들과 소통하며 배려하는 법을 배웠습니다.",
        "한계 돌파: 스스로 정해두었던 한계를 뛰어넘는 값진 경험을 했습니다.",
        "깊이 있는 이해: 단순한 지식을 넘어 그 안에 담긴 본질적인 가치를 깨달았습니다.",
        "집중과 몰입: 시간 가는 줄 모르고 온전히 몰입할 수 있었던 소중한 순간이었습니다.",
        "작은 성취감: 크고 작은 미션들을 하나씩 완수해 내며 큰 성취감을 느꼈습니다.",
        "열정의 재발견: 식어가던 제 안의 열정을 다시 한번 뜨겁게 지필 수 있었습니다."
    ],
    "3. 성찰과 내면의 변화를 표현할 때 (깨달음, 성장)": [
        "스스로를 돌아보는 계기: 지나온 시간을 되돌아보며 나 자신을 객관적으로 성찰할 수 있었습니다.",
        "태도의 변화: 결과를 두려워하기보다 과정 자체를 즐길 줄 아는 태도를 갖게 되었습니다.",
        "감사함의 발견: 당연하게 여겼던 일상과 주변의 도움에 깊이 감사하게 되었습니다.",
        "자신감 회복: '나도 할 수 있다'는 긍정적인 믿음과 자신감을 얻었습니다.",
        "성장의 발판: 이번 경험은 제가 한 단계 더 성숙해지는 튼튼한 발판이 되었습니다.",
        "가치관의 정립: 앞으로 어떤 방향으로 나아가야 할지 명확한 기준이 생겼습니다.",
        "책임감의 무게: 맡은 바 역할에 최선을 다하는 책임감의 중요성을 절감했습니다."
    ],
    "4. 마무리 및 다짐을 전할 때 (감사, 향후 계획)": [
        "아쉬움과 뿌듯함: 끝을 맺으려니 아쉬움이 남지만 그만큼 뿌듯한 마음이 큽니다.",
        "감사의 인사: 아낌없는 조언과 격려를 보내주신 모든 분께 진심으로 감사드립니다.",
        "일상으로의 적용: 오늘 배운 소중한 가치들을 일상생활 속에서도 꾸준히 실천하겠습니다.",
        "새로운 시작: 이번 활동은 끝이 아니라 더 큰 성장을 향한 새로운 시작이라고 생각합니다.",
        "지속적인 노력: 안주하지 않고 끊임없이 배우고 발전하는 사람이 되겠습니다.",
        "선한 영향력: 제가 받은 긍정적인 에너지를 주변 사람들에게도 나누어 주고 싶습니다.",
        "소중한 추억: 제 인생에서 오랫동안 잊지 못할 소중한 기억으로 남을 것입니다.",
        "변함없는 응원: 함께했던 모든 분의 앞날에 늘 밝고 희망찬 일만 가득하기를 응원합니다."
    ]
}

# 5. 메인 화면 레이아웃 분할 (좌측: 입력 및 선택 / 우측: 결과 출력)
col1, col2 = st.columns([1.1, 1], gap="large")

with col1:
    st.subheader("📋 1. 기본 정보 및 영압(키워드) 선택")
    
    # 교육명 및 목표 글자수 입력
    sub_col1, sub_col2 = st.columns([2, 1])
    with sub_col1:
        edu_title = st.text_input("임무명 (교육명)", placeholder="예: 2026 신입 사원 역량 강화 워크숍")
    with sub_col2:
        target_length = st.number_input("목표 글자수 (공백 포함)", min_value=200, max_value=3000, value=700, step=50)

    # 사용자 개인 소감 입력
    user_note = st.text_area(
        "개인 소감 메모 (선택 사항)",
        placeholder="교육 중 특별히 기억에 남았던 에피소드, 강사님 성함, 느낀 점 등을 자유롭게 적어주세요.",
        height=100
    )

    st.markdown("---")
    st.markdown("#### 🗡️ 2. 핵심 표현 선택 (최소 5개 ~ 최대 20개)")
    
    selected_phrases = []
    
    # 카테고리별 Expander로 깔끔하게 체크박스 배치
    for category, items in PHRASES_DATA.items():
        with st.expander(category, expanded=(category.startswith("1."))):
            for item in items:
                keyword, desc = item.split(": ", 1)
                if st.checkbox(f"**{keyword}** - {desc}", key=item):
                    selected_phrases.append(item)

    # 실시간 선택 개수 카운터 및 상태 표시
    count = len(selected_phrases)
    if count < 5:
        st.warning(f"⚠️ 현재 **{count}개** 선택됨 (최소 **5개** 이상 선택해야 해방할 수 있습니다.)")
    elif count > 20:
        st.error(f"🚨 현재 **{count}개** 선택됨 (최대 **20개**까지만 선택 가능합니다. {count - 20}개를 해제해 주세요.)")
    else:
        st.success(f"✅ 현재 **{count}개** 선택됨 (영압 안정화 완료! 작성 가능)")

    # 생성 버튼
    generate_btn = st.button("⚡ 만해(卍解) : 소감문 연성하기")

with col2:
    st.subheader("📜 3. 완성된 소감문")
    
    if generate_btn:
        # 유효성 검사
        if not edu_title.strip():
            st.error("임무명(교육명)을 입력해 주십시오.")
        elif count < 5 or count > 20:
            st.error("핵심 표현은 최소 5개에서 최대 20개 사이로 선택해야 합니다.")
        elif "gemini_api" not in st.secrets:
            st.error("스트림릿 Secrets에 `gemini_api` 키가 설정되어 있지 않습니다.")
        else:
            with st.spinner("영압을 집중하여 소감문을 작성하는 중입니다..."):
                try:
                    # Gemini 클라이언트 초기화
                    client = genai.Client(api_key=st.secrets["gemini_api"])
                    
                    # 선택된 표현 리스트 포맷팅
                    formatted_phrases = "\n".join([f"- {p}" for p in selected_phrases])
                    
                    # 프롬프트 구성 (진지하고 격식 있으며 열정적인 보고서/소감문 톤)
                    prompt = f"""
                    당신은 뛰어난 문장력을 갖춘 전문 에디터입니다. 
                    사용자가 제공한 교육명, 개인 메모, 그리고 선택한 핵심 표현들을 자연스럽게 엮어 완성도 높은 한국어 교육 소감문을 작성해 주세요.

                    [작성 조건]
                    1. 교육명: {edu_title}
                    2. 목표 글자수: 공백 포함 약 {target_length}자 내외 (목표 글자수에 최대한 가깝게 분량을 조절할 것)
                    3. 문체 및 분위기: 진중하고 격식 있으면서도 배움에 대한 열정과 감사가 느껴지는 정중한 경어체('~습니다', '~했습니다') 사용. (※ 주의: 애니메이션 용어나 오글거리는 중2병식 말투는 절대 쓰지 말고, 실제 학교나 기업에 제출해도 손색없는 세련된 공식 소감문으로 작성할 것)
                    4. 구성: 도입(기대감) -> 본론(과정과 배움, 내면의 성찰) -> 결론(감사 및 향후 다짐)의 논리적인 문단 흐름을 갖출 것.
                    5. 필수 반영 요소: 아래 선택된 핵심 표현들의 의미와 문맥이 글 전반에 자연스럽게 녹아들도록 작성할 것.

                    [사용자 개인 소감 메모]
                    {user_note if user_note.strip() else "없음"}

                    [선택된 핵심 표현 ({count}개)]
                    {formatted_phrases}

                    위 조건을 바탕으로 소감문 본문만 깔끔하게 출력해 주세요. 제목이나 부가 설명은 생략하세요.
                    """

                    # Gemini API 호출
                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            temperature=0.7,
                        )
                    )
                    
                    # 세션 상태에 결과 저장
                    st.session_state["generated_essay"] = response.text.strip()
                    
                except Exception as e:
                    st.error(f"소감문 생성 중 오류가 발생했습니다: {e}")

    # 결과 출력 영역
    if "generated_essay" in st.session_state:
        essay_text = st.session_state["generated_essay"]
        
        # 수정 가능한 텍스트 에어리어 제공
        edited_essay = st.text_area(
            "생성된 소감문 (직접 수정 가능)",
            value=essay_text,
            height=420,
            key="essay_output"
        )
        
        # 실시간 글자수 표시
        char_with_space = len(edited_essay)
        char_no_space = len(edited_essay.replace(" ", "").replace("\n", ""))
        st.info(f"📊 **현재 글자수:** 공백 포함 **{char_with_space}자** / 공백 제외 **{char_no_space}자** (목표: {target_length}자)")
        
        # 편의 기능: 다운로드 및 복사 안내
        dl_col1, dl_col2 = st.columns(2)
        with dl_col1:
            st.download_button(
                label="💾 텍스트 파일(.txt)로 다운로드",
                data=edited_essay,
                file_name=f"{edu_title if edu_title else '교육'}_소감문.txt",
                mime="text/plain",
                use_container_width=True
            )
        with dl_col2:
            with st.popover("📋 클립보드 복사하기", use_container_width=True):
                st.caption("우측 상단의 복사 아이콘을 클릭하세요.")
                st.code(edited_essay, language=None)
    else:
        st.markdown("""
        <div style="background-color: #1A1F2B; border: 1px dashed #38BDF8; border-radius: 8px; padding: 40px; text-align: center; color: #94A3B8; margin-top: 20px;">
            좌측에서 <b>교육명</b>을 입력하고 <b>핵심 표현 5~20개</b>를 선택한 뒤,<br>
            <b>[만해(卍解) : 소감문 연성하기]</b> 버튼을 눌러주세요.
        </div>
        """, unsafe_allow_html=True)
