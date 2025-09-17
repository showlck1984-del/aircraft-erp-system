import streamlit as st
import sqlite3
from database import get_connection

def is_admin():
    """현재 사용자가 관리자인지 확인"""
    if 'user' in st.session_state and st.session_state.user:
        return st.session_state.user[3] == 'admin'
    return False

def login():
    """로그인 페이지"""
    st.title("✈️ 항공기 정비 ERP 시스템")
    st.markdown("---")
    
    with st.form("login_form"):
        st.subheader("로그인")
        username = st.text_input("사용자명")
        password = st.text_input("비밀번호", type="password")
        submit_button = st.form_submit_button("로그인")
        
        if submit_button:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM users WHERE username = ? AND password = ?",
                (username, password)
            )
            user = cursor.fetchone()
            conn.close()
            
            if user:
                st.session_state.logged_in = True
                st.session_state.user = user
                
                # 로그인 시 모든 관련 캐시 및 상태 초기화
                keys_to_clear = []
                for key in st.session_state.keys():
                    if (key.startswith(('mandatory_tasks_', 'adsb_modifications_', 'refresh_', 'show_', 'current_', 'edit_', 'delete_', 'upload_', 'manage_', 'change_', 'complete_', 'add_')) or 
                        key in ['refresh_tasks', 'refresh_adsb', 'current_mp_aircraft', 'current_adsb_aircraft']):
                        keys_to_clear.append(key)
                
                for key in keys_to_clear:
                    del st.session_state[key]
                
                # 모든 refresh 플래그 초기화
                st.session_state['refresh_tasks'] = False
                st.session_state['refresh_adsb'] = False
                
                st.success("로그인 성공!")
                st.rerun()
            else:
                st.error("잘못된 사용자명 또는 비밀번호입니다.")

def logout():
    """로그아웃"""
    if st.button("로그아웃"):
        # 세션 상태 초기화
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

def check_login():
    """로그인 상태 확인"""
    if not st.session_state.get('logged_in', False):
        login()
        return False
    return True
