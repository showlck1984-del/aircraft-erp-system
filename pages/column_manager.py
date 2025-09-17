import streamlit as st
import pandas as pd
from database import (get_connection, get_column_settings, save_column_settings, get_table_columns, 
                     fetch_data, add_column_to_table_advanced, delete_column_from_table_advanced, get_column_types)
from utils.language import get_text
from auth import is_admin

def column_management():
    """컬럼 관리 페이지"""
    st.title("🔧 컬럼 관리")
    st.markdown("---")
    
    # 관리자 권한 확인
    if not is_admin():
        st.error("관리자만 접근 가능합니다.")
        return
    
    # 테이블 목록
    tables = [
        {'name': 'aircraft', 'display_name': '항공기 정보'},
        {'name': 'maintenance_history', 'display_name': '정비 이력'},
        {'name': 'certificates', 'display_name': '증명서'},
        {'name': 'weight_balance', 'display_name': '중량평형'},
        {'name': 'maintenance_programs', 'display_name': '정비프로그램'},
        {'name': 'mandatory_tasks', 'display_name': '필수작업'},
        {'name': 'adsb_modifications', 'display_name': 'AD/SB/개조·수리'},
        {'name': 'equipment_configuration', 'display_name': '장비 형상·자격'},
        {'name': 'mel_items', 'display_name': 'MEL Item 리스트'},
        {'name': 'fdr_cvr_status', 'display_name': 'FDR/CVR 상태'},
        {'name': 'emergency_equipment', 'display_name': '비상장비'},
        {'name': 'software_security', 'display_name': '소프트웨어 보안관리'}
    ]
    
    # 테이블 선택
    col1, col2 = st.columns([2, 1])
    
    with col1:
        selected_table = st.selectbox(
            "관리할 테이블을 선택하세요:",
            options=[table['name'] for table in tables],
            format_func=lambda x: next(table['display_name'] for table in tables if table['name'] == x),
            key="column_table_selector"
        )
    
    with col2:
        if st.button("새로고침", key="refresh_columns"):
            st.rerun()
    
    if selected_table:
        # 컬럼 추가/삭제 탭
        tab1, tab2, tab3 = st.tabs(["컬럼 설정", "컬럼 추가", "컬럼 삭제"])
        
        with tab1:
            manage_table_columns(selected_table, tables)
        
        with tab2:
            add_column_form(selected_table)
        
        with tab3:
            delete_column_form(selected_table)

