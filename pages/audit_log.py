import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from database import get_audit_logs, get_user_info
from utils.language import get_text
from auth import is_admin

def audit_log_page():
    """감사 로그 페이지"""
    st.title("📋 감사 로그")
    st.markdown("---")
    
    # 관리자 권한 확인
    if not is_admin():
        st.error("관리자만 접근 가능합니다.")
        return
    
    # 필터 옵션
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        table_filter = st.selectbox(
            "테이블 필터",
            options=["전체"] + [
                "aircraft", "maintenance_history", "certificates", "weight_balance",
                "maintenance_programs", "mandatory_tasks", "adsb_modifications",
                "equipment_configuration", "mel_items", "fdr_cvr_status",
                "emergency_equipment", "software_security", "column_settings"
            ],
            key="audit_table_filter"
        )
    
    with col2:
        action_filter = st.selectbox(
            "작업 필터",
            options=["전체", "INSERT", "UPDATE", "DELETE"],
            key="audit_action_filter"
        )
    
    with col3:
        days_filter = st.selectbox(
            "기간 필터",
            options=["전체", "1일", "7일", "30일", "90일"],
            key="audit_days_filter"
        )
    
    with col4:
        limit_filter = st.selectbox(
            "표시 개수",
            options=[50, 100, 200, 500],
            key="audit_limit_filter"
        )
    
    # 필터 적용
    table_name = None if table_filter == "전체" else table_filter
    action = None if action_filter == "전체" else action_filter
    
    # 날짜 필터 적용
    if days_filter != "전체":
        days = int(days_filter.replace("일", ""))
        start_date = datetime.now() - timedelta(days=days)
        # 날짜 필터는 SQL 쿼리에서 처리
    else:
        start_date = None
    
    # 감사 로그 조회
    logs = get_audit_logs(table_name=table_name, limit=limit_filter)
    
    if logs:
        # 데이터프레임으로 변환
        df = pd.DataFrame(logs, columns=[
            'ID', '테이블명', '레코드ID', '작업', '필드명', '이전값', '새값',
            '사용자ID', '사용자명', 'IP주소', 'User Agent', '작업시간'
        ])
        
        # 날짜 필터 적용
        if start_date:
            df['작업시간'] = pd.to_datetime(df['작업시간'])
            df = df[df['작업시간'] >= start_date]
        
        # 액션 필터 적용
        if action:
            df = df[df['작업'] == action]
        
        # 정렬
        df = df.sort_values('작업시간', ascending=False)
        
        # 표시
        st.markdown(f"### 📊 감사 로그 ({len(df)}개 항목)")
        
        # 요약 통계
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("총 로그", len(df))
        
        with col2:
            insert_count = len(df[df['작업'] == 'INSERT'])
            st.metric("추가", insert_count)
        
        with col3:
            update_count = len(df[df['작업'] == 'UPDATE'])
            st.metric("수정", update_count)
        
        with col4:
            delete_count = len(df[df['작업'] == 'DELETE'])
            st.metric("삭제", delete_count)
        
        st.markdown("---")
        
        # 상세 로그 표시
        st.markdown("### 📋 상세 로그")
        
        # 컬럼 선택
        display_columns = st.multiselect(
            "표시할 컬럼 선택",
            options=df.columns.tolist(),
            default=['작업시간', '사용자명', '테이블명', '작업', '필드명', '이전값', '새값'],
            key="audit_display_columns"
        )
        
        if display_columns:
            st.dataframe(df[display_columns], use_container_width=True)
        
        # 검색 기능
        st.markdown("### 🔍 검색")
        search_term = st.text_input("검색어 입력", key="audit_search")
        
        if search_term:
            # 모든 텍스트 컬럼에서 검색
            text_columns = df.select_dtypes(include=['object']).columns
            mask = df[text_columns].astype(str).apply(
                lambda x: x.str.contains(search_term, case=False, na=False)
            ).any(axis=1)
            filtered_df = df[mask]
            
            if not filtered_df.empty:
                st.dataframe(filtered_df[display_columns], use_container_width=True)
            else:
                st.info("검색 결과가 없습니다.")
        
        # 내보내기 기능
        st.markdown("### 📤 내보내기")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("CSV 다운로드", key="audit_csv_download"):
                csv = df.to_csv(index=False, encoding='utf-8-sig')
                st.download_button(
                    label="CSV 파일 다운로드",
                    data=csv,
                    file_name=f"audit_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        
        with col2:
            if st.button("Excel 다운로드", key="audit_excel_download"):
                # Excel 다운로드를 위한 임시 파일 생성
                import io
                output = io.BytesIO()
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    df.to_excel(writer, index=False, sheet_name='감사로그')
                output.seek(0)
                
                st.download_button(
                    label="Excel 파일 다운로드",
                    data=output.getvalue(),
                    file_name=f"audit_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
    
    else:
        st.info("감사 로그가 없습니다.")
    
    # 실시간 새로고침
    if st.button("새로고침", key="audit_refresh"):
        st.rerun()

def show_record_audit_log(table_name, record_id):
    """특정 레코드의 감사 로그 표시"""
    logs = get_audit_logs(table_name=table_name, record_id=record_id, limit=50)
    
    if logs:
        st.markdown("### 📋 변경 이력")
        
        df = pd.DataFrame(logs, columns=[
            'ID', '테이블명', '레코드ID', '작업', '필드명', '이전값', '새값',
            '사용자ID', '사용자명', 'IP주소', 'User Agent', '작업시간'
        ])
        
        # 최신순 정렬
        df = df.sort_values('작업시간', ascending=False)
        
        # 간단한 표시
        for _, log in df.iterrows():
            with st.expander(f"{log['작업시간']} - {log['작업']} by {log['사용자명']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**필드:** {log['필드명'] or 'N/A'}")
                    st.write(f"**이전값:** {log['이전값'] or 'N/A'}")
                
                with col2:
                    st.write(f"**새값:** {log['새값'] or 'N/A'}")
                    st.write(f"**IP:** {log['IP주소'] or 'N/A'}")
    else:
        st.info("변경 이력이 없습니다.")
