import streamlit as st
import pandas as pd
from database import get_table_columns, add_column_to_table, delete_column_from_table, fetch_data

def column_management():
    """컬럼 관리 페이지 (관리자 전용)"""
    st.subheader("⚙️ 컬럼 관리")
    st.markdown("---")
    
    # 관리자 권한 확인
    if not st.session_state.get('user') or st.session_state.user[3] != 'admin':
        st.error("관리자만 접근할 수 있습니다.")
        return
    
    # 테이블 선택
    st.write("**관리할 테이블을 선택하세요:**")
    table_options = ["aircraft", "maintenance_history", "time_replacement_parts"]
    selected_table = st.selectbox("테이블 선택", table_options, key="table_selector")
    
    if selected_table:
        st.markdown(f"### 📋 {selected_table} 테이블 컬럼 관리")
        
        # 현재 컬럼 정보 표시
        columns = get_table_columns(selected_table)
        if columns:
            st.write("**현재 컬럼 목록:**")
            col_df = pd.DataFrame(columns, columns=['순번', '컬럼명', '데이터타입', 'NOT NULL', '기본값', 'PRIMARY KEY'])
            st.dataframe(col_df, use_container_width=True)
        
        # 컬럼 추가
        st.markdown("---")
        st.subheader("➕ 컬럼 추가")
        
        with st.form("add_column_form"):
            col1, col2 = st.columns(2)
            with col1:
                new_column_name = st.text_input("새 컬럼명", key="new_column_name")
            with col2:
                column_type_options = ["TEXT", "INTEGER", "REAL", "DATE", "TIMESTAMP", "BLOB"]
                new_column_type = st.selectbox("데이터 타입", column_type_options, key="new_column_type")
            
            if st.form_submit_button("컬럼 추가", type="primary"):
                if new_column_name:
                    success, message = add_column_to_table(selected_table, new_column_name, new_column_type)
                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
                else:
                    st.error("컬럼명을 입력해주세요.")
        
        # 컬럼 삭제
        st.markdown("---")
        st.subheader("➖ 컬럼 삭제")
        
        if columns:
            with st.form("delete_column_form"):
                column_names = [col[1] for col in columns if col[1] not in ['id']]  # id 컬럼은 삭제 불가
                if column_names:
                    selected_column = st.selectbox("삭제할 컬럼 선택", column_names, key="delete_column_selector")
                    
                    if st.form_submit_button("컬럼 삭제", type="secondary"):
                        if selected_column:
                            success, message = delete_column_from_table(selected_table, selected_column)
                            if success:
                                st.success(message)
                                st.rerun()
                            else:
                                st.error(message)
                else:
                    st.info("삭제 가능한 컬럼이 없습니다.")
        else:
            st.warning("테이블 정보를 가져올 수 없습니다.")
    
    # 데이터베이스 통계
    st.markdown("---")
    st.subheader("📊 데이터베이스 통계")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        aircraft_count = fetch_data("SELECT COUNT(*) as count FROM aircraft").iloc[0]['count']
        st.metric("등록된 항공기", aircraft_count)
    
    with col2:
        maintenance_count = fetch_data("SELECT COUNT(*) as count FROM maintenance_history").iloc[0]['count']
        st.metric("정비 이력", maintenance_count)
    
    with col3:
        parts_count = fetch_data("SELECT COUNT(*) as count FROM time_replacement_parts").iloc[0]['count']
        st.metric("시간교체부품", parts_count)