def manage_table_columns(table_name, tables):
    """테이블의 컬럼 관리"""
    st.markdown(f"### 📊 {next(table['display_name'] for table in tables if table['name'] == table_name)} 컬럼 설정")
    
    # 테이블의 실제 컬럼 정보 조회
    actual_columns = get_table_columns(table_name)
    
    if not actual_columns:
        st.error("테이블을 찾을 수 없습니다.")
        return
    
    # 기존 컬럼 설정 조회
    existing_settings = get_column_settings(table_name)
    settings_dict = {setting[0]: setting for setting in existing_settings}
    
    # 컬럼 설정 폼
    with st.form(f"column_settings_form_{table_name}"):
        st.markdown("**컬럼 표시 설정**")
        
        # 컬럼 설정을 위한 데이터프레임 생성
        column_data = []
        for i, col in enumerate(actual_columns):
            col_name = col[1]
            col_type = col[2]
            
            # 기존 설정이 있으면 사용, 없으면 기본값
            if col_name in settings_dict:
                display_name = settings_dict[col_name][1]
                is_visible = bool(settings_dict[col_name][2])
                column_order = settings_dict[col_name][3]
                column_width = settings_dict[col_name][4]
            else:
                display_name = col_name
                is_visible = True
                column_order = i
                column_width = 150
            
            column_data.append({
                'column_name': col_name,
                'display_name': display_name,
                'is_visible': is_visible,
                'column_order': column_order,
                'column_width': column_width,
                'column_type': col_type
            })
        
        # 컬럼 설정 테이블 표시
        st.markdown("**컬럼 설정**")
        
        # 컬럼별 설정 입력
        settings = []
        for i, col_data in enumerate(column_data):
            col1, col2, col3, col4, col5 = st.columns([2, 2, 1, 1, 1])
            
            with col1:
                st.text_input(
                    "컬럼명",
                    value=col_data['column_name'],
                    disabled=True,
                    key=f"col_name_{i}"
                )
            
            with col2:
                display_name = st.text_input(
                    "표시명",
                    value=col_data['display_name'],
                    key=f"display_name_{i}"
                )
            
            with col3:
                is_visible = st.checkbox(
                    "표시",
                    value=col_data['is_visible'],
                    key=f"is_visible_{i}"
                )
            
            with col4:
                column_order = st.number_input(
                    "순서",
                    value=col_data['column_order'],
                    min_value=0,
                    key=f"column_order_{i}"
                )
            
            with col5:
                column_width = st.number_input(
                    "너비",
                    value=col_data['column_width'],
                    min_value=50,
                    max_value=500,
                    key=f"column_width_{i}"
                )
            
            settings.append({
                'column_name': col_data['column_name'],
                'display_name': display_name,
                'is_visible': is_visible,
                'column_order': column_order,
                'column_width': column_width
            })
        
        # 폼 제출 버튼
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.form_submit_button("설정 저장", type="primary"):
                if save_column_settings(table_name, settings):
                    st.success("컬럼 설정이 저장되었습니다!")
                    st.rerun()
                else:
                    st.error("컬럼 설정 저장에 실패했습니다.")
        
        with col2:
            if st.form_submit_button("기본값으로 복원", type="secondary"):
                # 기본값으로 복원
                default_settings = []
                for i, col in enumerate(actual_columns):
                    default_settings.append({
                        'column_name': col[1],
                        'display_name': col[1],
                        'is_visible': True,
                        'column_order': i,
                        'column_width': 150
                    })
                
                if save_column_settings(table_name, default_settings):
                    st.success("기본값으로 복원되었습니다!")
                    st.rerun()
                else:
                    st.error("기본값 복원에 실패했습니다.")
        
        with col3:
            if st.form_submit_button("취소", type="secondary"):
                st.rerun()
    
    # 현재 설정 미리보기
    st.markdown("---")
    st.markdown("**현재 설정 미리보기**")
    
    # 표시할 컬럼만 필터링
    visible_columns = [s for s in settings if s['is_visible']]
    visible_columns.sort(key=lambda x: x['column_order'])
    
    if visible_columns:
        # 샘플 데이터 조회 (최대 5개 행)
        try:
            sample_data = fetch_data(f"SELECT * FROM {table_name} LIMIT 5")
            if not sample_data.empty:
                # 표시할 컬럼만 선택
                display_columns = [col['column_name'] for col in visible_columns]
                available_columns = [col for col in display_columns if col in sample_data.columns]
                
                if available_columns:
                    preview_data = sample_data[available_columns]
                    
                    # 컬럼명을 표시명으로 변경
                    column_mapping = {col['column_name']: col['display_name'] for col in visible_columns}
                    preview_data = preview_data.rename(columns=column_mapping)
                    
                    st.dataframe(preview_data, use_container_width=True)
                else:
                    st.info("표시할 수 있는 컬럼이 없습니다.")
            else:
                st.info("데이터가 없습니다.")
        except Exception as e:
            st.error(f"데이터 조회 중 오류가 발생했습니다: {str(e)}")
    else:
        st.warning("표시할 컬럼이 선택되지 않았습니다.")

def get_display_columns(table_name):
    """테이블의 표시할 컬럼 정보 조회"""
    settings = get_column_settings(table_name)
    if not settings:
        return None
    
    # 표시할 컬럼만 필터링하고 정렬
    visible_columns = [s for s in settings if s[2]]  # is_visible이 True인 것만
    visible_columns.sort(key=lambda x: x[3])  # column_order로 정렬
    
    return visible_columns

def apply_column_settings(df, table_name):
    """데이터프레임에 컬럼 설정 적용"""
    settings = get_display_columns(table_name)
    if not settings:
        return df
    
    # 표시할 컬럼만 선택
    display_columns = [s[0] for s in settings]  # column_name
    available_columns = [col for col in display_columns if col in df.columns]
    
    if not available_columns:
        return df
    
    # 컬럼 순서대로 정렬
    ordered_columns = []
    for setting in settings:
        if setting[0] in available_columns:
            ordered_columns.append(setting[0])
    
    # 컬럼명을 표시명으로 변경
    column_mapping = {s[0]: s[1] for s in settings if s[0] in available_columns}
    
    result_df = df[ordered_columns].rename(columns=column_mapping)
    return result_df

