import streamlit as st
import pandas as pd
import os
from datetime import datetime, timedelta
import random

# --- 설정 및 상수 ---
DATA_FILE = "running_logs.csv"
GOAL_FILE = "user_goals.csv"

# 명언 리스트
QUOTES = [
    "🏃‍♀️ 멈추지 않는 이상, 얼마나 천천히 가는지는 중요하지 않아요. - 공자",
    "🔥 기적은 단 한 번의 훈련으로 일어나지 않습니다. 수천 번의 훈련으로 일어납니다.",
    "👟 신발 끈을 묶는 순간, 이미 당신은 이긴 것입니다.",
    "🌟 고통은 잠깐이지만, 포기의 후회는 영원합니다.",
    "🌬️ 바람을 가르는 느낌, 그게 바로 자유입니다.",
    "💪 어제의 나보다 딱 한 발자국만 더 나아가세요.",
]

# --- 함수 정의 ---

def load_data():
    """데이터 로드 (없으면 생성)"""
    if not os.path.exists(DATA_FILE):
        df = pd.DataFrame(columns=["User", "Date", "Distance", "Time", "Pace", "Timestamp"])
        df.to_csv(DATA_FILE, index=False)
    
    if not os.path.exists(GOAL_FILE):
        df_goals = pd.DataFrame(columns=["User", "Daily", "Weekly", "Monthly"])
        df_goals.to_csv(GOAL_FILE, index=False)

    return pd.read_csv(DATA_FILE), pd.read_csv(GOAL_FILE)

def save_log(user, date, distance, time, pace):
    """러닝 기록 저장"""
    df, _ = load_data()
    new_data = pd.DataFrame({
        "User": [user],
        "Date": [date],
        "Distance": [distance],
        "Time": [time],
        "Pace": [pace],
        "Timestamp": [datetime.now()]
    })
    df = pd.concat([df, new_data], ignore_index=True)
    df.to_csv(DATA_FILE, index=False)

def save_goal(user, daily, weekly, monthly):
    """목표 저장 (덮어쓰기)"""
    _, df_goals = load_data()
    
    # 기존 유저 목표 제거 후 새로 추가
    df_goals = df_goals[df_goals["User"] != user]
    new_goal = pd.DataFrame({
        "User": [user],
        "Daily": [daily],
        "Weekly": [weekly],
        "Monthly": [monthly]
    })
    df_goals = pd.concat([df_goals, new_goal], ignore_index=True)
    df_goals.to_csv(GOAL_FILE, index=False)

def get_user_goal(user):
    """유저 목표 가져오기"""
    _, df_goals = load_data()
    user_goal = df_goals[df_goals["User"] == user]
    if not user_goal.empty:
        return user_goal.iloc[0]
    return {"Daily": 0, "Weekly": 0, "Monthly": 0} # 기본값

