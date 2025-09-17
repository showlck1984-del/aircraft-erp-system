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
        # 카드 스타일 적용
        st.markdown(f"""
        <div style="
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 24px;
            margin: 10px 0;
            background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            text-align: left;
            border-left: 4px solid #1f77b4;
        " onmouseover="this.style.backgroundColor='#f1f3f4'; this.style.transform='translateY(-2px)'; this.style.boxShadow='0 4px 16px rgba(0,0,0,0.12)'; this.style.borderLeftColor='#0d5aa7'" 
           onmouseout="this.style.backgroundColor='#ffffff'; this.style.transform='translateY(0px)'; this.style.boxShadow='0 2px 8px rgba(0,0,0,0.08)'; this.style.borderLeftColor='#1f77b4'">
            <h3 style="margin: 0; color: #1f77b4; font-size: 18px; font-weight: 600;">{get_text('aircraft_manager')}</h3>
            <p style="margin: 12px 0 0 0; color: #666; font-size: 14px; line-height: 1.4;">항공기 정보, 정비이력, 증명서, 중량평형, 정비프로그램, AD/SB 관리</p>
            <p style="margin: 12px 0 0 0; color: #1f77b4; font-size: 12px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px;">클릭하여 이동</p>
        </div>
        """, unsafe_allow_html=True)
        
        # 카드 전체를 클릭 가능한 버튼으로 만들기
        if st.button("항공기 관리자", key="aircraft_manager_card", help="항공기 관리자 페이지로 이동", width='stretch'):
            st.session_state.current_page = "aircraft_manager"
            st.rerun()
    
    with col2:
        # 카드 스타일 적용
        st.markdown(f"""
        <div style="
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 24px;
            margin: 10px 0;
            background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
            cursor: pointer;
            transition: all 0.3s ease;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            text-align: left;
            border-left: 4px solid #ff7f0e;
        " onmouseover="this.style.backgroundColor='#f1f3f4'; this.style.transform='translateY(-2px)'; this.style.boxShadow='0 4px 16px rgba(0,0,0,0.12)'; this.style.borderLeftColor='#e66a00'" 
           onmouseout="this.style.backgroundColor='#ffffff'; this.style.transform='translateY(0px)'; this.style.boxShadow='0 2px 8px rgba(0,0,0,0.08)'; this.style.borderLeftColor='#ff7f0e'">
            <h3 style="margin: 0; color: #ff7f0e; font-size: 18px; font-weight: 600;">{get_text('maintenance_manager')}</h3>
            <p style="margin: 12px 0 0 0; color: #666; font-size: 14px; line-height: 1.4;">정비 계획, 작업 관리, 부품 관리, 정비 보고서</p>
            <p style="margin: 12px 0 0 0; color: #ff7f0e; font-size: 12px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px;">클릭하여 이동</p>
        </div>
        """, unsafe_allow_html=True)
        
        # 카드 전체를 클릭 가능한 버튼으로 만들기
        if st.button("정비 관리자", key="maintenance_manager_card", help="정비 관리자 페이지로 이동", width='stretch'):
            st.session_state.current_page = "maintenance_manager"
            st.rerun()
    
    with col3:
        if is_admin():
            # 카드 스타일 적용
            st.markdown(f"""
            <div style="
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 24px;
                margin: 10px 0;
                background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
                cursor: pointer;
                transition: all 0.3s ease;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08);
                text-align: left;
                border-left: 4px solid #2ca02c;
            " onmouseover="this.style.backgroundColor='#f1f3f4'; this.style.transform='translateY(-2px)'; this.style.boxShadow='0 4px 16px rgba(0,0,0,0.12)'; this.style.borderLeftColor='#1e7e34'" 
               onmouseout="this.style.backgroundColor='#ffffff'; this.style.transform='translateY(0px)'; this.style.boxShadow='0 2px 8px rgba(0,0,0,0.08)'; this.style.borderLeftColor='#2ca02c'">
                <h3 style="margin: 0; color: #2ca02c; font-size: 18px; font-weight: 600;">{get_text('column_manager')}</h3>
                <p style="margin: 12px 0 0 0; color: #666; font-size: 14px; line-height: 1.4;">테이블 컬럼 표시 설정 관리</p>
                <p style="margin: 12px 0 0 0; color: #2ca02c; font-size: 12px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px;">클릭하여 이동</p>
            </div>
            """, unsafe_allow_html=True)
            
            # 카드 전체를 클릭 가능한 버튼으로 만들기
            if st.button("컬럼 관리", key="column_manager_card", help="컬럼 관리 페이지로 이동", width='stretch'):
                st.session_state.current_page = "column_management"
                st.rerun()
        else:
            # 카드 스타일 적용
            st.markdown("""
            <div style="
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 24px;
                margin: 10px 0;
                background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
                cursor: pointer;
                transition: all 0.3s ease;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08);
                text-align: left;
                border-left: 4px solid #d62728;
            " onmouseover="this.style.backgroundColor='#f1f3f4'; this.style.transform='translateY(-2px)'; this.style.boxShadow='0 4px 16px rgba(0,0,0,0.12)'; this.style.borderLeftColor='#b91c1c'" 
               onmouseout="this.style.backgroundColor='#ffffff'; this.style.transform='translateY(0px)'; this.style.boxShadow='0 2px 8px rgba(0,0,0,0.08)'; this.style.borderLeftColor='#d62728'">
                <h3 style="margin: 0; color: #d62728; font-size: 18px; font-weight: 600;">보고서</h3>
                <p style="margin: 12px 0 0 0; color: #666; font-size: 14px; line-height: 1.4;">정비 보고서 및 통계</p>
                <p style="margin: 12px 0 0 0; color: #d62728; font-size: 12px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px;">클릭하여 이동</p>
            </div>
            """, unsafe_allow_html=True)
            
            # 카드 전체를 클릭 가능한 버튼으로 만들기
            if st.button("보고서", key="reports_card", help="보고서 페이지로 이동", width='stretch'):
                st.session_state.current_page = "reports"
                st.rerun()
    
    with col5:
        if is_admin():
            # 카드 스타일 적용
            st.markdown(f"""
            <div style="
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                padding: 24px;
                margin: 10px 0;
                background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
                cursor: pointer;
                transition: all 0.3s ease;
                box-shadow: 0 2px 8px rgba(0,0,0,0.08);
                text-align: left;
                border-left: 4px solid #9467bd;
            " onmouseover="this.style.backgroundColor='#f1f3f4'; this.style.transform='translateY(-2px)'; this.style.boxShadow='0 4px 16px rgba(0,0,0,0.12)'; this.style.borderLeftColor='#7c3aed'" 
               onmouseout="this.style.backgroundColor='#ffffff'; this.style.transform='translateY(0px)'; this.style.boxShadow='0 2px 8px rgba(0,0,0,0.08)'; this.style.borderLeftColor='#9467bd'">
                <h3 style="margin: 0; color: #9467bd; font-size: 18px; font-weight: 600;">감사 로그</h3>
                <p style="margin: 12px 0 0 0; color: #666; font-size: 14px; line-height: 1.4;">데이터 변경 이력 추적</p>
                <p style="margin: 12px 0 0 0; color: #9467bd; font-size: 12px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px;">클릭하여 이동</p>
            </div>
            """, unsafe_allow_html=True)
            
            # 카드 전체를 클릭 가능한 버튼으로 만들기
            if st.button("감사 로그", key="audit_log_card", help="감사 로그 페이지로 이동", width='stretch'):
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