def add_column_form(table_name):
    """컬럼 추가 폼"""
    st.markdown(f"### ➕ {table_name} 테이블에 컬럼 추가")
    
    with st.form("add_column_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            column_name = st.text_input("컬럼명", key="add_column_name", help="영문자, 숫자, 언더스코어만 사용 가능")
            column_type = st.selectbox("컬럼 타입", options=list(get_column_types().keys()), 
                                     format_func=lambda x: get_column_types()[x], key="add_column_type")
            is_required = st.checkbox("필수 입력", key="add_is_required")
        
        with col2:
            default_value = st.text_input("기본값", key="add_default_value", help="선택사항")
            validation_rule = st.text_input("유효성 검사 규칙", key="add_validation_rule", 
                                          help="예: ^[0-9]+$ (정수만 허용)")
        
        # 드롭다운 옵션 (드롭다운 타입 선택 시)
        dropdown_options = ""
        if column_type == 'dropdown':
            dropdown_options = st.text_area("드롭다운 옵션", key="add_dropdown_options", 
                                          help="각 옵션을 새 줄로 구분하여 입력", 
                                          placeholder="옵션1\n옵션2\n옵션3")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.form_submit_button("컬럼 추가", type="primary"):
                if column_name and column_name.replace('_', '').isalnum():
                    # SQLite 타입 매핑
                    sqlite_type_map = {
                        'text': 'TEXT',
                        'integer': 'INTEGER',
                        'real': 'REAL',
                        'date': 'DATE',
                        'datetime': 'DATETIME',
                        'boolean': 'BOOLEAN',
                        'dropdown': 'TEXT',
                        'multiselect': 'TEXT',
                        'textarea': 'TEXT',
                        'email': 'TEXT',
                        'url': 'TEXT',
                        'phone': 'TEXT'
                    }
                    
                    sqlite_type = sqlite_type_map.get(column_type, 'TEXT')
                    
                    if add_column_to_table_advanced(table_name, column_name, sqlite_type, 
                                                  default_value if default_value else None, is_required):
                        st.success(f"컬럼 '{column_name}'이 성공적으로 추가되었습니다!")
                        st.rerun()
                    else:
                        st.error("컬럼 추가에 실패했습니다. 컬럼명이 중복되거나 잘못된 형식일 수 있습니다.")
                else:
                    st.error("올바른 컬럼명을 입력해주세요. (영문자, 숫자, 언더스코어만 사용)")
        
        with col2:
            if st.form_submit_button("초기화", type="secondary"):
                st.rerun()
        
        with col3:
            if st.form_submit_button("취소", type="secondary"):
                st.rerun()

def delete_column_form(table_name):
    """컬럼 삭제 폼"""
    st.markdown(f"### ❌ {table_name} 테이블에서 컬럼 삭제")
    
    # 현재 테이블의 컬럼 목록 조회
    columns = get_table_columns(table_name)
    
    if not columns:
        st.error("테이블을 찾을 수 없습니다.")
        return
    
    # 기본 컬럼 (삭제 불가)
    protected_columns = ['id', 'created_at', 'updated_at']
    deletable_columns = [col for col in columns if col[1] not in protected_columns]
    
    if not deletable_columns:
        st.warning("삭제 가능한 컬럼이 없습니다.")
        return
    
    with st.form("delete_column_form"):
        st.markdown("**⚠️ 주의: 컬럼 삭제는 되돌릴 수 없습니다!**")
        
        selected_columns = st.multiselect(
            "삭제할 컬럼을 선택하세요:",
            options=[col[1] for col in deletable_columns],
            help="여러 컬럼을 선택할 수 있습니다"
        )
        
        if selected_columns:
            st.markdown("**선택된 컬럼:**")
            for col in selected_columns:
                st.write(f"- {col}")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.form_submit_button("선택한 컬럼 삭제", type="primary"):
                if selected_columns:
                    success_count = 0
                    error_count = 0
                    
                    for column_name in selected_columns:
                        if delete_column_from_table_advanced(table_name, column_name):
                            success_count += 1
                        else:
                            error_count += 1
                    
                    if success_count > 0:
                        st.success(f"{success_count}개 컬럼이 성공적으로 삭제되었습니다!")
                    if error_count > 0:
                        st.error(f"{error_count}개 컬럼 삭제에 실패했습니다.")
                    
                    if success_count > 0:
                        st.rerun()
                else:
                    st.warning("삭제할 컬럼을 선택해주세요.")
        
        with col2:
            if st.form_submit_button("초기화", type="secondary"):
                st.rerun()
        
        with col3:
            if st.form_submit_button("취소", type="secondary"):
                st.rerun()
    
    # 현재 컬럼 목록 표시
    st.markdown("---")
    st.markdown("**현재 컬럼 목록:**")
    
    column_df = pd.DataFrame([
        {
            '컬럼명': col[1],
            '타입': col[2],
            'NULL 허용': 'Yes' if col[3] == 0 else 'No',
            '기본값': col[4] if col[4] else '-',
            '삭제 가능': 'No' if col[1] in protected_columns else 'Yes'
        }
        for col in columns
    ])
    
    st.dataframe(column_df, use_container_width=True)
