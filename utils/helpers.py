import streamlit as st
import pandas as pd
from datetime import datetime, date

def format_date(date_value):
    """날짜 포맷팅"""
    if pd.isna(date_value) or date_value is None:
        return "정보 없음"
    if isinstance(date_value, str):
        return date_value
    return date_value.strftime("%Y-%m-%d")

def format_number(number_value, decimal_places=2):
    """숫자 포맷팅"""
    if pd.isna(number_value) or number_value is None:
        return "정보 없음"
    return f"{number_value:.{decimal_places}f}"

def format_text(text_value):
    """텍스트 포맷팅"""
    if pd.isna(text_value) or text_value is None:
        return "정보 없음"
    return str(text_value)

def create_metric_card(title, value, delta=None, delta_color="normal"):
    """메트릭 카드 생성"""
    st.metric(title, value, delta, delta_color)

def create_info_card(title, content, color="#1f77b4"):
    """정보 카드 생성"""
    st.markdown(f"""
    <div style="
        border: 2px solid {color};
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        background-color: #f8f9fa;
    ">
        <h4 style="margin: 0; color: {color};">{title}</h4>
        <p style="margin: 10px 0 0 0; color: #666;">{content}</p>
    </div>
    """, unsafe_allow_html=True)

def create_success_card(title, content):
    """성공 카드 생성"""
    create_info_card(title, content, "#2ca02c")

def create_warning_card(title, content):
    """경고 카드 생성"""
    create_info_card(title, content, "#ff7f0e")

def create_error_card(title, content):
    """오류 카드 생성"""
    create_info_card(title, content, "#d62728")

def calculate_days_until_expiry(expiry_date):
    """만료일까지 남은 일수 계산"""
    if pd.isna(expiry_date) or expiry_date is None:
        return None
    
    if isinstance(expiry_date, str):
        try:
            expiry_date = datetime.strptime(expiry_date, "%Y-%m-%d").date()
        except:
            return None
    
    today = date.today()
    delta = expiry_date - today
    return delta.days

def get_expiry_status(expiry_date, warning_days=30):
    """만료 상태 반환"""
    days_until = calculate_days_until_expiry(expiry_date)
    
    if days_until is None:
        return "정보 없음", "normal"
    elif days_until < 0:
        return "만료됨", "inverse"
    elif days_until <= warning_days:
        return f"{days_until}일 남음", "off"
    else:
        return f"{days_until}일 남음", "normal"

def clear_cache_for_aircraft(aircraft_id):
    """특정 항공기의 캐시 삭제"""
    cache_keys_to_clear = [key for key in st.session_state.keys() 
                          if key.startswith(('mandatory_tasks_', 'task_stats_', 
                                           'adsb_modifications_', 'adsb_stats_')) 
                          and f"_{aircraft_id}" in key]
    for key in cache_keys_to_clear:
        del st.session_state[key]