def calculate_pace(distance, time_min):
    """페이스 계산 (분/km)"""
    if distance == 0: return "0'00\""
    total_seconds = time_min * 60
    seconds_per_km = total_seconds / distance
    mins = int(seconds_per_km // 60)
    secs = int(seconds_per_km % 60)
    return f"{mins}'{secs:02d}\""

# --- 메인 앱 로직 ---

st.set_page_config(page_title="두근두근 러닝 메이트", page_icon="🏃‍♀️", layout="centered")

# 세션 상태 초기화 (로그인 유지용)
if 'username' not in st.session_state:
    st.session_state['username'] = None

# 1. 로그인 화면 (이름 입력)
if st.session_state['username'] is None:
    st.title("🏃‍♂️동적 명상 러닝메이트")
    st.subheader("오늘도 달릴 준비 되셨나요?")
    st.markdown("---")
    
    # 이름 입력
    name_input = st.text_input("닉네임을 입력해주세요 (한 번 입력하면 기억할게요!)", placeholder="예: 바람의아들")
    
    if st.button("입장하기 🚀"):
        if name_input:
            st.session_state['username'] = name_input
            st.rerun()
        else:
            st.warning("닉네임을 입력해주세요!")

else:
    # 2. 메인 대시보드
    user = st.session_state['username']
    logs_df, _ = load_data()
    user_goals = get_user_goal(user)
    
    # 사이드바: 유저 정보 및 목표 설정
    with st.sidebar:
        st.header(f"반가워요, {user}님! 👋")
        if st.button("로그아웃"):
            st.session_state['username'] = None
            st.rerun()
        
        st.markdown("---")
        st.subheader("🎯 나의 목표 설정")
        with st.form("goal_form"):
            d_goal = st.number_input("일간 목표 (km)", value=float(user_goals["Daily"]), min_value=0.0, step=0.1)
            w_goal = st.number_input("주간 목표 (km)", value=float(user_goals["Weekly"]), min_value=0.0, step=1.0)
            m_goal = st.number_input("월간 목표 (km)", value=float(user_goals["Monthly"]), min_value=0.0, step=5.0)
            if st.form_submit_button("목표 저장 ✅"):
                save_goal(user, d_goal, w_goal, m_goal)
                st.success("목표가 업데이트 되었어요!")
                st.rerun()

    # 메인 헤더 & 명언
    st.title("🏃‍♀️ My Running Mate")
    st.info(f"💡 {random.choice(QUOTES)}")

    # 탭 구성
    tab1, tab2, tab3 = st.tabs(["📝 오늘의 기록", "📊 나의 통계", "🏆 명예의 전당"])

    # --- TAB 1: 기록 입력 ---
    with tab1:
        st.subheader("오늘 얼마나 달리셨나요?")
        
        with st.form("record_form"):
            col1, col2, col3 = st.columns(3)
            with col1:
                date = st.date_input("날짜", datetime.now())
            with col2:
                dist = st.number_input("거리 (km)", min_value=0.0, step=0.1, format="%.2f")
            with col3:
                time = st.number_input("시간 (분)", min_value=0.0, step=1.0, format="%.0f")
            
            pace_preview = calculate_pace(dist, time)
            st.markdown(f"**예상 페이스:** `{pace_preview}` /km")
            
            if st.form_submit_button("기록 저장하기 ✨"):
                if dist > 0:
                    save_log(user, date, dist, time, pace_preview)
                    st.balloons()
                    st.success("멋져요! 기록이 저장되었습니다. 💦")
                    
                    # 격려/칭찬 메시지 로직
                    today_str = str(date)
                    user_logs = logs_df[logs_df["User"] == user]
                    today_dist = user_logs[user_logs["Date"] == today_str]["Distance"].sum() + dist # 방금 입력한거 포함 계산 위해
                    
                    if user_goals["Daily"] > 0:
                        if today_dist >= user_goals["Daily"]:
                            st.success(f"🎉 와우! 일일 목표({user_goals['Daily']}km)를 달성했어요! 정말 대단해요!")
                        else:
                            remain = user_goals['Daily'] - today_dist
                            st.info(f"🔥 목표까지 {remain:.1f}km 남았어요. 조금만 더 힘내볼까요?")
                else:
                    st.error("거리를 입력해주세요!")

    # --- TAB 2: 나의 통계 ---
    with tab2:
        st.subheader(f"{user}님의 러닝 히스토리 📅")
        
        user_logs = logs_df[logs_df["User"] == user].copy()
        
        if not user_logs.empty:
            # 날짜순 정렬
            user_logs["Date"] = pd.to_datetime(user_logs["Date"])
            user_logs = user_logs.sort_values("Date", ascending=False)
            
            # 요약 지표
            total_dist = user_logs["Distance"].sum()
            total_time = user_logs["Time"].sum()
            avg_pace = calculate_pace(total_dist, total_time)
            
            m1, m2, m3 = st.columns(3)
            m1.metric("총 달린 거리", f"{total_dist:.1f} km", "누적")
            m2.metric("총 달린 시간", f"{total_time:.0f} 분")
            m3.metric("평균 페이스", avg_pace)
            
            # 최근 기록 테이블
            st.dataframe(
                user_logs[["Date", "Distance", "Time", "Pace"]].style.format({"Date": "{:%Y-%m-%d}", "Distance": "{:.2f} km", "Time": "{:.0f} 분"}),
                use_container_width=True
            )
            
            # 그래프 (간단한 라인 차트)
            st.line_chart(user_logs.set_index("Date")["Distance"])
            
        else:
            st.write("아직 기록이 없어요. 첫 발을 내디뎌 보세요! 🐣")

    # --- TAB 3: 명예의 전당 (커뮤니티) ---
    with tab3:
        st.subheader("🏆 누가누가 잘 달리나?")
        st.markdown("함께 달리는 러닝 메이트들의 기록입니다.")
        
        if not logs_df.empty:
            # 사용자별 총 거리 계산
            leaderboard = logs_df.groupby("User")["Distance"].sum().reset_index()
            leaderboard = leaderboard.sort_values("Distance", ascending=False)
            
            # 1. TOP 3 보여주기
            st.markdown("### 🥇 명예의 전당 (TOP 3)")
            col1, col2, col3 = st.columns(3)
            
            top3 = leaderboard.head(3).values.tolist() # [[User, Dist], ...]
            
            medals = ["🥇", "🥈", "🥉"]
            
            for i, (u_name, u_dist) in enumerate(top3):
                col_obj = [col1, col2, col3][i]
                with col_obj:
                    st.markdown(f"#### {medals[i]}")
                    st.markdown(f"**{u_name}**")
                    st.markdown(f"🏃 `{u_dist:.1f} km`")

            st.markdown("---")
            
            # 2. 전체 기록 보기 (다른 사람들)
            st.markdown("### 👀 모두의 기록")
            recent_logs = logs_df.sort_values("Timestamp", ascending=False).head(10) # 최근 10개만
            
            for idx, row in recent_logs.iterrows():
                st.markdown(f"🎈 **{row['User']}**님이 **{row['Date']}**에 `{row['Distance']}km`를 달렸어요! (페이스: {row['Pace']})")
                
        else:
            st.write("아직 등록된 러너가 없습니다. 1등이 될 기회! 🚀")

