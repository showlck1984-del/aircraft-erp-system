import streamlit as st
from auth import is_admin
from utils.language import get_text

def main_dashboard():
    """메인 대시보드"""
    st.title(f"🏠 {get_text('dashboard')}")
    st.markdown("---")
    
    # 사용자 정보 표시
    if 'user' in st.session_state and st.session_state.user:
        user_role = st.session_state.user[3]
        st.info(f"{get_text('login')}: {st.session_state.user[1]} ({user_role})")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown(f"""
        <div style="
            border: 2px solid #1f77b4;
            border-radius: 10px;
            padding: 20px;
            margin: 10px 0;
            background-color: #f0f8ff;
        ">
            <h3 style="margin: 0; color: #1f77b4;">✈️ {get_text('aircraft_manager')}</h3>
            <p style="margin: 10px 0 0 0; color: #666;">항공기 정보, 정비이력, 증명서, 중량평형, 정비프로그램, AD/SB 관리</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button(get_text('aircraft_manager'), key="aircraft_manager_btn", use_container_width=True):
            st.session_state.current_page = "aircraft_manager"
            st.rerun()
    
    with col2:
        st.markdown(f"""
        <div style="
            border: 2px solid #ff7f0e;
            border-radius: 10px;
            padding: 20px;
            margin: 10px 0;
            background-color: #fff8f0;
        ">
            <h3 style="margin: 0; color: #ff7f0e;">🔧 {get_text('maintenance_manager')}</h3>
            <p style="margin: 10px 0 0 0; color: #666;">정비 계획, 작업 관리, 부품 관리, 정비 보고서</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button(get_text('maintenance_manager'), key="maintenance_manager_btn", use_container_width=True):
            st.session_state.current_page = "maintenance_manager"
            st.rerun()
    
    with col3:
        if is_admin():
            st.markdown("""
            <div style="
                border: 2px solid #2ca02c;
                border-radius: 10px;
                padding: 20px;
                margin: 10px 0;
                background-color: #f0fff0;
            ">
                <h3 style="margin: 0; color: #2ca02c;">⚙️ {get_text('column_manager')}</h3>
                <p style="margin: 10px 0 0 0; color: #666;">테이블 컬럼 표시 설정 관리</p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button(get_text('column_manager'), key="column_management_btn", use_container_width=True):
                st.session_state.current_page = "column_management"
                st.rerun()
        else:
            st.markdown("""
            <div style="
                border: 2px solid #d62728;
                border-radius: 10px;
                padding: 20px;
                margin: 10px 0;
                background-color: #fff0f0;
            ">
                <h3 style="margin: 0; color: #d62728;">📊 보고서</h3>
                <p style="margin: 10px 0 0 0; color: #666;">정비 보고서 및 통계</p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("보고서", key="reports_btn", use_container_width=True):
                st.session_state.current_page = "reports"
                st.rerun()
    
    with col5:
        if is_admin():
            st.markdown(f"""
            <div style="
                border: 2px solid #9467bd;
                border-radius: 10px;
                padding: 20px;
                margin: 10px 0;
                background-color: #f8f0ff;
            ">
                <h3 style="margin: 0; color: #9467bd;">📋 감사 로그</h3>
                <p style="margin: 10px 0 0 0; color: #666;">데이터 변경 이력 추적</p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("감사 로그", key="audit_log_btn", use_container_width=True):
                st.session_state.current_page = "audit_log"
                st.rerun()
        else:
            st.markdown(f"""
            <div style="
                border: 2px solid #d62728;
                border-radius: 10px;
                padding: 20px;
                margin: 10px 0;
                background-color: #fff0f0;
            ">
                <h3 style="margin: 0; color: #d62728;">🔒 접근 제한</h3>
                <p style="margin: 10px 0 0 0; color: #666;">관리자만 접근 가능</p>
            </div>
            """, unsafe_allow_html=True)
    
    # 시스템 정보
    st.markdown("---")
    st.markdown("### 📋 시스템 정보")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info("**버전:** 1.0.0")
    with col2:
        st.info("**데이터베이스:** SQLite")
    with col3:
        st.info("**프레임워크:** Streamlit")
