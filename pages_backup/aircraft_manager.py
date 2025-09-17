import streamlit as st
import pandas as pd
import sqlite3
import os
from datetime import datetime, date
from auth import is_admin
from database import get_connection, fetch_data, execute_query, log_audit, get_user_info
from utils.helpers import format_date, format_number, format_text, create_info_card, get_expiry_status, clear_cache_for_aircraft
from utils.language import get_text

def aircraft_manager():
    """항공기 관리 메인 페이지"""
    st.title(f"{get_text('aircraft_manager')}")
    st.markdown("---")
    
    # 사이드바 메뉴
    with st.sidebar:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            padding: 16px;
            border-radius: 8px;
            margin-bottom: 20px;
            border: 1px solid #dee2e6;
        ">
            <h3 style="margin: 0; color: #495057; font-size: 16px; font-weight: 600; text-align: center;">메뉴</h3>
        </div>
        """, unsafe_allow_html=True)
        
        menu_option = st.radio(
            "페이지 선택:",
            [get_text('aircraft_profile'), get_text('maintenance_history'), get_text('certificates'), 
             get_text('weight_balance'), get_text('maintenance_program'), get_text('adsb_modifications'), 
             get_text('ops_equipment'), "Time Replacement Parts", get_text('back_to_dashboard')],
            label_visibility="collapsed"
        )
    
    if menu_option == get_text('aircraft_profile'):
        aircraft_profile_management()
    elif menu_option == get_text('maintenance_history'):
        maintenance_history_management()
    elif menu_option == get_text('certificates'):
        certificate_management()
    elif menu_option == get_text('weight_balance'):
        weight_balance_management()
    elif menu_option == get_text('maintenance_program'):
        maintenance_program_management()
    elif menu_option == get_text('adsb_modifications'):
        adsb_modifications_management()
    elif menu_option == get_text('ops_equipment'):
        ops_equipment_management()
    elif menu_option == "Time Replacement Parts":
        st.subheader("⏰ Time Replacement Parts 관리")
        st.info("Time Replacement Parts 관리 기능이 여기에 구현됩니다.")
    elif menu_option == get_text('back_to_dashboard'):
        st.session_state.current_page = "dashboard"
        st.rerun()

def aircraft_profile_management():
    """기체 프로필 관리"""
    st.subheader(f"{get_text('aircraft_profile_management')}")
    st.markdown("---")
    
    # 항공기 목록 가져오기
    aircraft_df = fetch_data("SELECT * FROM aircraft ORDER BY registration")
    
    if aircraft_df.empty:
        st.warning(get_text('no_aircraft'))
        return
    
    # 항공기 선택
    col1, col2 = st.columns([2, 1])
    with col1:
        st.write(f"**{get_text('aircraft_selection')}:**")
        aircraft_options = [f"{row['registration']} - {row['manufacturer']} {row['model']} {row['variant']}" for _, row in aircraft_df.iterrows()]
        selected_aircraft = st.selectbox(get_text('select_aircraft'), aircraft_options, key="aircraft_profile_selector")
    
    with col2:
        st.write(f"**{get_text('admin_functions')}:**")
        if is_admin():
            if st.button("새 항공기 등록", key="add_aircraft_btn"):
                st.session_state.show_add_aircraft = True
        else:
            st.info(get_text('admin_only'))
    
    # 선택된 항공기 정보 표시
    if selected_aircraft:
        selected_id = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['id']
        selected_registration = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['registration']
        
        st.markdown(f"### ✈️ {selected_registration} {get_text('aircraft_profile')}")
        
        # 항공기 정보 카드
        aircraft_info = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]
        
        # 등록기호/국적
        st.markdown(f"""
        <div style="
            border: 1px solid #1f77b4;
            border-radius: 5px;
            padding: 10px;
            margin: 5px 0;
            background-color: #f0f8ff;
        ">
            <h5 style="margin: 0; color: #1f77b4;">{get_text('registration_nationality')}</h5>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric(get_text('registration'), format_text(aircraft_info['registration']))
        with col2:
            st.metric(get_text('nationality'), format_text(aircraft_info['nationality']))
        
        # 형식/변형
        st.markdown("""
        <div style="
            border: 1px solid #2ca02c;
            border-radius: 5px;
            padding: 10px;
            margin: 5px 0;
            background-color: #f0fff0;
        ">
            <h5 style="margin: 0; color: #2ca02c;">형식/변형</h5>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("제조사", format_text(aircraft_info['manufacturer']))
            st.metric("모델", format_text(aircraft_info['model']))
        with col2:
            st.metric("변형", format_text(aircraft_info['variant']))
        
        # MSN
        st.markdown("""
        <div style="
            border: 1px solid #ff7f0e;
            border-radius: 5px;
            padding: 10px;
            margin: 5px 0;
            background-color: #fff8f0;
        ">
            <h5 style="margin: 0; color: #ff7f0e;">MSN</h5>
        </div>
        """, unsafe_allow_html=True)
        
        st.metric("MSN", format_text(aircraft_info['msn']))
        
        # 엔진/APU 형식·S/N
        st.markdown("""
        <div style="
            border: 1px solid #d62728;
            border-radius: 5px;
            padding: 10px;
            margin: 5px 0;
            background-color: #fff0f0;
        ">
            <h5 style="margin: 0; color: #d62728;">엔진/APU 형식·S/N</h5>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("엔진 형식", format_text(aircraft_info['engine_type']))
            st.metric("엔진 S/N", format_text(aircraft_info['engine_serial']))
        with col2:
            st.metric("APU 형식", format_text(aircraft_info['apu_type']))
            st.metric("APU S/N", format_text(aircraft_info['apu_serial']))
        
        # MTOM/좌석수
        st.markdown("""
        <div style="
            border: 1px solid #9467bd;
            border-radius: 5px;
            padding: 10px;
            margin: 5px 0;
            background-color: #f8f0ff;
        ">
            <h5 style="margin: 0; color: #9467bd;">MTOM/좌석수</h5>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("MTOM (kg)", format_number(aircraft_info['mtom']))
        with col2:
            st.metric("좌석수", format_number(aircraft_info['seating_capacity'], 0))
        
        # 소유/운용자
        st.markdown("""
        <div style="
            border: 1px solid #8c564b;
            border-radius: 5px;
            padding: 10px;
            margin: 5px 0;
            background-color: #fff8f0;
        ">
            <h5 style="margin: 0; color: #8c564b;">소유/운용자</h5>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("소유자", format_text(aircraft_info['owner']))
        with col2:
            st.metric("운용자", format_text(aircraft_info['operator']))
        
        # 추가 정보 (비행시간, 사이클)
        st.markdown("""
        <div style="
            border: 1px solid #17becf;
            border-radius: 5px;
            padding: 10px;
            margin: 5px 0;
            background-color: #f0ffff;
        ">
            <h5 style="margin: 0; color: #17becf;">추가 정보</h5>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("비행시간", format_number(aircraft_info['flight_hours']))
        with col2:
            st.metric("사이클", format_number(aircraft_info['cycles'], 0))
        
        # 관리자 기능
        if is_admin():
            st.markdown("---")
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("기체 정보 수정", key="edit_aircraft_btn"):
                    st.session_state.show_edit_aircraft = True
                    st.session_state.edit_aircraft_id = selected_id
            with col2:
                if st.button("기체 삭제", key="delete_aircraft_btn", type="secondary"):
                    st.session_state.show_delete_aircraft_confirm = True
                    st.session_state.delete_aircraft_id = selected_id
            with col3:
                st.info("⚠️ 삭제는 되돌릴 수 없습니다")
    
    # 새 항공기 등록 폼
    if st.session_state.get('show_add_aircraft', False):
        with st.expander("새 항공기 등록", expanded=True):
            with st.form("add_aircraft_form"):
                col1, col2 = st.columns(2)
                with col1:
                    registration = st.text_input("등록기호", key="add_registration")
                    manufacturer = st.text_input("제조사", key="add_manufacturer")
                    model = st.text_input("모델", key="add_model")
                    variant = st.text_input("변형", key="add_variant")
                    nationality = st.text_input("국적", key="add_nationality")
                    msn = st.text_input("MSN", key="add_msn")
                
                with col2:
                    engine_type = st.text_input("엔진 형식", key="add_engine_type")
                    engine_serial = st.text_input("엔진 S/N", key="add_engine_serial")
                    apu_type = st.text_input("APU 형식", key="add_apu_type")
                    apu_serial = st.text_input("APU S/N", key="add_apu_serial")
                    mtom = st.number_input("MTOM (kg)", min_value=0.0, key="add_mtom")
                    seating_capacity = st.number_input("좌석수", min_value=0, key="add_seating_capacity")
                
                col3, col4 = st.columns(2)
                with col3:
                    owner = st.text_input("소유자", key="add_owner")
                    operator = st.text_input("운용자", key="add_operator")
                    flight_hours = st.number_input("비행시간", min_value=0.0, key="add_flight_hours")
                
                with col4:
                    cycles = st.number_input("사이클", min_value=0, key="add_cycles")
                    status = st.selectbox("상태", ["Active", "Inactive", "Maintenance"], key="add_status")
                
                if st.form_submit_button("항공기 등록", type="primary"):
                    if registration and manufacturer and model:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO aircraft 
                                (registration, manufacturer, model, variant, nationality, msn, engine_type, engine_serial, apu_type, apu_serial, mtom, seating_capacity, owner, operator, flight_hours, cycles, status) 
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (registration, manufacturer, model, variant, nationality, msn, engine_type, engine_serial, apu_type, apu_serial, mtom, seating_capacity, owner, operator, flight_hours, cycles, status))
                            conn.commit()
                            conn.close()
                            st.success("항공기가 성공적으로 등록되었습니다!")
                            st.session_state.show_add_aircraft = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    else:
                        st.error("필수 항목을 입력해주세요.")
                
                if st.form_submit_button("취소", type="secondary"):
                    st.session_state.show_add_aircraft = False
                    st.rerun()
    
    # 기체 정보 수정 폼
    if st.session_state.get('show_edit_aircraft', False):
        edit_id = st.session_state.get('edit_aircraft_id')
        if edit_id:
            # 기존 데이터 가져오기
            aircraft_data = fetch_data(f"SELECT * FROM aircraft WHERE id = {edit_id}").iloc[0]
            
            with st.expander("기체 정보 수정", expanded=True):
                with st.form("edit_aircraft_form"):
                    col1, col2 = st.columns(2)
                    with col1:
                        registration = st.text_input("등록기호", value=aircraft_data['registration'], key="edit_registration")
                        manufacturer = st.text_input("제조사", value=aircraft_data['manufacturer'], key="edit_manufacturer")
                        model = st.text_input("모델", value=aircraft_data['model'], key="edit_model")
                        variant = st.text_input("변형", value=aircraft_data['variant'], key="edit_variant")
                        nationality = st.text_input("국적", value=aircraft_data['nationality'], key="edit_nationality")
                        msn = st.text_input("MSN", value=aircraft_data['msn'], key="edit_msn")
                    
                    with col2:
                        engine_type = st.text_input("엔진 형식", value=aircraft_data['engine_type'], key="edit_engine_type")
                        engine_serial = st.text_input("엔진 S/N", value=aircraft_data['engine_serial'], key="edit_engine_serial")
                        apu_type = st.text_input("APU 형식", value=aircraft_data['apu_type'], key="edit_apu_type")
                        apu_serial = st.text_input("APU S/N", value=aircraft_data['apu_serial'], key="edit_apu_serial")
                        mtom = st.number_input("MTOM (kg)", value=float(aircraft_data['mtom'] or 0), min_value=0.0, key="edit_mtom")
                        seating_capacity = st.number_input("좌석수", value=int(aircraft_data['seating_capacity'] or 0), min_value=0, key="edit_seating_capacity")
                    
                    col3, col4 = st.columns(2)
                    with col3:
                        owner = st.text_input("소유자", value=aircraft_data['owner'], key="edit_owner")
                        operator = st.text_input("운용자", value=aircraft_data['operator'], key="edit_operator")
                        flight_hours = st.number_input("비행시간", value=float(aircraft_data['flight_hours'] or 0), min_value=0.0, key="edit_flight_hours")
                    
                    with col4:
                        cycles = st.number_input("사이클", value=int(aircraft_data['cycles'] or 0), min_value=0, key="edit_cycles")
                        status = st.selectbox("상태", ["Active", "Inactive", "Maintenance"], index=["Active", "Inactive", "Maintenance"].index(aircraft_data['status']), key="edit_status")
                    
                    if st.form_submit_button("수정 완료", type="primary"):
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                UPDATE aircraft SET 
                                registration=?, manufacturer=?, model=?, variant=?, nationality=?, msn=?, 
                                engine_type=?, engine_serial=?, apu_type=?, apu_serial=?, mtom=?, seating_capacity=?, 
                                owner=?, operator=?, flight_hours=?, cycles=?, status=?
                                WHERE id=?
                            ''', (registration, manufacturer, model, variant, nationality, msn, engine_type, engine_serial, apu_type, apu_serial, mtom, seating_capacity, owner, operator, flight_hours, cycles, status, edit_id))
                            conn.commit()
                            conn.close()
                            st.success("항공기 정보가 성공적으로 수정되었습니다!")
                            st.session_state.show_edit_aircraft = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    
                    if st.form_submit_button("취소", type="secondary"):
                        st.session_state.show_edit_aircraft = False
                        st.rerun()
    
    # 기체 삭제 확인
    if st.session_state.get('show_delete_aircraft_confirm', False):
        delete_id = st.session_state.get('delete_aircraft_id')
        if delete_id:
            with st.expander("기체 삭제 확인", expanded=True):
                st.error("⚠️ 정말로 이 항공기를 삭제하시겠습니까?")
                st.warning("이 작업은 되돌릴 수 없습니다!")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("삭제 확인", key="confirm_delete_aircraft", type="primary"):
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('DELETE FROM aircraft WHERE id = ?', (delete_id,))
                            conn.commit()
                            conn.close()
                            st.success("항공기가 삭제되었습니다!")
                            st.session_state.show_delete_aircraft_confirm = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                
                with col2:
                    if st.button("취소", key="cancel_delete_aircraft"):
                        st.session_state.show_delete_aircraft_confirm = False
                        st.rerun()

def maintenance_history_management():
    """정비 이력 관리"""
    st.subheader(f"{get_text('maintenance_history_management')}")
    st.markdown("---")
    
    # 항공기 목록 가져오기
    aircraft_df = fetch_data("SELECT id, registration, manufacturer, model, variant FROM aircraft ORDER BY registration")
    
    if aircraft_df.empty:
        st.warning(f"{get_text('no_aircraft')} {get_text('required_fields')}")
        return
    
    # 항공기 선택
    col1, col2 = st.columns([2, 1])
    with col1:
        st.write(f"**{get_text('aircraft_selection')}:**")
        aircraft_options = [f"{row['registration']} - {row['manufacturer']} {row['model']} {row['variant']}" for _, row in aircraft_df.iterrows()]
        selected_aircraft = st.selectbox(get_text('select_aircraft'), aircraft_options, key="maintenance_history_selector")
    
    with col2:
        st.write(f"**{get_text('admin_functions')}:**")
        if is_admin():
            if st.button(get_text('add_maintenance'), key="add_maintenance_btn"):
                st.session_state.show_add_maintenance = True
        else:
            st.info(get_text('admin_only'))
    
    # 선택된 항공기의 정비 이력 표시
    if selected_aircraft:
        selected_id = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['id']
        selected_registration = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['registration']
        
        st.markdown(f"### 🔧 {selected_registration} 정비 이력")
        
        # 정비 이력 데이터 가져오기
        # selected_id가 정수인지 확인하고 변환
        aircraft_id = int(selected_id) if selected_id else None
        maintenance_df = fetch_data(f"SELECT * FROM maintenance_history WHERE aircraft_id = {aircraft_id} ORDER BY performed_date DESC")
        
        # 디버깅 정보
        st.info(f"선택된 항공기 ID: {aircraft_id} (타입: {type(aircraft_id)}), 정비 이력 개수: {len(maintenance_df)}")
        
        if not maintenance_df.empty:
            # 표시할 컬럼 선택 및 이름 변경
            display_columns = ['maintenance_type', 'description', 'performed_date', 'performed_hours', 'performed_cycles', 'next_due_hours', 'next_due_cycles', 'next_due_date', 'technician', 'work_order', 'status', 'notes']
            display_df = maintenance_df[display_columns].copy()
            display_df.columns = ['정비유형', '설명', '수행일', '수행비행시간', '수행사이클', '차기만료비행시간', '차기만료사이클', '차기만료일', '기술자', '작업지시서', '상태', '비고']
            
            # 날짜 포맷팅
            for col in ['수행일', '차기만료일']:
                if col in display_df.columns:
                    display_df[col] = display_df[col].apply(lambda x: format_date(x))
            
            # 스프레드시트 형식으로 표시
            st.dataframe(display_df, width='stretch')
            
            # 관리자 기능
            if is_admin():
                st.markdown("---")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("새 정비 이력 등록", key="add_maintenance_btn_existing"):
                        st.session_state.show_add_maintenance = True
                        st.rerun()
                with col2:
                    if st.button("정비이력 컬럼 관리", key="maintenance_column_btn"):
                        st.session_state.show_maintenance_column_management = True
        else:
            st.info("해당 항공기의 정비 이력이 없습니다.")
            
            # 관리자 기능 (정비 이력이 없을 때)
            if is_admin():
                st.markdown("---")
                if st.button("새 정비 이력 등록", key="add_maintenance_btn_empty"):
                    st.session_state.show_add_maintenance = True
                    st.rerun()
        
        # 디버깅 정보
        if st.session_state.get('show_add_maintenance', False):
            st.info("정비 이력 등록 폼이 표시됩니다.")
        
        # 새 정비 이력 등록 폼
        if st.session_state.get('show_add_maintenance', False):
            with st.expander("새 정비 이력 등록", expanded=True):
                with st.form("add_maintenance_form"):
                    col1, col2 = st.columns(2)
                    with col1:
                        maintenance_type = st.selectbox("정비 유형", ["A Check", "B Check", "C Check", "D Check", "Inspection", "Repair", "Modification"], key="add_maintenance_type")
                        description = st.text_area("설명", key="add_description")
                        performed_date = st.date_input("수행일", key="add_performed_date")
                        performed_hours = st.number_input("수행 비행시간", min_value=0.0, key="add_performed_hours")
                        performed_cycles = st.number_input("수행 사이클", min_value=0, key="add_performed_cycles")
                    
                    with col2:
                        next_due_hours = st.number_input("차기 만료 비행시간", min_value=0.0, key="add_next_due_hours")
                        next_due_cycles = st.number_input("차기 만료 사이클", min_value=0, key="add_next_due_cycles")
                        next_due_date = st.date_input("차기 만료일", key="add_next_due_date")
                        technician = st.text_input("기술자", key="add_technician")
                        work_order = st.text_input("작업지시서", key="add_work_order")
                        status = st.selectbox("상태", ["Completed", "In Progress", "Pending"], key="add_status")
                    
                    notes = st.text_area("비고", key="add_notes")
                
                    if st.form_submit_button("정비 이력 등록", type="primary"):
                        if maintenance_type and description and performed_date:
                            try:
                                conn = get_connection()
                                cursor = conn.cursor()
                                cursor.execute('''
                                    INSERT INTO maintenance_history 
                                    (aircraft_id, maintenance_type, description, performed_date, performed_hours, performed_cycles, next_due_hours, next_due_cycles, next_due_date, technician, work_order, status, notes) 
                                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                ''', (int(selected_id), maintenance_type, description, performed_date, performed_hours, performed_cycles, next_due_hours, next_due_cycles, next_due_date, technician, work_order, status, notes))
                                
                                new_record_id = cursor.lastrowid
                                conn.commit()
                                conn.close()
                                
                                # 감사 로그 기록 (메인 트랜잭션 완료 후)
                                user_info = get_user_info()
                                if user_info:
                                    log_audit(
                                        table_name='maintenance_history',
                                        record_id=new_record_id,
                                        action='INSERT',
                                        field_name='ALL_FIELDS',
                                        old_value=None,
                                        new_value=f"정비유형: {maintenance_type}, 설명: {description}",
                                        user_id=user_info['user_id'],
                                        username=user_info['username'],
                                        ip_address=user_info['ip_address'],
                                        user_agent=user_info['user_agent']
                                    )
                                
                                st.success("정비 이력이 성공적으로 등록되었습니다!")
                                st.session_state.show_add_maintenance = False
                                st.rerun()
                            except Exception as e:
                                st.error(f"오류가 발생했습니다: {str(e)}")
                        else:
                            st.error("필수 항목을 입력해주세요.")
                    
                    if st.form_submit_button("취소", type="secondary"):
                        st.session_state.show_add_maintenance = False
                        st.rerun()

def certificate_management():
    """증명서 관리"""
    st.subheader("📜 증명서 관리")
    st.markdown("---")
    
    # 항공기 목록 가져오기
    aircraft_df = fetch_data("SELECT id, registration, manufacturer, model, variant FROM aircraft ORDER BY registration")
    
    if aircraft_df.empty:
        st.warning("등록된 항공기가 없습니다. 먼저 항공기를 등록해주세요.")
        return
    
    # 항공기 선택
    col1, col2 = st.columns([2, 1])
    with col1:
        st.write("**항공기 선택:**")
        aircraft_options = [f"{row['registration']} - {row['manufacturer']} {row['model']} {row['variant']}" for _, row in aircraft_df.iterrows()]
        selected_aircraft = st.selectbox("항공기를 선택하세요", aircraft_options, key="certificate_selector")
    
    with col2:
        st.write("**관리자 기능:**")
        if is_admin():
            if st.button("새 증명서 등록", key="add_certificate_btn"):
                st.session_state.show_add_certificate = True
        else:
            st.info("관리자만 증명서 등록 가능")
    
    # 선택된 항공기의 증명서 정보 표시
    if selected_aircraft:
        selected_id = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['id']
        selected_registration = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['registration']
        
        st.markdown(f"### 📜 {selected_registration} 증명서 현황")
        
        # 증명서 데이터 가져오기
        # selected_id가 정수인지 확인하고 변환
        aircraft_id = int(selected_id) if selected_id else None
        certificates_df = fetch_data(f"SELECT * FROM certificates WHERE aircraft_id = {aircraft_id} ORDER BY certificate_type, expiry_date")
        
        # 디버깅 정보
        st.info(f"선택된 항공기 ID: {aircraft_id} (타입: {type(aircraft_id)}), 증명서 개수: {len(certificates_df)}")
        
        if not certificates_df.empty:
            # 관리자 기능 - 새 증명서 등록 버튼
            if is_admin():
                st.markdown("---")
                if st.button("새 증명서 등록", key="add_certificate_btn_main"):
                    st.session_state.show_add_certificate = True
                    st.rerun()
            
            # 증명서 타입별로 그룹화하여 썸네일 표시
            displayed_types = set()
            
            for idx, cert in certificates_df.iterrows():
                cert_type = cert['certificate_type']
                if cert_type not in displayed_types:
                    displayed_types.add(cert_type)
                    
                    # ID 확인 및 처리
                    cert_id = cert.get('id', idx)  # id가 없으면 인덱스 사용
                    if cert_id is None:
                        cert_id = idx
                    
                    # 만료 상태 확인
                    expiry_status, status_color = get_expiry_status(cert['expiry_date'])
                    
                    # 썸네일 카드 생성
                    col1, col2, col3 = st.columns([1, 2, 1])
                    
                    with col2:
                        st.markdown(f"""
                        <div style="
                            border: 2px solid {status_color == 'inverse' and '#d62728' or status_color == 'off' and '#ff7f0e' or '#2ca02c'};
                            border-radius: 10px;
                            padding: 20px;
                            margin: 10px 0;
                            background-color: {status_color == 'inverse' and '#fff0f0' or status_color == 'off' and '#fff8f0' or '#f0fff0'};
                            text-align: center;
                        ">
                            <h4 style="margin: 0; color: {status_color == 'inverse' and '#d62728' or status_color == 'off' and '#ff7f0e' or '#2ca02c'};">
                                📜 {cert_type}
                            </h4>
                            <p style="margin: 10px 0 0 0; color: #333; font-size: 14px;">
                                <strong>증명서명:</strong> {format_text(cert['certificate_name'])}<br>
                                <strong>증명서번호:</strong> {format_text(cert['certificate_number'])}<br>
                                <strong>발급일:</strong> {format_date(cert['issued_date'])}<br>
                                <strong>만료일:</strong> {format_date(cert['expiry_date'])}<br>
                                <strong>상태:</strong> {expiry_status}
                            </p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # PDF 관리 버튼들 (관리자만)
                        if is_admin():
                            col1, col2, col3, col4 = st.columns(4)
                            with col1:
                                if st.button("PDF 업로드", key=f"upload_{cert_id}_{cert_type}"):
                                    st.session_state.show_upload_certificate = True
                                    st.session_state.upload_certificate_id = cert_id
                                    st.rerun()
                            with col2:
                                if cert.get('file_path') and os.path.exists(cert['file_path']):
                                    with open(cert['file_path'], 'rb') as f:
                                        st.download_button("PDF 다운로드", f.read(), file_name=cert.get('file_name', 'certificate.pdf'), key=f"download_{cert_id}_{cert_type}")
                            with col3:
                                if st.button("수정", key=f"edit_{cert_id}_{cert_type}"):
                                    st.session_state.show_edit_certificate = True
                                    st.session_state.edit_certificate_id = cert_id
                                    st.rerun()
                            with col4:
                                if st.button("삭제", key=f"delete_{cert_id}_{cert_type}", type="secondary"):
                                    st.session_state.show_delete_certificate_confirm = True
                                    st.session_state.delete_certificate_id = cert_id
                                    st.rerun()
                        else:
                            # 일반 사용자는 다운로드만 가능
                            if cert.get('file_path') and os.path.exists(cert['file_path']):
                                with open(cert['file_path'], 'rb') as f:
                                    st.download_button("PDF 다운로드", f.read(), file_name=cert.get('file_name', 'certificate.pdf'), key=f"download_{cert_id}_{cert_type}")
        else:
            st.info("해당 항공기의 증명서가 없습니다.")
            
            # 관리자 기능 (증명서가 없을 때)
            if is_admin():
                st.markdown("---")
                if st.button("새 증명서 등록", key="add_certificate_btn_empty"):
                    st.session_state.show_add_certificate = True
                    st.rerun()
    
    # 새 증명서 등록 폼
    if st.session_state.get('show_add_certificate', False):
        with st.expander("새 증명서 등록", expanded=True):
            with st.form("add_certificate_form"):
                col1, col2 = st.columns(2)
                with col1:
                    certificate_type = st.selectbox("증명서 유형", ["감항", "등록", "소음", "무선국", "보험", "운항승인"], key="add_certificate_type")
                    certificate_name = st.text_input("증명서명", key="add_certificate_name")
                    certificate_number = st.text_input("증명서번호", key="add_certificate_number")
                    issued_date = st.date_input("발급일", key="add_issued_date")
                    expiry_date = st.date_input("만료일", key="add_expiry_date")
                
                with col2:
                    issuing_authority = st.text_input("발급기관", key="add_issuing_authority")
                    status = st.selectbox("상태", ["Valid", "Expired", "Suspended", "Cancelled"], key="add_certificate_status")
                    notes = st.text_area("비고", key="add_certificate_notes")
                
                if st.form_submit_button("증명서 등록", type="primary"):
                    if certificate_type and certificate_name and issued_date and expiry_date:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO certificates 
                                (aircraft_id, certificate_type, certificate_name, certificate_number, issued_date, expiry_date, issuing_authority, status, notes) 
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (int(selected_id), certificate_type, certificate_name, certificate_number, issued_date, expiry_date, issuing_authority, status, notes))
                            
                            new_record_id = cursor.lastrowid
                            conn.commit()
                            conn.close()
                            
                            # 감사 로그 기록 (메인 트랜잭션 완료 후)
                            user_info = get_user_info()
                            if user_info:
                                log_audit(
                                    table_name='certificates',
                                    record_id=new_record_id,
                                    action='INSERT',
                                    field_name='ALL_FIELDS',
                                    old_value=None,
                                    new_value=f"증명서 유형: {certificate_type}, 증명서명: {certificate_name}",
                                    user_id=user_info['user_id'],
                                    username=user_info['username'],
                                    ip_address=user_info['ip_address'],
                                    user_agent=user_info['user_agent']
                                )
                            
                            st.success("증명서가 성공적으로 등록되었습니다!")
                            st.session_state.show_add_certificate = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    else:
                        st.error("필수 항목을 입력해주세요.")
                
                if st.form_submit_button("취소", type="secondary"):
                    st.session_state.show_add_certificate = False
                    st.rerun()
    
    # PDF 업로드 폼
    if st.session_state.get('show_upload_certificate', False):
        upload_id = st.session_state.get('upload_certificate_id')
        if upload_id:
            with st.expander("PDF 업로드", expanded=True):
                uploaded_file = st.file_uploader("PDF 파일을 선택하세요", type=['pdf'], key="certificate_upload")
                if uploaded_file is not None:
                    if st.button("업로드", key="upload_certificate_btn"):
                        try:
                            # 파일 저장
                            os.makedirs('certificates', exist_ok=True)
                            file_path = f"certificates/{uploaded_file.name}"
                            with open(file_path, "wb") as f:
                                f.write(uploaded_file.getbuffer())
                            
                            # 데이터베이스 업데이트
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                UPDATE certificates SET file_path=?, file_name=? WHERE id=?
                            ''', (file_path, uploaded_file.name, upload_id))
                            conn.commit()
                            conn.close()
                            
                            # 감사 로그 기록
                            user_info = get_user_info()
                            if user_info:
                                log_audit(
                                    table_name='certificates',
                                    record_id=upload_id,
                                    action='UPDATE',
                                    field_name='file_path',
                                    old_value=None,
                                    new_value=f"PDF 업로드: {uploaded_file.name}",
                                    user_id=user_info['user_id'],
                                    username=user_info['username'],
                                    ip_address=user_info['ip_address'],
                                    user_agent=user_info['user_agent']
                                )
                            
                            st.success("PDF가 성공적으로 업로드되었습니다!")
                            st.session_state.show_upload_certificate = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                
                if st.button("취소", key="cancel_upload_certificate"):
                    st.session_state.show_upload_certificate = False
                    st.rerun()
    
    # 증명서 수정 폼
    if st.session_state.get('show_edit_certificate', False):
        edit_id = st.session_state.get('edit_certificate_id')
        if edit_id:
            # 기존 데이터 가져오기
            cert_data = fetch_data(f"SELECT * FROM certificates WHERE id = {edit_id}").iloc[0]
            
            with st.expander("증명서 수정", expanded=True):
                with st.form("edit_certificate_form"):
                    col1, col2 = st.columns(2)
                    with col1:
                        certificate_type = st.selectbox("증명서 유형", ["감항", "등록", "소음", "무선국", "보험", "운항승인"], 
                                                     index=["감항", "등록", "소음", "무선국", "보험", "운항승인"].index(cert_data['certificate_type']) if cert_data['certificate_type'] in ["감항", "등록", "소음", "무선국", "보험", "운항승인"] else 0, key="edit_certificate_type")
                        certificate_name = st.text_input("증명서명", value=cert_data['certificate_name'], key="edit_certificate_name")
                        certificate_number = st.text_input("증명서번호", value=cert_data['certificate_number'], key="edit_certificate_number")
                        issued_date = st.date_input("발급일", value=datetime.strptime(cert_data['issued_date'], '%Y-%m-%d').date() if cert_data['issued_date'] else None, key="edit_issued_date")
                        expiry_date = st.date_input("만료일", value=datetime.strptime(cert_data['expiry_date'], '%Y-%m-%d').date() if cert_data['expiry_date'] else None, key="edit_expiry_date")
                    
                    with col2:
                        issuing_authority = st.text_input("발급기관", value=cert_data['issuing_authority'], key="edit_issuing_authority")
                        status = st.selectbox("상태", ["Valid", "Expired", "Suspended", "Cancelled"], 
                                            index=["Valid", "Expired", "Suspended", "Cancelled"].index(cert_data['status']), key="edit_certificate_status")
                        notes = st.text_area("비고", value=cert_data['notes'], key="edit_certificate_notes")
                    
                    if st.form_submit_button("수정 완료", type="primary"):
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                UPDATE certificates SET 
                                certificate_type=?, certificate_name=?, certificate_number=?, issued_date=?, expiry_date=?, 
                                issuing_authority=?, status=?, notes=?
                                WHERE id=?
                            ''', (certificate_type, certificate_name, certificate_number, issued_date, expiry_date, issuing_authority, status, notes, edit_id))
                            conn.commit()
                            conn.close()
                            
                            # 감사 로그 기록
                            user_info = get_user_info()
                            if user_info:
                                log_audit(
                                    table_name='certificates',
                                    record_id=edit_id,
                                    action='UPDATE',
                                    field_name='ALL_FIELDS',
                                    old_value=f"기존: {cert_data['certificate_name']}",
                                    new_value=f"수정: {certificate_name}",
                                    user_id=user_info['user_id'],
                                    username=user_info['username'],
                                    ip_address=user_info['ip_address'],
                                    user_agent=user_info['user_agent']
                                )
                            
                            st.success("증명서가 성공적으로 수정되었습니다!")
                            st.session_state.show_edit_certificate = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    
                    if st.form_submit_button("취소", type="secondary"):
                        st.session_state.show_edit_certificate = False
                        st.rerun()

def weight_balance_management():
    """중량평형 관리"""
    st.subheader("중량평형 관리")
    st.markdown("---")
    
    # 항공기 목록 가져오기
    aircraft_df = fetch_data("SELECT id, registration, manufacturer, model, variant FROM aircraft ORDER BY registration")
    
    if aircraft_df.empty:
        st.warning("등록된 항공기가 없습니다. 먼저 항공기를 등록해주세요.")
        return
    
    # 항공기 선택
    col1, col2 = st.columns([2, 1])
    with col1:
        st.write("**항공기 선택:**")
        aircraft_options = [f"{row['registration']} - {row['manufacturer']} {row['model']} {row['variant']}" for _, row in aircraft_df.iterrows()]
        selected_aircraft = st.selectbox("항공기를 선택하세요", aircraft_options, key="weight_balance_selector")
    
    with col2:
        st.write("**관리자 기능:**")
        if is_admin():
            if st.button("새 계량 등록", key="add_weighing_btn"):
                st.session_state.show_add_weighing = True
        else:
            st.info("관리자만 계량 등록 가능")
    
    # 선택된 항공기의 중량평형 정보 표시
    if selected_aircraft:
        selected_id = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['id']
        selected_registration = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['registration']
        
        st.markdown(f"### ⚖️ {selected_registration} 중량평형 현황")
        
        # 최신 계량 정보 가져오기
        # selected_id가 정수인지 확인하고 변환
        aircraft_id = int(selected_id) if selected_id else None
        latest_weighing = fetch_data(f"SELECT * FROM weight_balance WHERE aircraft_id = {aircraft_id} ORDER BY weighing_date DESC LIMIT 1")
        
        # 디버깅 정보
        st.info(f"선택된 항공기 ID: {aircraft_id} (타입: {type(aircraft_id)}), 중량평형 데이터 개수: {len(latest_weighing)}")
        
        if not latest_weighing.empty:
            # 관리자 기능 - 새 계량 등록 버튼
            if is_admin():
                st.markdown("---")
                if st.button("새 계량 등록", key="add_weighing_btn_main"):
                    st.session_state.show_add_weighing = True
                    st.rerun()
            
            weighing_data = latest_weighing.iloc[0]
            
            # 최신 계량 정보 카드
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("""
                <div style="
                    border: 2px solid #1f77b4;
                    border-radius: 10px;
                    padding: 20px;
                    margin: 10px 0;
                    background-color: #f0f8ff;
                ">
                    <h4 style="margin: 0; color: #1f77b4;">📅 최신 계량 정보</h4>
                </div>
                """, unsafe_allow_html=True)
                
                st.metric("계량일", format_date(weighing_data['weighing_date']))
                st.metric("기본 중량 (kg)", format_number(weighing_data['basic_weight']))
                st.metric("기본 CG (mm)", format_number(weighing_data['basic_cg']))
                st.metric("계량 기관", format_text(weighing_data['weighing_authority']))
                st.metric("계량 장소", format_text(weighing_data['weighing_location']))
            
            with col2:
                st.markdown("""
                <div style="
                    border: 2px solid #2ca02c;
                    border-radius: 10px;
                    padding: 20px;
                    margin: 10px 0;
                    background-color: #f0fff0;
                ">
                    <h4 style="margin: 0; color: #2ca02c;">⚖️ 중량 한계</h4>
                </div>
                """, unsafe_allow_html=True)
                
                st.metric("최대 이륙 중량 (kg)", format_number(weighing_data['max_takeoff_weight']))
                st.metric("최대 착륙 중량 (kg)", format_number(weighing_data['max_landing_weight']))
                st.metric("최대 무연료 중량 (kg)", format_number(weighing_data['max_zero_fuel_weight']))
            
            with col3:
                st.markdown("""
                <div style="
                    border: 2px solid #ff7f0e;
                    border-radius: 10px;
                    padding: 20px;
                    margin: 10px 0;
                    background-color: #fff8f0;
                ">
                    <h4 style="margin: 0; color: #ff7f0e;">📏 CG 한계</h4>
                </div>
                """, unsafe_allow_html=True)
                
                st.metric("CG 전방 한계 (mm)", format_number(weighing_data['cg_limits_forward']))
                st.metric("CG 후방 한계 (mm)", format_number(weighing_data['cg_limits_aft']))
        
        # W&B 이력 표시
        st.markdown("---")
        st.subheader("W&B 이력")
        
        wb_history = fetch_data(f"SELECT * FROM weight_balance WHERE aircraft_id = {aircraft_id} ORDER BY weighing_date DESC")
        
        if not wb_history.empty:
            # 관리자 기능 - 새 계량 등록 버튼 (이력이 있을 때)
            if is_admin():
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("새 계량 등록", key="add_weighing_btn_history"):
                        st.session_state.show_add_weighing = True
                        st.rerun()
                with col2:
                    if st.button("데이터 초기화", key="reset_weighing_btn"):
                        if st.session_state.get('confirm_reset_weighing', False):
                            try:
                                conn = get_connection()
                                cursor = conn.cursor()
                                cursor.execute('DELETE FROM weight_balance WHERE aircraft_id = ?', (aircraft_id,))
                                
                                # 감사 로그 기록
                                user_info = get_user_info()
                                if user_info:
                                    log_audit(
                                        table_name='weight_balance',
                                        record_id=aircraft_id,
                                        action='DELETE',
                                        field_name='ALL_FIELDS',
                                        old_value=f"항공기 ID {aircraft_id}의 모든 중량평형 데이터",
                                        new_value=None,
                                        user_id=user_info['user_id'],
                                        username=user_info['username'],
                                        ip_address=user_info['ip_address'],
                                        user_agent=user_info['user_agent']
                                    )
                                
                                conn.commit()
                                conn.close()
                                st.success("중량평형 데이터가 초기화되었습니다!")
                                st.session_state.confirm_reset_weighing = False
                                st.rerun()
                            except Exception as e:
                                st.error(f"오류가 발생했습니다: {str(e)}")
                        else:
                            st.session_state.confirm_reset_weighing = True
                            st.rerun()
                with col3:
                    if st.session_state.get('confirm_reset_weighing', False):
                        st.warning("⚠️ 정말로 모든 중량평형 데이터를 삭제하시겠습니까?")
            
            display_columns = ['id', 'weighing_date', 'basic_weight', 'basic_cg', 'max_takeoff_weight', 'max_landing_weight', 'weighing_authority', 'notes']
            display_df = wb_history[display_columns].copy()
            display_df.columns = ['ID', '계량일', '기본 중량 (kg)', '기본 CG (mm)', '최대 이륙 중량 (kg)', '최대 착륙 중량 (kg)', '계량 기관', '비고']
            
            # 날짜 포맷팅
            display_df['계량일'] = display_df['계량일'].apply(lambda x: format_date(x))
            
            # 데이터프레임 표시
            st.dataframe(display_df, width='stretch')
            
            # 각 행에 대한 수정/삭제 버튼
            if is_admin():
                st.markdown("---")
                st.subheader("데이터 관리")
                
                for idx, row in wb_history.iterrows():
                    with st.expander(f"계량일: {format_date(row['weighing_date'])} - 기본 중량: {row['basic_weight']}kg", expanded=False):
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            if st.button("수정", key=f"edit_weighing_{row['id']}"):
                                st.session_state.show_edit_weighing = True
                                st.session_state.edit_weighing_id = row['id']
                                st.rerun()
                        
                        with col2:
                            if st.button("삭제", key=f"delete_weighing_{row['id']}"):
                                if st.session_state.get(f'confirm_delete_weighing_{row["id"]}', False):
                                    try:
                                        conn = get_connection()
                                        cursor = conn.cursor()
                                        cursor.execute('DELETE FROM weight_balance WHERE id = ?', (row['id'],))
                                        
                                        # 감사 로그 기록
                                        user_info = get_user_info()
                                        if user_info:
                                            log_audit(
                                                table_name='weight_balance',
                                                record_id=row['id'],
                                                action='DELETE',
                                                field_name='ALL_FIELDS',
                                                old_value=f"계량일: {row['weighing_date']}, 기본 중량: {row['basic_weight']}kg",
                                                new_value=None,
                                                user_id=user_info['user_id'],
                                                username=user_info['username'],
                                                ip_address=user_info['ip_address'],
                                                user_agent=user_info['user_agent']
                                            )
                                        
                                        conn.commit()
                                        conn.close()
                                        st.success("중량평형 데이터가 삭제되었습니다!")
                                        st.session_state[f'confirm_delete_weighing_{row["id"]}'] = False
                                        st.rerun()
                                    except Exception as e:
                                        st.error(f"오류가 발생했습니다: {str(e)}")
                                else:
                                    st.session_state[f'confirm_delete_weighing_{row["id"]}'] = True
                                    st.rerun()
                        
                        with col3:
                            if st.session_state.get(f'confirm_delete_weighing_{row["id"]}', False):
                                st.warning("⚠️ 정말로 삭제하시겠습니까?")
        else:
            st.info("W&B 이력이 없습니다.")
            
            # 관리자 기능 (데이터가 없을 때)
            if is_admin():
                st.markdown("---")
                if st.button("새 계량 등록", key="add_weighing_btn_empty"):
                    st.session_state.show_add_weighing = True
                    st.rerun()
    
    # 새 계량 등록 폼
    if st.session_state.get('show_add_weighing', False):
        with st.expander("새 계량 등록", expanded=True):
            with st.form("add_weighing_form"):
                col1, col2 = st.columns(2)
                with col1:
                    weighing_date = st.date_input("계량일", key="add_weighing_date")
                    basic_weight = st.number_input("기본 중량 (kg)", min_value=0.0, key="add_basic_weight")
                    basic_cg = st.number_input("기본 CG (mm)", min_value=0.0, key="add_basic_cg")
                    max_takeoff_weight = st.number_input("최대 이륙 중량 (kg)", min_value=0.0, key="add_max_takeoff_weight")
                    max_landing_weight = st.number_input("최대 착륙 중량 (kg)", min_value=0.0, key="add_max_landing_weight")
                    max_zero_fuel_weight = st.number_input("최대 무연료 중량 (kg)", min_value=0.0, key="add_max_zero_fuel_weight")
                
                with col2:
                    cg_limits_forward = st.number_input("CG 전방 한계 (mm)", min_value=0.0, key="add_cg_limits_forward")
                    cg_limits_aft = st.number_input("CG 후방 한계 (mm)", min_value=0.0, key="add_cg_limits_aft")
                    weighing_authority = st.text_input("계량 기관", key="add_weighing_authority")
                    weighing_location = st.text_input("계량 장소", key="add_weighing_location")
                    notes = st.text_area("비고", key="add_weighing_notes")
                
                if st.form_submit_button("계량 등록", type="primary"):
                    if weighing_date and basic_weight and basic_cg:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO weight_balance 
                                (aircraft_id, weighing_date, basic_weight, basic_cg, max_takeoff_weight, max_landing_weight, max_zero_fuel_weight, cg_limits_forward, cg_limits_aft, weighing_authority, weighing_location, notes) 
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (int(selected_id), weighing_date, basic_weight, basic_cg, max_takeoff_weight, max_landing_weight, max_zero_fuel_weight, cg_limits_forward, cg_limits_aft, weighing_authority, weighing_location, notes))
                            
                            new_record_id = cursor.lastrowid
                            conn.commit()
                            conn.close()
                            
                            # 감사 로그 기록 (메인 트랜잭션 완료 후)
                            user_info = get_user_info()
                            if user_info:
                                log_audit(
                                    table_name='weight_balance',
                                    record_id=new_record_id,
                                    action='INSERT',
                                    field_name='ALL_FIELDS',
                                    old_value=None,
                                    new_value=f"계량일: {weighing_date}, 기본 중량: {basic_weight}kg",
                                    user_id=user_info['user_id'],
                                    username=user_info['username'],
                                    ip_address=user_info['ip_address'],
                                    user_agent=user_info['user_agent']
                                )
                            
                            st.success("계량 정보가 성공적으로 등록되었습니다!")
                            st.session_state.show_add_weighing = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    else:
                        st.error("필수 항목을 입력해주세요.")
                
                if st.form_submit_button("취소", type="secondary"):
                    st.session_state.show_add_weighing = False
                    st.rerun()
    
    # 중량평형 수정 폼
    if st.session_state.get('show_edit_weighing', False):
        edit_id = st.session_state.get('edit_weighing_id')
        if edit_id:
            # 기존 데이터 가져오기
            wb_data = fetch_data(f"SELECT * FROM weight_balance WHERE id = {edit_id}").iloc[0]
            
            with st.expander("중량평형 수정", expanded=True):
                with st.form("edit_weighing_form"):
                    col1, col2 = st.columns(2)
                    with col1:
                        weighing_date = st.date_input("계량일", value=datetime.strptime(wb_data['weighing_date'], '%Y-%m-%d').date() if wb_data['weighing_date'] else None, key="edit_weighing_date")
                        basic_weight = st.number_input("기본 중량 (kg)", value=float(wb_data['basic_weight'] or 0), min_value=0.0, key="edit_basic_weight")
                        basic_cg = st.number_input("기본 CG (mm)", value=float(wb_data['basic_cg'] or 0), min_value=0.0, key="edit_basic_cg")
                        max_takeoff_weight = st.number_input("최대 이륙 중량 (kg)", value=float(wb_data['max_takeoff_weight'] or 0), min_value=0.0, key="edit_max_takeoff_weight")
                        max_landing_weight = st.number_input("최대 착륙 중량 (kg)", value=float(wb_data['max_landing_weight'] or 0), min_value=0.0, key="edit_max_landing_weight")
                        max_zero_fuel_weight = st.number_input("최대 무연료 중량 (kg)", value=float(wb_data['max_zero_fuel_weight'] or 0), min_value=0.0, key="edit_max_zero_fuel_weight")
                    
                    with col2:
                        cg_limits_forward = st.number_input("CG 전방 한계 (mm)", value=float(wb_data['cg_limits_forward'] or 0), min_value=0.0, key="edit_cg_limits_forward")
                        cg_limits_aft = st.number_input("CG 후방 한계 (mm)", value=float(wb_data['cg_limits_aft'] or 0), min_value=0.0, key="edit_cg_limits_aft")
                        weighing_authority = st.text_input("계량 기관", value=wb_data['weighing_authority'], key="edit_weighing_authority")
                        weighing_location = st.text_input("계량 장소", value=wb_data['weighing_location'], key="edit_weighing_location")
                        notes = st.text_area("비고", value=wb_data['notes'], key="edit_weighing_notes")
                    
                    if st.form_submit_button("수정 완료", type="primary"):
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                UPDATE weight_balance SET 
                                weighing_date=?, basic_weight=?, basic_cg=?, max_takeoff_weight=?, max_landing_weight=?, 
                                max_zero_fuel_weight=?, cg_limits_forward=?, cg_limits_aft=?, weighing_authority=?, 
                                weighing_location=?, notes=?
                                WHERE id=?
                            ''', (weighing_date, basic_weight, basic_cg, max_takeoff_weight, max_landing_weight, 
                                  max_zero_fuel_weight, cg_limits_forward, cg_limits_aft, weighing_authority, 
                                  weighing_location, notes, edit_id))
                            conn.commit()
                            conn.close()
                            
                            # 감사 로그 기록
                            user_info = get_user_info()
                            if user_info:
                                log_audit(
                                    table_name='weight_balance',
                                    record_id=edit_id,
                                    action='UPDATE',
                                    field_name='ALL_FIELDS',
                                    old_value=f"기존: {wb_data['weighing_date']}, {wb_data['basic_weight']}kg",
                                    new_value=f"수정: {weighing_date}, {basic_weight}kg",
                                    user_id=user_info['user_id'],
                                    username=user_info['username'],
                                    ip_address=user_info['ip_address'],
                                    user_agent=user_info['user_agent']
                                )
                            
                            st.success("중량평형 데이터가 성공적으로 수정되었습니다!")
                            st.session_state.show_edit_weighing = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    
                    if st.form_submit_button("취소", type="secondary"):
                        st.session_state.show_edit_weighing = False
                        st.rerun()

def maintenance_program_management():
    """정비프로그램 관리"""
    st.subheader("정비프로그램 관리")
    st.markdown("---")
    
    # 항공기 목록 가져오기
    aircraft_df = fetch_data("SELECT id, registration, manufacturer, model, variant FROM aircraft ORDER BY registration")
    
    if aircraft_df.empty:
        st.warning("등록된 항공기가 없습니다. 먼저 항공기를 등록해주세요.")
        return
    
    # 항공기 선택
    col1, col2 = st.columns([2, 1])
    with col1:
        st.write("**항공기 선택:**")
        aircraft_options = [f"{row['registration']} - {row['manufacturer']} {row['model']} {row['variant']}" for _, row in aircraft_df.iterrows()]
        selected_aircraft = st.selectbox("항공기를 선택하세요", aircraft_options, key="mp_aircraft_selector")
    
    with col2:
        st.write("**관리자 기능:**")
        if is_admin():
            if st.button("새 정비프로그램 등록", key="add_mp_btn"):
                st.session_state.show_add_mp = True
        else:
            st.info("관리자만 정비프로그램 등록 가능")
    
    # 선택된 항공기의 정비프로그램 정보 표시
    if selected_aircraft:
        selected_id = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['id']
        selected_registration = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['registration']
        
        st.markdown(f"### 🔧 {selected_registration} 정비프로그램 현황")
        
        # 승인된 정비프로그램 정보 가져오기
        # selected_id가 정수인지 확인하고 변환
        aircraft_id = int(selected_id) if selected_id else None
        mp_info = fetch_data(f"SELECT * FROM maintenance_programs WHERE aircraft_id = {aircraft_id} AND status = 'Active' ORDER BY effective_date DESC LIMIT 1")
        
        # 디버깅 정보
        st.info(f"선택된 항공기 ID: {aircraft_id} (타입: {type(aircraft_id)}), 정비프로그램 데이터 개수: {len(mp_info)}")
        
        if not mp_info.empty:
            # 관리자 기능 - 새 정비프로그램 등록 버튼
            if is_admin():
                st.markdown("---")
                if st.button("새 정비프로그램 등록", key="add_mp_btn_main"):
                    st.session_state.show_add_mp = True
                    st.rerun()
            
            mp_data = mp_info.iloc[0]
            
            # 승인된 정비프로그램 정보 카드
            st.markdown("""
            <div style="
                border: 2px solid #2ca02c;
                border-radius: 10px;
                padding: 20px;
                margin: 10px 0;
                background-color: #f0fff0;
            ">
                <h4 style="margin: 0; color: #2ca02c;">✅ 승인된 정비프로그램</h4>
            </div>
            """, unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("프로그램명", format_text(mp_data['program_name']))
                st.metric("버전", format_text(mp_data['version']))
                st.metric("시행일", format_date(mp_data['effective_date']))
            
            with col2:
                st.metric("승인 기관", format_text(mp_data['approval_authority']))
                st.metric("상태", format_text(mp_data['status']))
                st.metric("등록일", format_date(mp_data['created_at']))
            
            with col3:
                # PDF 관리 버튼들 (관리자만)
                if is_admin():
                    if st.button("PDF 업로드", key="mp_upload_btn"):
                        st.session_state.show_upload_mp = True
                        st.session_state.upload_mp_id = mp_data['id']
                        st.rerun()
                    
                    if 'file_path' in mp_data and mp_data['file_path'] and os.path.exists(mp_data['file_path']):
                        with open(mp_data['file_path'], 'rb') as f:
                            st.download_button("PDF 다운로드", f.read(), file_name=mp_data['file_name'], key="mp_download_btn")
                    
                    if st.button("프로그램 수정", key="mp_edit_btn"):
                        st.session_state.show_edit_mp = True
                        st.session_state.edit_mp_id = mp_data['id']
                        st.rerun()
                else:
                    # 일반 사용자는 다운로드만 가능
                    if 'file_path' in mp_data and mp_data['file_path'] and os.path.exists(mp_data['file_path']):
                        with open(mp_data['file_path'], 'rb') as f:
                            st.download_button("PDF 다운로드", f.read(), file_name=mp_data['file_name'], key="mp_download_btn")
        
        # Mandatory Task 표 (스프레드시트 형식)
        st.markdown("---")
        st.subheader("Mandatory Task 표")
        
        # 데이터 캐싱을 위한 키 (항공기가 선택된 경우에만)
        cache_key = f"mandatory_tasks_{selected_id}"
        stats_key = f"task_stats_{selected_id}"
        
        # 캐시된 데이터가 없거나 새로고침이 필요한 경우에만 데이터베이스에서 가져오기
        if (cache_key not in st.session_state or 
            st.session_state.get('refresh_tasks', False) or 
            st.session_state.get('current_mp_aircraft') != selected_id):
            
            mandatory_tasks = fetch_data(f"SELECT * FROM mandatory_tasks WHERE aircraft_id = {selected_id} ORDER BY priority DESC, next_due_date ASC")
            
            # 데이터를 세션 상태에 캐싱
            st.session_state[cache_key] = mandatory_tasks
            st.session_state['refresh_tasks'] = False
            st.session_state['current_mp_aircraft'] = selected_id
        
        # 캐시된 데이터 사용
        mandatory_tasks = st.session_state[cache_key]
        
        # 통계는 매번 새로 계산 (캐시하지 않음)
        if not mandatory_tasks.empty:
            total_tasks = len(mandatory_tasks)
            high_priority = len(mandatory_tasks[mandatory_tasks['priority'] == 'High'])
            pending_tasks = len(mandatory_tasks[mandatory_tasks['status'] == 'Pending'])
        else:
            total_tasks = 0
            high_priority = 0
            pending_tasks = 0
        
        if not mandatory_tasks.empty:
            # 만료일 계산 및 상태 추가
            today = date.today()
            mandatory_tasks = mandatory_tasks.copy()
            
            # due_status 컬럼 추가
            def calculate_due_status(row):
                if pd.isna(row['next_due_date']):
                    return "정보 없음"
                
                if isinstance(row['next_due_date'], str):
                    try:
                        due_date = datetime.strptime(row['next_due_date'], "%Y-%m-%d").date()
                    except:
                        return "정보 없음"
                else:
                    due_date = row['next_due_date']
                
                delta = due_date - today
                if delta.days < 0:
                    return "만료됨"
                elif delta.days <= 30:
                    return f"{delta.days}일 남음"
                else:
                    return "정상"
            
            mandatory_tasks['due_status'] = mandatory_tasks.apply(calculate_due_status, axis=1)
            
            # 만료된 작업 수 계산
            overdue_tasks = len(mandatory_tasks[mandatory_tasks['due_status'] == "만료됨"])
            
            # 통계 표시
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("총 작업수", total_tasks)
            with col2:
                st.metric("High 우선순위", high_priority)
            with col3:
                st.metric("대기중", pending_tasks)
            with col4:
                st.metric("만료된 작업", overdue_tasks)
            
            # 표시할 컬럼 선택 및 이름 변경
            display_columns = ['task_name', 'task_description', 'task_type', 'interval_hours', 'interval_cycles', 'interval_days', 'last_performed_date', 'last_performed_hours', 'last_performed_cycles', 'next_due_date', 'next_due_hours', 'next_due_cycles', 'priority', 'status', 'due_status', 'responsible_person', 'notes']
            display_df = mandatory_tasks[display_columns].copy()
            display_df.columns = ['작업명', '작업설명', '작업유형', '간격(시간)', '간격(사이클)', '간격(일)', '최종수행일', '최종수행시간', '최종수행사이클', '차기만료일', '차기만료시간', '차기만료사이클', '우선순위', '상태', '만료상태', '담당자', '비고']
            
            # 날짜 포맷팅
            for col in ['최종수행일', '차기만료일']:
                if col in display_df.columns:
                    display_df[col] = display_df[col].apply(lambda x: format_date(x))
            
            # 스프레드시트 형식으로 표시
            st.dataframe(display_df, width='stretch')
            
            # 작업 관리 버튼들 (관리자만)
            if is_admin():
                st.markdown("---")
                st.subheader("작업 관리")
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("새 작업 추가", key="add_task_btn"):
                        st.session_state.show_add_task = True
                with col2:
                    if st.button("작업 수정", key="edit_task_btn"):
                        st.session_state.show_edit_task = True
                with col3:
                    if st.button("작업 완료 등록", key="complete_task_btn"):
                        st.session_state.show_complete_task = True
        else:
            st.info("해당 항공기의 필수 작업이 없습니다.")
    
    # 새 작업 추가 폼
    if st.session_state.get('show_add_task', False):
        with st.expander("새 작업 추가", expanded=True):
            with st.form("add_task_form"):
                col1, col2 = st.columns(2)
                with col1:
                    task_name = st.text_input("작업명", key="add_task_name")
                    task_description = st.text_area("작업 설명", key="add_task_description")
                    task_type = st.selectbox("작업 유형", ["Scheduled", "Unscheduled", "Inspection", "Repair", "Modification"], key="add_task_type")
                    interval_hours = st.number_input("간격(시간)", min_value=0.0, key="add_interval_hours")
                    interval_cycles = st.number_input("간격(사이클)", min_value=0, key="add_interval_cycles")
                    interval_days = st.number_input("간격(일)", min_value=0, key="add_interval_days")
                
                with col2:
                    priority = st.selectbox("우선순위", ["High", "Medium", "Low"], key="add_priority")
                    responsible_person = st.text_input("담당자", key="add_responsible_person")
                    notes = st.text_area("비고", key="add_task_notes")
                
                if st.form_submit_button("작업 추가", type="primary"):
                    if task_name and task_description:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO mandatory_tasks 
                                (aircraft_id, task_name, task_description, task_type, interval_hours, interval_cycles, interval_days, priority, status, responsible_person, notes) 
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (selected_id, task_name, task_description, task_type, interval_hours, interval_cycles, interval_days, priority, 'Pending', responsible_person, notes))
                            conn.commit()
                            conn.close()
                            st.success("작업이 성공적으로 추가되었습니다!")
                            st.session_state.show_add_task = False
                            st.session_state['refresh_tasks'] = True
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    else:
                        st.error("필수 항목을 입력해주세요.")
                
                if st.form_submit_button("취소", type="secondary"):
                    st.session_state.show_add_task = False
                    st.rerun()
    
    # 작업 수정 폼
    if st.session_state.get('show_edit_task', False):
        with st.expander("작업 수정", expanded=True):
            # 작업 선택
            tasks_df = fetch_data(f"SELECT * FROM mandatory_tasks WHERE aircraft_id = {selected_id} ORDER BY task_name")
            if not tasks_df.empty:
                task_options = [f"{row['task_name']} - {row['task_description']}" for _, row in tasks_df.iterrows()]
                selected_task_idx = st.selectbox("수정할 작업 선택", range(len(task_options)), format_func=lambda x: task_options[x], key="edit_task_selector")
                
                if selected_task_idx is not None:
                    task_data = tasks_df.iloc[selected_task_idx]
                    
                    with st.form("edit_task_form"):
                        col1, col2 = st.columns(2)
                        with col1:
                            task_name = st.text_input("작업명", value=task_data['task_name'], key="edit_task_name")
                            task_description = st.text_area("작업 설명", value=task_data['task_description'], key="edit_task_description")
                            task_type = st.selectbox("작업 유형", ["Scheduled", "Unscheduled", "Inspection", "Repair", "Modification"], 
                                                   index=["Scheduled", "Unscheduled", "Inspection", "Repair", "Modification"].index(task_data['task_type']), key="edit_task_type")
                            interval_hours = st.number_input("간격(시간)", value=float(task_data['interval_hours'] or 0), min_value=0.0, key="edit_interval_hours")
                            interval_cycles = st.number_input("간격(사이클)", value=int(task_data['interval_cycles'] or 0), min_value=0, key="edit_interval_cycles")
                            interval_days = st.number_input("간격(일)", value=int(task_data['interval_days'] or 0), min_value=0, key="edit_interval_days")
                        
                        with col2:
                            priority = st.selectbox("우선순위", ["High", "Medium", "Low"], 
                                                  index=["High", "Medium", "Low"].index(task_data['priority']), key="edit_priority")
                            status = st.selectbox("상태", ["Pending", "In Progress", "Completed", "Cancelled"], 
                                                index=["Pending", "In Progress", "Completed", "Cancelled"].index(task_data['status']), key="edit_status")
                            responsible_person = st.text_input("담당자", value=task_data['responsible_person'], key="edit_responsible_person")
                            notes = st.text_area("비고", value=task_data['notes'], key="edit_task_notes")
                        
                        if st.form_submit_button("수정 완료", type="primary"):
                            try:
                                conn = get_connection()
                                cursor = conn.cursor()
                                cursor.execute('''
                                    UPDATE mandatory_tasks SET 
                                    task_name=?, task_description=?, task_type=?, interval_hours=?, interval_cycles=?, interval_days=?, 
                                    priority=?, status=?, responsible_person=?, notes=?
                                    WHERE id=?
                                ''', (task_name, task_description, task_type, interval_hours, interval_cycles, interval_days, priority, status, responsible_person, notes, task_data['id']))
                                conn.commit()
                                conn.close()
                                st.success("작업이 성공적으로 수정되었습니다!")
                                st.session_state.show_edit_task = False
                                st.session_state['refresh_tasks'] = True
                                st.rerun()
                            except Exception as e:
                                st.error(f"오류가 발생했습니다: {str(e)}")
                        
                        if st.form_submit_button("취소", type="secondary"):
                            st.session_state.show_edit_task = False
                            st.rerun()
            else:
                st.info("수정할 작업이 없습니다.")
    
    # 작업 완료 등록 폼
    if st.session_state.get('show_complete_task', False):
        with st.expander("작업 완료 등록", expanded=True):
            # 작업 선택
            tasks_df = fetch_data(f"SELECT * FROM mandatory_tasks WHERE aircraft_id = {selected_id} AND status != 'Completed' ORDER BY task_name")
            if not tasks_df.empty:
                task_options = [f"{row['task_name']} - {row['task_description']}" for _, row in tasks_df.iterrows()]
                selected_task_idx = st.selectbox("완료할 작업 선택", range(len(task_options)), format_func=lambda x: task_options[x], key="complete_task_selector")
                
                if selected_task_idx is not None:
                    task_data = tasks_df.iloc[selected_task_idx]
                    
                    with st.form("complete_task_form"):
                        col1, col2 = st.columns(2)
                        with col1:
                            performed_date = st.date_input("수행일", key="complete_performed_date")
                            performed_hours = st.number_input("수행 비행시간", value=float(task_data.get('last_performed_hours', 0) or 0), min_value=0.0, key="complete_performed_hours")
                            performed_cycles = st.number_input("수행 사이클", value=int(task_data.get('last_performed_cycles', 0) or 0), min_value=0, key="complete_performed_cycles")
                            technician = st.text_input("기술자", key="complete_technician")
                        
                        with col2:
                            work_order = st.text_input("작업지시서", key="complete_work_order")
                            notes = st.text_area("완료 비고", key="complete_notes")
                        
                        if st.form_submit_button("완료 등록", type="primary"):
                            if performed_date:
                                try:
                                    conn = get_connection()
                                    cursor = conn.cursor()
                                    
                                    # 작업 완료 등록
                                    cursor.execute('''
                                        INSERT INTO maintenance_task_history 
                                        (aircraft_id, task_id, task_name, performed_date, performed_hours, performed_cycles, technician, work_order, status, notes) 
                                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                    ''', (selected_id, task_data['id'], task_data['task_name'], performed_date, performed_hours, performed_cycles, technician, work_order, 'Completed', notes))
                                    
                                    # 작업 상태 업데이트
                                    cursor.execute('''
                                        UPDATE mandatory_tasks SET 
                                        last_performed_date=?, last_performed_hours=?, last_performed_cycles=?, status=?
                                        WHERE id=?
                                    ''', (performed_date, performed_hours, performed_cycles, 'Completed', task_data['id']))
                                    
                                    conn.commit()
                                    conn.close()
                                    st.success("작업 완료가 성공적으로 등록되었습니다!")
                                    st.session_state.show_complete_task = False
                                    st.session_state['refresh_tasks'] = True
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"오류가 발생했습니다: {str(e)}")
                            else:
                                st.error("수행일을 입력해주세요.")
                        
                        if st.form_submit_button("취소", type="secondary"):
                            st.session_state.show_complete_task = False
                            st.rerun()
            else:
                st.info("완료할 작업이 없습니다.")
    
    # 새 정비프로그램 등록 폼
    if st.session_state.get('show_add_mp', False):
        with st.expander("새 정비프로그램 등록", expanded=True):
            with st.form("add_mp_form"):
                col1, col2 = st.columns(2)
                with col1:
                    program_name = st.text_input("프로그램명", key="add_mp_name")
                    version = st.text_input("버전", key="add_mp_version")
                    effective_date = st.date_input("시행일", key="add_mp_effective_date")
                    approval_authority = st.text_input("승인 기관", key="add_mp_authority")
                
                with col2:
                    status = st.selectbox("상태", ["Active", "Inactive", "Suspended"], key="add_mp_status")
                    notes = st.text_area("비고", key="add_mp_notes")
                
                if st.form_submit_button("정비프로그램 등록", type="primary"):
                    if program_name and version and effective_date and approval_authority:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO maintenance_programs 
                                (aircraft_id, program_name, version, effective_date, approval_authority, status, notes) 
                                VALUES (?, ?, ?, ?, ?, ?, ?)
                            ''', (int(selected_id), program_name, version, effective_date, approval_authority, status, notes))
                            
                            new_record_id = cursor.lastrowid
                            conn.commit()
                            conn.close()
                            
                            # 감사 로그 기록 (메인 트랜잭션 완료 후)
                            user_info = get_user_info()
                            if user_info:
                                log_audit(
                                    table_name='maintenance_programs',
                                    record_id=new_record_id,
                                    action='INSERT',
                                    field_name='ALL_FIELDS',
                                    old_value=None,
                                    new_value=f"프로그램명: {program_name}, 버전: {version}",
                                    user_id=user_info['user_id'],
                                    username=user_info['username'],
                                    ip_address=user_info['ip_address'],
                                    user_agent=user_info['user_agent']
                                )
                            
                            st.success("정비프로그램이 성공적으로 등록되었습니다!")
                            st.session_state.show_add_mp = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    else:
                        st.error("필수 항목을 입력해주세요.")
                
                if st.form_submit_button("취소", type="secondary"):
                    st.session_state.show_add_mp = False
                    st.rerun()
    
    # PDF 업로드 폼
    if st.session_state.get('show_upload_mp', False):
        upload_id = st.session_state.get('upload_mp_id')
        if upload_id:
            with st.expander("PDF 업로드", expanded=True):
                uploaded_file = st.file_uploader("PDF 파일을 선택하세요", type=['pdf'], key="mp_upload")
                if uploaded_file is not None:
                    if st.button("업로드", key="upload_mp_btn"):
                        try:
                            # 파일 저장
                            os.makedirs('maintenance_programs', exist_ok=True)
                            file_path = f"maintenance_programs/{uploaded_file.name}"
                            with open(file_path, "wb") as f:
                                f.write(uploaded_file.getbuffer())
                            
                            # 데이터베이스 업데이트
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                UPDATE maintenance_programs SET file_path=?, file_name=? WHERE id=?
                            ''', (file_path, uploaded_file.name, upload_id))
                            conn.commit()
                            conn.close()
                            
                            st.success("PDF가 성공적으로 업로드되었습니다!")
                            st.session_state.show_upload_mp = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                
                if st.button("취소", key="cancel_upload_mp"):
                    st.session_state.show_upload_mp = False
                    st.rerun()
    
    # 정비프로그램 수정 폼
    if st.session_state.get('show_edit_mp', False):
        edit_id = st.session_state.get('edit_mp_id')
        if edit_id:
            # 기존 데이터 가져오기
            mp_data = fetch_data(f"SELECT * FROM maintenance_programs WHERE id = {edit_id}").iloc[0]
            
            with st.expander("정비프로그램 수정", expanded=True):
                with st.form("edit_mp_form"):
                    col1, col2 = st.columns(2)
                    with col1:
                        program_name = st.text_input("프로그램명", value=mp_data['program_name'], key="edit_mp_name")
                        version = st.text_input("버전", value=mp_data['version'], key="edit_mp_version")
                        effective_date = st.date_input("시행일", value=datetime.strptime(mp_data['effective_date'], '%Y-%m-%d').date() if mp_data['effective_date'] else None, key="edit_mp_effective_date")
                        approval_authority = st.text_input("승인 기관", value=mp_data['approval_authority'], key="edit_mp_authority")
                    
                    with col2:
                        status = st.selectbox("상태", ["Active", "Inactive", "Suspended"], 
                                            index=["Active", "Inactive", "Suspended"].index(mp_data['status']), key="edit_mp_status")
                        notes = st.text_area("비고", value=mp_data['notes'], key="edit_mp_notes")
                    
                    if st.form_submit_button("수정 완료", type="primary"):
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                UPDATE maintenance_programs SET 
                                program_name=?, version=?, effective_date=?, approval_authority=?, status=?, notes=?
                                WHERE id=?
                            ''', (program_name, version, effective_date, approval_authority, status, notes, edit_id))
                            conn.commit()
                            conn.close()
                            st.success("정비프로그램이 성공적으로 수정되었습니다!")
                            st.session_state.show_edit_mp = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    
                    if st.form_submit_button("취소", type="secondary"):
                        st.session_state.show_edit_mp = False
                        st.rerun()

def adsb_modifications_management():
    """AD/SB/개조·수리 관리"""
    st.subheader("AD/SB/개조·수리 관리")
    st.markdown("---")
    
    # 항공기 목록 가져오기
    aircraft_df = fetch_data("SELECT id, registration, manufacturer, model, variant FROM aircraft ORDER BY registration")
    
    if aircraft_df.empty:
        st.warning("등록된 항공기가 없습니다. 먼저 항공기를 등록해주세요.")
        return
    
    # 항공기 선택
    col1, col2 = st.columns([2, 1])
    with col1:
        st.write("**항공기 선택:**")
        aircraft_options = [f"{row['registration']} - {row['manufacturer']} {row['model']} {row['variant']}" for _, row in aircraft_df.iterrows()]
        selected_aircraft = st.selectbox("항공기를 선택하세요", aircraft_options, key="adsb_aircraft_selector")
    
    with col2:
        st.write("**관리자 기능:**")
        if is_admin():
            if st.button("새 문서 등록", key="add_adsb_btn"):
                st.session_state.show_add_adsb = True
        else:
            st.info("관리자만 문서 등록 가능")
    
    # 선택된 항공기의 AD/SB/개조·수리 정보 표시
    if selected_aircraft:
        selected_id = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['id']
        selected_registration = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['registration']
        
        st.markdown(f"### 📋 {selected_registration} AD/SB/개조·수리 현황")
        
        # AD/SB/개조·수리 데이터 가져오기 (캐싱 적용, 항공기가 선택된 경우에만)
        # selected_id가 정수인지 확인하고 변환
        aircraft_id = int(selected_id) if selected_id else None
        cache_key = f"adsb_modifications_{aircraft_id}"
        
        # 캐시된 데이터가 없거나 새로고침이 필요한 경우에만 데이터베이스에서 가져오기
        if (cache_key not in st.session_state or 
            st.session_state.get('refresh_adsb', False) or 
            st.session_state.get('current_adsb_aircraft') != aircraft_id):
            adsb_df = fetch_data(f"SELECT * FROM adsb_modifications WHERE aircraft_id = {aircraft_id} ORDER BY document_type, document_number")
            
            # 데이터를 세션 상태에 캐싱
            st.session_state[cache_key] = adsb_df
            st.session_state['refresh_adsb'] = False
            st.session_state['current_adsb_aircraft'] = aircraft_id
        
        # 캐시된 데이터 사용
        adsb_df = st.session_state[cache_key]
        
        # 디버깅 정보
        st.info(f"선택된 항공기 ID: {aircraft_id} (타입: {type(aircraft_id)}), AD/SB/개조·수리 데이터 개수: {len(adsb_df)}")
        
        # 관리자 기능 - 새 문서 등록 버튼
        if is_admin():
            st.markdown("---")
            if st.button("새 문서 등록", key="add_adsb_btn_main"):
                st.session_state.show_add_adsb = True
                st.rerun()
        
        # 통계는 매번 새로 계산 (캐시하지 않음)
        if not adsb_df.empty:
            total_docs = len(adsb_df)
            complied = len(adsb_df[adsb_df['compliance_status'] == 'Complied'])
            not_yet = len(adsb_df[adsb_df['compliance_status'] == 'Not yet'])
            na = len(adsb_df[adsb_df['compliance_status'] == 'NA'])
        else:
            total_docs = 0
            complied = 0
            not_yet = 0
            na = 0
            
            # 관리자 기능 (데이터가 없을 때)
            if is_admin():
                st.markdown("---")
                if st.button("새 문서 등록", key="add_adsb_btn_empty"):
                    st.session_state.show_add_adsb = True
                    st.rerun()
        
        # 통계 표시
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("총 문서수", total_docs)
        with col2:
            st.metric("준수완료", complied)
        with col3:
            st.metric("미준수", not_yet)
        with col4:
            st.metric("해당없음", na)
        
        # 상태판 (스프레드시트 형식)
        st.markdown("---")
        st.subheader("상태판")
        
        if not adsb_df.empty:
            # 표시할 컬럼 선택 및 이름 변경
            display_columns = ['document_type', 'document_number', 'title', 'issue_date', 'effective_date', 'compliance_status', 'compliance_date', 'compliance_hours', 'compliance_cycles', 'compliance_notes', 'reference_document', 'responsible_person', 'inspector', 'priority', 'status']
            display_df = adsb_df[display_columns].copy()
            display_df.columns = ['문서유형', '문서번호', '제목', '발행일', '시행일', '준수상태', '준수일', '준수비행시간', '준수사이클', '준수비고', '참조문서', '담당자', '검사자', '우선순위', '상태']
            
            # 스프레드시트 형식으로 표시
            st.dataframe(display_df, width='stretch')
            
            # 관리자용 행 선택 및 삭제 기능
            if is_admin():
                st.write("**삭제할 문서를 선택하세요:**")
                doc_options = [f"{row['문서유형']}-{row['문서번호']} - {row['제목']}" for _, row in display_df.iterrows()]
                selected_doc_idx = st.selectbox("문서 선택", range(len(doc_options)), format_func=lambda x: doc_options[x], key="delete_doc_selector")
                
                if selected_doc_idx is not None:
                    selected_doc = display_df.iloc[selected_doc_idx]
                    st.warning(f"선택된 문서: {selected_doc['문서유형']}-{selected_doc['문서번호']} - {selected_doc['제목']}")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("선택한 문서 삭제", key="delete_selected_doc", type="primary"):
                            st.session_state.show_delete_confirm = True
                            st.session_state.selected_doc_indices = [selected_doc_idx]
                    with col2:
                        st.info("⚠️ 삭제된 문서는 복구할 수 없습니다.")
            
            # 문서 관리 버튼들 (관리자만)
            if is_admin():
                st.markdown("---")
                st.subheader("문서 관리")
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    if st.button("새 문서 등록", key="add_doc_btn"):
                        st.session_state.show_add_adsb = True
                with col2:
                    if st.button("문서 수정", key="edit_doc_btn"):
                        st.session_state.show_edit_adsb = True
                with col3:
                    if st.button("준수 상태 변경", key="change_status_btn"):
                        st.session_state.show_change_status = True
                with col4:
                    if st.button("첨부파일 관리", key="manage_attachments_btn"):
                        st.session_state.show_manage_attachments = True
        else:
            st.info("해당 항공기의 AD/SB/개조·수리 문서가 없습니다.")
    
    # 새 문서 등록 폼
    if st.session_state.get('show_add_adsb', False):
        with st.expander("새 문서 등록", expanded=True):
            with st.form("add_adsb_form"):
                col1, col2 = st.columns(2)
                with col1:
                    document_type = st.selectbox("문서 유형", ["AD", "SB", "Modification", "Repair"], key="add_document_type")
                    document_number = st.text_input("문서번호", key="add_document_number")
                    title = st.text_input("제목", key="add_title")
                    issue_date = st.date_input("발행일", key="add_issue_date")
                    effective_date = st.date_input("시행일", key="add_effective_date")
                    compliance_status = st.selectbox("준수상태", ["Complied", "Not yet", "NA"], key="add_compliance_status")
                
                with col2:
                    compliance_date = st.date_input("준수일", key="add_compliance_date")
                    compliance_hours = st.number_input("준수 비행시간", min_value=0.0, key="add_compliance_hours")
                    compliance_cycles = st.number_input("준수 사이클", min_value=0, key="add_compliance_cycles")
                    compliance_notes = st.text_area("준수 비고", key="add_compliance_notes")
                    reference_document = st.text_input("참조문서", key="add_reference_document")
                    responsible_person = st.text_input("담당자", key="add_responsible_person")
                
                col3, col4 = st.columns(2)
                with col3:
                    inspector = st.text_input("검사자", key="add_inspector")
                    priority = st.selectbox("우선순위", ["High", "Medium", "Low"], key="add_priority")
                    status = st.selectbox("상태", ["Active", "Inactive", "Completed"], key="add_status")
                
                with col4:
                    notes = st.text_area("비고", key="add_adsb_notes")
                
                if st.form_submit_button("문서 등록", type="primary"):
                    if document_type and document_number and title:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO adsb_modifications 
                                (aircraft_id, document_type, document_number, title, issue_date, effective_date, compliance_status, compliance_date, compliance_hours, compliance_cycles, compliance_notes, reference_document, responsible_person, inspector, priority, status, notes) 
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (int(selected_id), document_type, document_number, title, issue_date, effective_date, compliance_status, compliance_date, compliance_hours, compliance_cycles, compliance_notes, reference_document, responsible_person, inspector, priority, status, notes))
                            
                            new_record_id = cursor.lastrowid
                            conn.commit()
                            conn.close()
                            
                            # 감사 로그 기록 (메인 트랜잭션 완료 후)
                            user_info = get_user_info()
                            if user_info:
                                log_audit(
                                    table_name='adsb_modifications',
                                    record_id=new_record_id,
                                    action='INSERT',
                                    field_name='ALL_FIELDS',
                                    old_value=None,
                                    new_value=f"문서 유형: {document_type}, 문서 번호: {document_number}, 제목: {title}",
                                    user_id=user_info['user_id'],
                                    username=user_info['username'],
                                    ip_address=user_info['ip_address'],
                                    user_agent=user_info['user_agent']
                                )
                            
                            st.success("문서가 성공적으로 등록되었습니다!")
                            st.session_state.show_add_adsb = False
                            st.session_state['refresh_adsb'] = True
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    else:
                        st.error("필수 항목을 입력해주세요.")
                
                if st.form_submit_button("취소", type="secondary"):
                    st.session_state.show_add_adsb = False
                    st.rerun()
    
    # 문서 수정 폼
    if st.session_state.get('show_edit_adsb', False):
        with st.expander("문서 수정", expanded=True):
            # 문서 선택
            docs_df = fetch_data(f"SELECT * FROM adsb_modifications WHERE aircraft_id = {selected_id} ORDER BY document_type, document_number")
            if not docs_df.empty:
                doc_options = [f"{row['document_type']}-{row['document_number']} - {row['title']}" for _, row in docs_df.iterrows()]
                selected_doc_idx = st.selectbox("수정할 문서 선택", range(len(doc_options)), format_func=lambda x: doc_options[x], key="edit_doc_selector")
                
                if selected_doc_idx is not None:
                    doc_data = docs_df.iloc[selected_doc_idx]
                    
                    with st.form("edit_adsb_form"):
                        col1, col2 = st.columns(2)
                        with col1:
                            document_type = st.selectbox("문서 유형", ["AD", "SB", "Modification", "Repair"], 
                                                       index=["AD", "SB", "Modification", "Repair"].index(doc_data['document_type']), key="edit_document_type")
                            document_number = st.text_input("문서번호", value=doc_data['document_number'], key="edit_document_number")
                            title = st.text_input("제목", value=doc_data['title'], key="edit_title")
                            issue_date = st.date_input("발행일", value=datetime.strptime(doc_data['issue_date'], '%Y-%m-%d').date() if doc_data['issue_date'] else None, key="edit_issue_date")
                            effective_date = st.date_input("시행일", value=datetime.strptime(doc_data['effective_date'], '%Y-%m-%d').date() if doc_data['effective_date'] else None, key="edit_effective_date")
                            compliance_status = st.selectbox("준수상태", ["Complied", "Not yet", "NA"], 
                                                           index=["Complied", "Not yet", "NA"].index(doc_data['compliance_status']), key="edit_compliance_status")
                        
                        with col2:
                            compliance_date = st.date_input("준수일", value=datetime.strptime(doc_data['compliance_date'], '%Y-%m-%d').date() if doc_data['compliance_date'] else None, key="edit_compliance_date")
                            compliance_hours = st.number_input("준수 비행시간", value=float(doc_data['compliance_hours'] or 0), min_value=0.0, key="edit_compliance_hours")
                            compliance_cycles = st.number_input("준수 사이클", value=int(doc_data['compliance_cycles'] or 0), min_value=0, key="edit_compliance_cycles")
                            compliance_notes = st.text_area("준수 비고", value=doc_data['compliance_notes'], key="edit_compliance_notes")
                            reference_document = st.text_input("참조문서", value=doc_data['reference_document'], key="edit_reference_document")
                            responsible_person = st.text_input("담당자", value=doc_data['responsible_person'], key="edit_responsible_person")
                        
                        col3, col4 = st.columns(2)
                        with col3:
                            inspector = st.text_input("검사자", value=doc_data['inspector'], key="edit_inspector")
                            priority = st.selectbox("우선순위", ["High", "Medium", "Low"], 
                                                  index=["High", "Medium", "Low"].index(doc_data['priority']), key="edit_priority")
                            status = st.selectbox("상태", ["Active", "Inactive", "Completed"], 
                                                index=["Active", "Inactive", "Completed"].index(doc_data['status']), key="edit_status")
                        
                        with col4:
                            notes = st.text_area("비고", value=doc_data['notes'], key="edit_adsb_notes")
                        
                        if st.form_submit_button("수정 완료", type="primary"):
                            try:
                                conn = get_connection()
                                cursor = conn.cursor()
                                cursor.execute('''
                                    UPDATE adsb_modifications SET 
                                    document_type=?, document_number=?, title=?, issue_date=?, effective_date=?, compliance_status=?, 
                                    compliance_date=?, compliance_hours=?, compliance_cycles=?, compliance_notes=?, reference_document=?, 
                                    responsible_person=?, inspector=?, priority=?, status=?, notes=?
                                    WHERE id=?
                                ''', (document_type, document_number, title, issue_date, effective_date, compliance_status, compliance_date, compliance_hours, compliance_cycles, compliance_notes, reference_document, responsible_person, inspector, priority, status, notes, doc_data['id']))
                                conn.commit()
                                conn.close()
                                st.success("문서가 성공적으로 수정되었습니다!")
                                st.session_state.show_edit_adsb = False
                                st.session_state['refresh_adsb'] = True
                                st.rerun()
                            except Exception as e:
                                st.error(f"오류가 발생했습니다: {str(e)}")
                        
                        if st.form_submit_button("취소", type="secondary"):
                            st.session_state.show_edit_adsb = False
                            st.rerun()
            else:
                st.info("수정할 문서가 없습니다.")
    
    # 준수 상태 변경 폼
    if st.session_state.get('show_change_status', False):
        with st.expander("준수 상태 변경", expanded=True):
            # 문서 선택
            docs_df = fetch_data(f"SELECT * FROM adsb_modifications WHERE aircraft_id = {selected_id} ORDER BY document_type, document_number")
            if not docs_df.empty:
                doc_options = [f"{row['document_type']}-{row['document_number']} - {row['title']}" for _, row in docs_df.iterrows()]
                selected_doc_idx = st.selectbox("상태 변경할 문서 선택", range(len(doc_options)), format_func=lambda x: doc_options[x], key="change_status_selector")
                
                if selected_doc_idx is not None:
                    doc_data = docs_df.iloc[selected_doc_idx]
                    
                    with st.form("change_status_form"):
                        st.write(f"**선택된 문서:** {doc_data['document_type']}-{doc_data['document_number']} - {doc_data['title']}")
                        st.write(f"**현재 준수상태:** {doc_data['compliance_status']}")
                        
                        new_status = st.selectbox("새 준수상태", ["Complied", "Not yet", "NA"], key="new_compliance_status")
                        
                        if new_status == "Complied":
                            compliance_date = st.date_input("준수일", key="change_compliance_date")
                            compliance_hours = st.number_input("준수 비행시간", value=float(doc_data.get('compliance_hours', 0) or 0), min_value=0.0, key="change_compliance_hours")
                            compliance_cycles = st.number_input("준수 사이클", value=int(doc_data.get('compliance_cycles', 0) or 0), min_value=0, key="change_compliance_cycles")
                            compliance_notes = st.text_area("준수 비고", value=doc_data.get('compliance_notes', ''), key="change_compliance_notes")
                        else:
                            compliance_date = None
                            compliance_hours = None
                            compliance_cycles = None
                            compliance_notes = st.text_area("비고", key="change_notes")
                        
                        if st.form_submit_button("상태 변경", type="primary"):
                            try:
                                conn = get_connection()
                                cursor = conn.cursor()
                                cursor.execute('''
                                    UPDATE adsb_modifications SET 
                                    compliance_status=?, compliance_date=?, compliance_hours=?, compliance_cycles=?, compliance_notes=?
                                    WHERE id=?
                                ''', (new_status, compliance_date, compliance_hours, compliance_cycles, compliance_notes, doc_data['id']))
                                conn.commit()
                                conn.close()
                                st.success("준수 상태가 성공적으로 변경되었습니다!")
                                st.session_state.show_change_status = False
                                st.session_state['refresh_adsb'] = True
                                st.rerun()
                            except Exception as e:
                                st.error(f"오류가 발생했습니다: {str(e)}")
                        
                        if st.form_submit_button("취소", type="secondary"):
                            st.session_state.show_change_status = False
                            st.rerun()
            else:
                st.info("상태를 변경할 문서가 없습니다.")
    
    # 첨부파일 관리 폼
    if st.session_state.get('show_manage_attachments', False):
        with st.expander("첨부파일 관리", expanded=True):
            # 문서 선택
            docs_df = fetch_data(f"SELECT * FROM adsb_modifications WHERE aircraft_id = {selected_id} ORDER BY document_type, document_number")
            if not docs_df.empty:
                doc_options = [f"{row['document_type']}-{row['document_number']} - {row['title']}" for _, row in docs_df.iterrows()]
                selected_doc_idx = st.selectbox("첨부파일 관리할 문서 선택", range(len(doc_options)), format_func=lambda x: doc_options[x], key="manage_attachments_selector")
                
                if selected_doc_idx is not None:
                    doc_data = docs_df.iloc[selected_doc_idx]
                    
                    st.write(f"**선택된 문서:** {doc_data['document_type']}-{doc_data['document_number']} - {doc_data['title']}")
                    
                    # 파일 업로드
                    uploaded_file = st.file_uploader("파일을 선택하세요", type=['pdf', 'doc', 'docx', 'xls', 'xlsx'], key="adsb_file_upload")
                    if uploaded_file is not None:
                        if st.button("업로드", key="upload_adsb_file_btn"):
                            try:
                                # 파일 저장
                                os.makedirs('adsb_attachments', exist_ok=True)
                                file_path = f"adsb_attachments/{uploaded_file.name}"
                                with open(file_path, "wb") as f:
                                    f.write(uploaded_file.getbuffer())
                                
                                # 데이터베이스 업데이트
                                conn = get_connection()
                                cursor = conn.cursor()
                                cursor.execute('''
                                    UPDATE adsb_modifications SET file_path=?, file_name=? WHERE id=?
                                ''', (file_path, uploaded_file.name, doc_data['id']))
                                conn.commit()
                                conn.close()
                                
                                st.success("파일이 성공적으로 업로드되었습니다!")
                                st.session_state.show_manage_attachments = False
                                st.session_state['refresh_adsb'] = True
                                st.rerun()
                            except Exception as e:
                                st.error(f"오류가 발생했습니다: {str(e)}")
                    
                    # 파일 다운로드
                    if doc_data['file_path'] and os.path.exists(doc_data['file_path']):
                        with open(doc_data['file_path'], 'rb') as f:
                            st.download_button("파일 다운로드", f.read(), file_name=doc_data['file_name'], key="download_adsb_file_btn")
                    
                    if st.button("취소", key="cancel_manage_attachments"):
                        st.session_state.show_manage_attachments = False
                        st.rerun()
            else:
                st.info("첨부파일을 관리할 문서가 없습니다.")
    
    # 문서 삭제 확인
    if st.session_state.get('show_delete_confirm', False):
        with st.expander("문서 삭제 확인", expanded=True):
            selected_indices = st.session_state.get('selected_doc_indices', [])
            selected_aircraft_id = st.session_state.get('current_adsb_aircraft')
            
            if selected_aircraft_id:
                # 현재 항공기의 문서 데이터 다시 가져오기
                current_adsb_df = fetch_data(f"SELECT * FROM adsb_modifications WHERE aircraft_id = {selected_aircraft_id} ORDER BY document_type, document_number")
                
                st.error(f"⚠️ 정말로 선택한 {len(selected_indices)}개의 문서를 삭제하시겠습니까?")
                st.warning("이 작업은 되돌릴 수 없습니다!")
                
                # 선택된 문서 목록 표시
                if selected_indices and not current_adsb_df.empty:
                    st.write("**삭제될 문서 목록:**")
                    for idx in selected_indices:
                        if idx < len(current_adsb_df):
                            doc = current_adsb_df.iloc[idx]
                            st.write(f"- {doc['document_type']}-{doc['document_number']} - {doc['title']}")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("삭제 확인", key="confirm_delete_btn", type="primary"):
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            deleted_count = 0
                            for idx in selected_indices:
                                if idx < len(current_adsb_df):
                                    doc_id = current_adsb_df.iloc[idx]['id']
                                    cursor.execute('DELETE FROM adsb_modifications WHERE id = ?', (doc_id,))
                                    deleted_count += 1
                            
                            conn.commit()
                            conn.close()
                            st.success(f"{deleted_count}개의 문서가 삭제되었습니다!")
                            st.session_state.show_delete_confirm = False
                            st.session_state.selected_doc_indices = []
                            st.session_state['refresh_adsb'] = True
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                
                with col2:
                    if st.button("취소", key="cancel_delete_btn"):
                        st.session_state.show_delete_confirm = False
                        st.session_state.selected_doc_indices = []
                        st.rerun()
            else:
                st.error("항공기가 선택되지 않았습니다.")
                if st.button("닫기", key="close_delete_confirm"):
                    st.session_state.show_delete_confirm = False
                    st.rerun()

def ops_equipment_management():
    """운항·장비 구성 관리"""
    st.subheader(f"{get_text('ops_equipment_management')}")
    st.markdown("---")
    
    # 항공기 목록 가져오기
    aircraft_df = fetch_data("SELECT id, registration, manufacturer, model, variant FROM aircraft ORDER BY registration")
    
    if aircraft_df.empty:
        st.warning("등록된 항공기가 없습니다. 먼저 항공기를 등록해주세요.")
        return
    
    # 항공기 선택
    col1, col2 = st.columns([2, 1])
    with col1:
        st.write("**항공기 선택:**")
        aircraft_options = [f"{row['registration']} - {row['manufacturer']} {row['model']} {row['variant']}" for _, row in aircraft_df.iterrows()]
        selected_aircraft = st.selectbox("항공기를 선택하세요", aircraft_options, key="ops_equipment_selector")
    
    with col2:
        st.write("**관리자 기능:**")
        if is_admin():
            if st.button("새 장비 등록", key="add_equipment_btn"):
                st.session_state.show_add_equipment_config = True
                st.rerun()
        else:
            st.info("관리자만 장비 등록 가능")
    
    # 선택된 항공기의 운항·장비 구성 정보 표시
    if selected_aircraft:
        selected_id = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['id']
        selected_registration = aircraft_df.iloc[aircraft_options.index(selected_aircraft)]['registration']
        
        st.markdown(f"### ⚙️ {selected_registration} 운항·장비 구성 현황")
        
        # selected_id가 정수인지 확인하고 변환
        aircraft_id = int(selected_id) if selected_id else None
        
        # 디버깅 정보
        st.info(f"선택된 항공기 ID: {aircraft_id} (타입: {type(aircraft_id)})")
        
        # 운항·장비 구성 통계 표시
        col1, col2, col3, col4, col5 = st.columns(5)
        
        # 장비 구성 통계
        equipment_count = fetch_data(f"SELECT COUNT(*) as count FROM equipment_configuration WHERE aircraft_id = {aircraft_id}").iloc[0]['count']
        with col1:
            st.metric("장비 구성", equipment_count)
        
        # MEL Item 통계
        mel_count = fetch_data(f"SELECT COUNT(*) as count FROM mel_items WHERE aircraft_id = {aircraft_id}").iloc[0]['count']
        with col2:
            st.metric("MEL Items", mel_count)
        
        # FDR/CVR 통계
        fdr_cvr_count = fetch_data(f"SELECT COUNT(*) as count FROM fdr_cvr_status WHERE aircraft_id = {aircraft_id}").iloc[0]['count']
        with col3:
            st.metric("FDR/CVR", fdr_cvr_count)
        
        # 비상장비 통계
        emergency_count = fetch_data(f"SELECT COUNT(*) as count FROM emergency_equipment WHERE aircraft_id = {aircraft_id}").iloc[0]['count']
        with col4:
            st.metric("비상장비", emergency_count)
        
        # 소프트웨어 통계
        software_count = fetch_data(f"SELECT COUNT(*) as count FROM software_security WHERE aircraft_id = {aircraft_id}").iloc[0]['count']
        with col5:
            st.metric("소프트웨어", software_count)
        
        st.markdown("---")
        
        # 하위 메뉴
        submenu_options = [
            get_text('equipment_configuration'), 
            get_text('mel_items'), 
            get_text('fdr_cvr_status'), 
            get_text('emergency_equipment'), 
            get_text('software_security')
        ]
        
        submenu_option = st.radio(
            "관리할 항목을 선택하세요:",
            submenu_options,
            horizontal=True,
            key="ops_equipment_submenu"
        )
        
        if submenu_option == get_text('equipment_configuration'):
            equipment_configuration_management(aircraft_id, selected_registration)
        elif submenu_option == get_text('mel_items'):
            mel_items_management(aircraft_id, selected_registration)
        elif submenu_option == get_text('fdr_cvr_status'):
            fdr_cvr_management(aircraft_id, selected_registration)
        elif submenu_option == get_text('emergency_equipment'):
            emergency_equipment_management(aircraft_id, selected_registration)
        elif submenu_option == get_text('software_security'):
            software_security_management(aircraft_id, selected_registration)

def equipment_configuration_management(aircraft_id, aircraft_registration):
    """장비 형상·자격 관리"""
    st.subheader(f"{get_text('equipment_configuration_management')}")
    st.markdown("---")
    
    # 장비 구성 데이터 가져오기
    equipment_df = fetch_data(f"SELECT * FROM equipment_configuration WHERE aircraft_id = {aircraft_id} ORDER BY equipment_type, equipment_name")
    
    # 디버깅 정보
    st.info(f"장비 구성 - 항공기 ID: {aircraft_id}, 데이터 개수: {len(equipment_df)}")
    
    if not equipment_df.empty:
        # 통계 표시
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            total_equipment = len(equipment_df)
            st.metric("총 장비수", total_equipment)
        with col2:
            rvsm_qualified = len(equipment_df[equipment_df['rvsm_qualified'] == 1])
            st.metric("RVSM 자격", rvsm_qualified)
        with col3:
            adsb_qualified = len(equipment_df[equipment_df['adsb_qualified'] == 1])
            st.metric("ADS-B 자격", adsb_qualified)
        with col4:
            active_equipment = len(equipment_df[equipment_df['status'] == 'Active'])
            st.metric("활성 장비", active_equipment)
        
        # 장비 목록 표시
        st.markdown("---")
        st.subheader("장비 목록")
        
        display_columns = ['id', 'equipment_type', 'equipment_name', 'part_number', 'serial_number', 
                          'certification_status', 'rvsm_qualified', 'adsb_qualified', 'tcas_qualified', 
                          'taws_qualified', 'last_inspection_date', 'next_inspection_date', 'status']
        display_df = equipment_df[display_columns].copy()
        display_df.columns = ['ID', '장비유형', '장비명', '부품번호', '시리얼번호', '인증상태', 'RVSM', 'ADS-B', 'TCAS', 'TAWS', '최종점검일', '차기점검일', '상태']
        
        # 날짜 포맷팅
        for col in ['최종점검일', '차기점검일']:
            if col in display_df.columns:
                display_df[col] = display_df[col].apply(lambda x: format_date(x))
        
        # Boolean 값 포맷팅
        for col in ['RVSM', 'ADS-B', 'TCAS', 'TAWS']:
            if col in display_df.columns:
                display_df[col] = display_df[col].apply(lambda x: '✓' if x == 1 else '✗')
        
        st.dataframe(display_df, width='stretch')
        
        # 관리자 기능 - 항상 표시
        if is_admin():
            st.markdown("---")
            st.subheader("장비 관리")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("새 장비 등록", key="add_equipment_config_btn"):
                    st.session_state.show_add_equipment_config = True
                    st.rerun()
            with col2:
                if st.button("장비 수정", key="edit_equipment_config_btn"):
                    st.session_state.show_edit_equipment_config = True
                    st.rerun()
            with col3:
                if st.button("장비 삭제", key="delete_equipment_config_btn"):
                    st.session_state.show_delete_equipment_config = True
                    st.rerun()
            with col4:
                if st.button("데이터 초기화", key="reset_equipment_data_btn", type="secondary"):
                    st.session_state.show_reset_equipment_confirm = True
                    st.rerun()
        
        # 각 장비별 수정/삭제 버튼 (데이터가 있을 때만)
        if not equipment_df.empty and is_admin():
            st.markdown("---")
            st.subheader("기존 장비 목록")
            
            for idx, row in equipment_df.iterrows():
                with st.expander(f"장비: {row['equipment_name']} - {row['equipment_type']}", expanded=False):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("수정", key=f"edit_equipment_{row['id']}"):
                            st.session_state.show_edit_equipment_config = True
                            st.session_state.edit_equipment_id = row['id']
                            st.rerun()
                    
                    with col2:
                        if st.button("삭제", key=f"delete_equipment_{row['id']}"):
                            if st.session_state.get(f'confirm_delete_equipment_{row["id"]}', False):
                                try:
                                    conn = get_connection()
                                    cursor = conn.cursor()
                                    cursor.execute('DELETE FROM equipment_configuration WHERE id = ?', (row['id'],))
                                    
                                    # 감사 로그 기록
                                    user_info = get_user_info()
                                    if user_info:
                                        log_audit(
                                            table_name='equipment_configuration',
                                            record_id=row['id'],
                                            action='DELETE',
                                            field_name='ALL_FIELDS',
                                            old_value=f"장비: {row['equipment_name']}, 유형: {row['equipment_type']}",
                                            new_value=None,
                                            user_id=user_info['user_id'],
                                            username=user_info['username'],
                                            ip_address=user_info['ip_address'],
                                            user_agent=user_info['user_agent']
                                        )
                                    
                                    conn.commit()
                                    conn.close()
                                    st.success("장비가 삭제되었습니다!")
                                    st.session_state[f'confirm_delete_equipment_{row["id"]}'] = False
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"오류가 발생했습니다: {str(e)}")
                            else:
                                st.session_state[f'confirm_delete_equipment_{row["id"]}'] = True
                                st.rerun()
                    
                    with col3:
                        if st.session_state.get(f'confirm_delete_equipment_{row["id"]}', False):
                            st.warning("⚠️ 정말로 삭제하시겠습니까?")
    else:
        # 데이터가 없어도 관리자 기능은 표시
        if is_admin():
            st.markdown("---")
            st.subheader("장비 관리")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("새 장비 등록", key="add_equipment_config_btn"):
                    st.session_state.show_add_equipment_config = True
                    st.rerun()
            with col2:
                if st.button("장비 수정", key="edit_equipment_config_btn"):
                    st.session_state.show_edit_equipment_config = True
                    st.rerun()
            with col3:
                if st.button("장비 삭제", key="delete_equipment_config_btn"):
                    st.session_state.show_delete_equipment_config = True
                    st.rerun()
            with col4:
                if st.button("데이터 초기화", key="reset_equipment_data_btn", type="secondary"):
                    st.session_state.show_reset_equipment_confirm = True
                    st.rerun()
        else:
            st.info("해당 항공기의 장비 구성 정보가 없습니다.")
    
    # 디버깅 정보
    if st.session_state.get('show_add_equipment_config', False):
        st.info("장비 등록 폼이 표시됩니다.")
    
    # 새 장비 등록 폼
    if st.session_state.get('show_add_equipment_config', False):
        with st.expander("새 장비 등록", expanded=True):
            with st.form("add_equipment_config_form"):
                col1, col2 = st.columns(2)
                with col1:
                    equipment_type = st.selectbox("장비 유형", ["Navigation", "Communication", "Surveillance", "Weather", "Other"], key="add_equipment_type")
                    equipment_name = st.text_input("장비명", key="add_equipment_name")
                    part_number = st.text_input("부품번호", key="add_part_number")
                    serial_number = st.text_input("시리얼번호", key="add_serial_number")
                    installation_date = st.date_input("설치일", key="add_installation_date")
                    certification_status = st.selectbox("인증상태", ["Valid", "Expired", "Pending", "Invalid"], key="add_certification_status")
                
                with col2:
                    rvsm_qualified = st.checkbox("RVSM 자격", key="add_rvsm_qualified")
                    rnp_pnb_qualified = st.checkbox("RNP/PNB 자격", key="add_rnp_pnb_qualified")
                    adsb_qualified = st.checkbox("ADS-B 자격", key="add_adsb_qualified")
                    tcas_qualified = st.checkbox("TCAS 자격", key="add_tcas_qualified")
                    taws_qualified = st.checkbox("TAWS 자격", key="add_taws_qualified")
                    last_inspection_date = st.date_input("최종점검일", key="add_last_inspection_date")
                    next_inspection_date = st.date_input("차기점검일", key="add_next_inspection_date")
                    status = st.selectbox("상태", ["Active", "Inactive", "Maintenance"], key="add_equipment_status")
                
                notes = st.text_area("비고", key="add_equipment_notes")
                
                if st.form_submit_button("장비 등록", type="primary"):
                    if equipment_name and equipment_type:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO equipment_configuration 
                                (aircraft_id, equipment_type, equipment_name, part_number, serial_number, installation_date, 
                                 certification_status, rvsm_qualified, rnp_pnb_qualified, adsb_qualified, tcas_qualified, 
                                 taws_qualified, last_inspection_date, next_inspection_date, status, notes) 
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (aircraft_id, equipment_type, equipment_name, part_number, serial_number, installation_date, 
                                  certification_status, rvsm_qualified, rnp_pnb_qualified, adsb_qualified, tcas_qualified, 
                                  taws_qualified, last_inspection_date, next_inspection_date, status, notes))
                            
                            # 새로 생성된 레코드 ID 가져오기
                            new_record_id = cursor.lastrowid
                            
                            # 감사 로그 기록
                            user_info = get_user_info()
                            if user_info:
                                log_audit(
                                    table_name='equipment_configuration',
                                    record_id=new_record_id,
                                    action='INSERT',
                                    field_name='ALL_FIELDS',
                                    old_value=None,
                                    new_value=f"장비명: {equipment_name}, 유형: {equipment_type}",
                                    user_id=user_info['user_id'],
                                    username=user_info['username'],
                                    ip_address=user_info['ip_address'],
                                    user_agent=user_info['user_agent']
                                )
                            
                            conn.commit()
                            conn.close()
                            st.success("장비가 성공적으로 등록되었습니다!")
                            st.session_state.show_add_equipment_config = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    else:
                        st.error("필수 항목을 입력해주세요.")
                
                if st.form_submit_button("취소", type="secondary"):
                    st.session_state.show_add_equipment_config = False
                    st.rerun()
    
    # 데이터 초기화 확인
    if st.session_state.get('show_reset_equipment_confirm', False):
        with st.expander("데이터 초기화 확인", expanded=True):
            st.error("⚠️ 정말로 이 항공기의 모든 장비 구성 데이터를 삭제하시겠습니까?")
            st.warning("이 작업은 되돌릴 수 없습니다!")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("삭제 확인", key="confirm_reset_equipment", type="primary"):
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        
                        # 삭제 전 데이터 조회 (감사 로그용)
                        cursor.execute('SELECT COUNT(*) FROM equipment_configuration WHERE aircraft_id = ?', (aircraft_id,))
                        deleted_count = cursor.fetchone()[0]
                        
                        cursor.execute('DELETE FROM equipment_configuration WHERE aircraft_id = ?', (aircraft_id,))
                        
                        # 감사 로그 기록
                        user_info = get_user_info()
                        if user_info:
                            log_audit(
                                table_name='equipment_configuration',
                                record_id=aircraft_id,
                                action='DELETE',
                                field_name='ALL_FIELDS',
                                old_value=f"{deleted_count}개 장비 구성 데이터",
                                new_value=None,
                                user_id=user_info['user_id'],
                                username=user_info['username'],
                                ip_address=user_info['ip_address'],
                                user_agent=user_info['user_agent']
                            )
                        
                        conn.commit()
                        conn.close()
                        st.success("장비 구성 데이터가 삭제되었습니다!")
                        st.session_state.show_reset_equipment_confirm = False
                        st.rerun()
                    except Exception as e:
                        st.error(f"오류가 발생했습니다: {str(e)}")
            
            with col2:
                if st.button("취소", key="cancel_reset_equipment"):
                    st.session_state.show_reset_equipment_confirm = False
                    st.rerun()
    
    # 장비 수정 폼
    if st.session_state.get('show_edit_equipment_config', False):
        edit_id = st.session_state.get('edit_equipment_id')
        if edit_id:
            # 기존 데이터 가져오기
            equipment_data = fetch_data(f"SELECT * FROM equipment_configuration WHERE id = {edit_id}").iloc[0]
            
            with st.expander("장비 수정", expanded=True):
                with st.form("edit_equipment_config_form"):
                    col1, col2 = st.columns(2)
                    with col1:
                        equipment_type = st.selectbox("장비 유형", ["Navigation", "Communication", "Surveillance", "Weather", "Other"], 
                                                     index=["Navigation", "Communication", "Surveillance", "Weather", "Other"].index(equipment_data['equipment_type']) if equipment_data['equipment_type'] in ["Navigation", "Communication", "Surveillance", "Weather", "Other"] else 0, key="edit_equipment_type")
                        equipment_name = st.text_input("장비명", value=equipment_data['equipment_name'], key="edit_equipment_name")
                        part_number = st.text_input("부품번호", value=equipment_data['part_number'], key="edit_part_number")
                        serial_number = st.text_input("시리얼번호", value=equipment_data['serial_number'], key="edit_serial_number")
                        installation_date = st.date_input("설치일", value=datetime.strptime(equipment_data['installation_date'], '%Y-%m-%d').date() if equipment_data['installation_date'] else None, key="edit_installation_date")
                        certification_status = st.selectbox("인증상태", ["Valid", "Expired", "Pending", "Invalid"], 
                                                           index=["Valid", "Expired", "Pending", "Invalid"].index(equipment_data['certification_status']), key="edit_certification_status")
                    
                    with col2:
                        rvsm_qualified = st.checkbox("RVSM 자격", value=bool(equipment_data['rvsm_qualified']), key="edit_rvsm_qualified")
                        rnp_pnb_qualified = st.checkbox("RNP/PNB 자격", value=bool(equipment_data['rnp_pnb_qualified']), key="edit_rnp_pnb_qualified")
                        adsb_qualified = st.checkbox("ADS-B 자격", value=bool(equipment_data['adsb_qualified']), key="edit_adsb_qualified")
                        tcas_qualified = st.checkbox("TCAS 자격", value=bool(equipment_data['tcas_qualified']), key="edit_tcas_qualified")
                        taws_qualified = st.checkbox("TAWS 자격", value=bool(equipment_data['taws_qualified']), key="edit_taws_qualified")
                        last_inspection_date = st.date_input("최종점검일", value=datetime.strptime(equipment_data['last_inspection_date'], '%Y-%m-%d').date() if equipment_data['last_inspection_date'] else None, key="edit_last_inspection_date")
                        next_inspection_date = st.date_input("차기점검일", value=datetime.strptime(equipment_data['next_inspection_date'], '%Y-%m-%d').date() if equipment_data['next_inspection_date'] else None, key="edit_next_inspection_date")
                        status = st.selectbox("상태", ["Active", "Inactive", "Maintenance"], 
                                             index=["Active", "Inactive", "Maintenance"].index(equipment_data['status']), key="edit_equipment_status")
                    
                    notes = st.text_area("비고", value=equipment_data['notes'], key="edit_equipment_notes")
                    
                    if st.form_submit_button("수정 완료", type="primary"):
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                UPDATE equipment_configuration SET 
                                equipment_type=?, equipment_name=?, part_number=?, serial_number=?, installation_date=?, 
                                certification_status=?, rvsm_qualified=?, rnp_pnb_qualified=?, adsb_qualified=?, 
                                tcas_qualified=?, taws_qualified=?, last_inspection_date=?, next_inspection_date=?, 
                                status=?, notes=?
                                WHERE id=?
                            ''', (equipment_type, equipment_name, part_number, serial_number, installation_date, 
                                  certification_status, int(rvsm_qualified), int(rnp_pnb_qualified), int(adsb_qualified), 
                                  int(tcas_qualified), int(taws_qualified), last_inspection_date, next_inspection_date, 
                                  status, notes, edit_id))
                            conn.commit()
                            conn.close()
                            
                            # 감사 로그 기록
                            user_info = get_user_info()
                            if user_info:
                                log_audit(
                                    table_name='equipment_configuration',
                                    record_id=edit_id,
                                    action='UPDATE',
                                    field_name='ALL_FIELDS',
                                    old_value=f"기존: {equipment_data['equipment_name']}",
                                    new_value=f"수정: {equipment_name}",
                                    user_id=user_info['user_id'],
                                    username=user_info['username'],
                                    ip_address=user_info['ip_address'],
                                    user_agent=user_info['user_agent']
                                )
                            
                            st.success("장비가 성공적으로 수정되었습니다!")
                            st.session_state.show_edit_equipment_config = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    
                    if st.form_submit_button("취소", type="secondary"):
                        st.session_state.show_edit_equipment_config = False
                        st.rerun()

def mel_items_management(aircraft_id, aircraft_registration):
    """MEL Item 리스트 관리"""
    st.subheader(f"{get_text('mel_items_management')}")
    st.markdown("---")
    
    # MEL Item 데이터 가져오기
    mel_df = fetch_data(f"SELECT * FROM mel_items WHERE aircraft_id = {aircraft_id} ORDER BY item_number")
    
    if not mel_df.empty:
        # 통계 표시
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            total_items = len(mel_df)
            st.metric("총 MEL Item", total_items)
        with col2:
            operational_items = len(mel_df[mel_df['current_status'] == 'Operational'])
            st.metric("운영중", operational_items)
        with col3:
            deferred_items = len(mel_df[mel_df['current_status'] == 'Deferred'])
            st.metric("연기됨", deferred_items)
        with col4:
            critical_items = len(mel_df[mel_df['category'] == 'Critical'])
            st.metric("중요 항목", critical_items)
        
        # MEL Item 목록 표시
        st.markdown("---")
        st.subheader("MEL Item 목록")
        
        display_columns = ['id', 'item_number', 'item_description', 'category', 'current_status', 
                          'deferral_date', 'deferral_hours', 'deferral_cycles', 'responsible_person']
        display_df = mel_df[display_columns].copy()
        display_df.columns = ['ID', '항목번호', '항목설명', '카테고리', '현재상태', '연기일', '연기시간', '연기사이클', '담당자']
        
        # 날짜 포맷팅
        display_df['연기일'] = display_df['연기일'].apply(lambda x: format_date(x))
        
        st.dataframe(display_df, width='stretch')
        
        # 관리자 기능 - 항상 표시
        if is_admin():
            st.markdown("---")
            st.subheader("MEL Item 관리")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("새 MEL Item 등록", key="add_mel_item_btn"):
                    st.session_state.show_add_mel_item = True
                    st.rerun()
            with col2:
                if st.button("MEL Item 수정", key="edit_mel_item_btn"):
                    st.session_state.show_edit_mel_item = True
                    st.rerun()
            with col3:
                if st.button("상태 변경", key="change_mel_status_btn"):
                    st.session_state.show_change_mel_status = True
                    st.rerun()
            with col4:
                if st.button("데이터 초기화", key="reset_mel_data_btn", type="secondary"):
                    st.session_state.show_reset_mel_confirm = True
                    st.rerun()
        
        # 각 MEL Item별 수정/삭제 버튼 (데이터가 있을 때만)
        if not mel_df.empty and is_admin():
            st.markdown("---")
            st.subheader("기존 MEL Item 목록")
            
            for idx, row in mel_df.iterrows():
                with st.expander(f"MEL Item: {row['item_number']} - {row['item_description'][:30]}...", expanded=False):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("수정", key=f"edit_mel_{row['id']}"):
                            st.session_state.show_edit_mel_item = True
                            st.session_state.edit_mel_id = row['id']
                            st.rerun()
                    
                    with col2:
                        if st.button("삭제", key=f"delete_mel_{row['id']}"):
                            if st.session_state.get(f'confirm_delete_mel_{row["id"]}', False):
                                try:
                                    conn = get_connection()
                                    cursor = conn.cursor()
                                    cursor.execute('DELETE FROM mel_items WHERE id = ?', (row['id'],))
                                    
                                    # 감사 로그 기록
                                    user_info = get_user_info()
                                    if user_info:
                                        log_audit(
                                            table_name='mel_items',
                                            record_id=row['id'],
                                            action='DELETE',
                                            field_name='ALL_FIELDS',
                                            old_value=f"MEL Item: {row['item_number']}, {row['item_description']}",
                                            new_value=None,
                                            user_id=user_info['user_id'],
                                            username=user_info['username'],
                                            ip_address=user_info['ip_address'],
                                            user_agent=user_info['user_agent']
                                        )
                                    
                                    conn.commit()
                                    conn.close()
                                    st.success("MEL Item이 삭제되었습니다!")
                                    st.session_state[f'confirm_delete_mel_{row["id"]}'] = False
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"오류가 발생했습니다: {str(e)}")
                            else:
                                st.session_state[f'confirm_delete_mel_{row["id"]}'] = True
                                st.rerun()
                    
                    with col3:
                        if st.session_state.get(f'confirm_delete_mel_{row["id"]}', False):
                            st.warning("⚠️ 정말로 삭제하시겠습니까?")
    else:
        # 데이터가 없어도 관리자 기능은 표시
        if is_admin():
            st.markdown("---")
            st.subheader("MEL Item 관리")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("새 MEL Item 등록", key="add_mel_item_btn"):
                    st.session_state.show_add_mel_item = True
                    st.rerun()
            with col2:
                if st.button("MEL Item 수정", key="edit_mel_item_btn"):
                    st.session_state.show_edit_mel_item = True
                    st.rerun()
            with col3:
                if st.button("상태 변경", key="change_mel_status_btn"):
                    st.session_state.show_change_mel_status = True
                    st.rerun()
            with col4:
                if st.button("데이터 초기화", key="reset_mel_data_btn", type="secondary"):
                    st.session_state.show_reset_mel_confirm = True
                    st.rerun()
        else:
            st.info("해당 항공기의 MEL Item이 없습니다.")
    
    # 새 MEL Item 등록 폼
    if st.session_state.get('show_add_mel_item', False):
        with st.expander("새 MEL Item 등록", expanded=True):
            with st.form("add_mel_item_form"):
                col1, col2 = st.columns(2)
                with col1:
                    item_number = st.text_input("항목번호", key="add_item_number")
                    item_description = st.text_area("항목설명", key="add_item_description")
                    category = st.selectbox("카테고리", ["Critical", "Important", "Normal"], key="add_category")
                    deferral_conditions = st.text_area("연기조건", key="add_deferral_conditions")
                    repair_interval_hours = st.number_input("수리간격(시간)", min_value=0.0, key="add_repair_interval_hours")
                    repair_interval_cycles = st.number_input("수리간격(사이클)", min_value=0, key="add_repair_interval_cycles")
                
                with col2:
                    repair_interval_days = st.number_input("수리간격(일)", min_value=0, key="add_repair_interval_days")
                    current_status = st.selectbox("현재상태", ["Operational", "Deferred", "Maintenance"], key="add_current_status")
                    deferral_date = st.date_input("연기일", key="add_deferral_date")
                    deferral_hours = st.number_input("연기시간", min_value=0.0, key="add_deferral_hours")
                    deferral_cycles = st.number_input("연기사이클", min_value=0, key="add_deferral_cycles")
                    responsible_person = st.text_input("담당자", key="add_responsible_person")
                
                notes = st.text_area("비고", key="add_mel_notes")
                
                if st.form_submit_button("MEL Item 등록", type="primary"):
                    if item_number and item_description:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO mel_items 
                                (aircraft_id, item_number, item_description, category, deferral_conditions, 
                                 repair_interval_hours, repair_interval_cycles, repair_interval_days, 
                                 current_status, deferral_date, deferral_hours, deferral_cycles, 
                                 responsible_person, notes) 
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (aircraft_id, item_number, item_description, category, deferral_conditions, 
                                  repair_interval_hours, repair_interval_cycles, repair_interval_days, 
                                  current_status, deferral_date, deferral_hours, deferral_cycles, 
                                  responsible_person, notes))
                            
                            # 새로 생성된 레코드 ID 가져오기
                            new_record_id = cursor.lastrowid
                            
                            # 감사 로그 기록
                            user_info = get_user_info()
                            if user_info:
                                log_audit(
                                    table_name='mel_items',
                                    record_id=new_record_id,
                                    action='INSERT',
                                    field_name='ALL_FIELDS',
                                    old_value=None,
                                    new_value=f"Item: {item_number}, 설명: {item_description}",
                                    user_id=user_info['user_id'],
                                    username=user_info['username'],
                                    ip_address=user_info['ip_address'],
                                    user_agent=user_info['user_agent']
                                )
                            
                            conn.commit()
                            conn.close()
                            st.success("MEL Item이 성공적으로 등록되었습니다!")
                            st.session_state.show_add_mel_item = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    else:
                        st.error("필수 항목을 입력해주세요.")
                
                if st.form_submit_button("취소", type="secondary"):
                    st.session_state.show_add_mel_item = False
                    st.rerun()
    
    # MEL Item 데이터 초기화 확인
    if st.session_state.get('show_reset_mel_confirm', False):
        with st.expander("MEL Item 데이터 초기화 확인", expanded=True):
            st.error("⚠️ 정말로 이 항공기의 모든 MEL Item 데이터를 삭제하시겠습니까?")
            st.warning("이 작업은 되돌릴 수 없습니다!")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("삭제 확인", key="confirm_reset_mel", type="primary"):
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute('DELETE FROM mel_items WHERE aircraft_id = ?', (aircraft_id,))
                        conn.commit()
                        conn.close()
                        st.success("MEL Item 데이터가 삭제되었습니다!")
                        st.session_state.show_reset_mel_confirm = False
                        st.rerun()
                    except Exception as e:
                        st.error(f"오류가 발생했습니다: {str(e)}")
            
            with col2:
                if st.button("취소", key="cancel_reset_mel"):
                    st.session_state.show_reset_mel_confirm = False
                    st.rerun()

def fdr_cvr_management(aircraft_id, aircraft_registration):
    """FDR/CVR 상태 관리"""
    st.subheader(f"📹 {get_text('fdr_cvr_management')}")
    st.markdown("---")
    
    # FDR/CVR 데이터 가져오기
    fdr_cvr_df = fetch_data(f"SELECT * FROM fdr_cvr_status WHERE aircraft_id = {aircraft_id} ORDER BY equipment_type")
    
    if not fdr_cvr_df.empty:
        # 통계 표시
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            total_equipment = len(fdr_cvr_df)
            st.metric("총 장비수", total_equipment)
        with col2:
            operational_equipment = len(fdr_cvr_df[fdr_cvr_df['maintenance_status'] == 'Operational'])
            st.metric("운영중", operational_equipment)
        with col3:
            test_passed = len(fdr_cvr_df[fdr_cvr_df['test_status'] == 'Pass'])
            st.metric("테스트 통과", test_passed)
        with col4:
            fdr_count = len(fdr_cvr_df[fdr_cvr_df['equipment_type'] == 'FDR'])
            st.metric("FDR", fdr_count)
        
        # FDR/CVR 목록 표시
        st.markdown("---")
        st.subheader("📹 FDR/CVR 목록")
        
        display_columns = ['id', 'equipment_type', 'part_number', 'serial_number', 'installation_date', 
                          'recording_duration_hours', 'maintenance_status', 'last_maintenance_date', 
                          'next_maintenance_date', 'test_status', 'last_test_date', 'next_test_date', 'responsible_person']
        display_df = fdr_cvr_df[display_columns].copy()
        display_df.columns = ['ID', '장비유형', '부품번호', '시리얼번호', '설치일', '녹화시간', '정비상태', '최종정비일', '차기정비일', '테스트상태', '최종테스트일', '차기테스트일', '담당자']
        
        # 날짜 포맷팅
        for col in ['설치일', '최종정비일', '차기정비일', '최종테스트일', '차기테스트일']:
            if col in display_df.columns:
                display_df[col] = display_df[col].apply(lambda x: format_date(x))
        
        st.dataframe(display_df, width='stretch')
        
        # 관리자 기능 - 항상 표시
        if is_admin():
            st.markdown("---")
            st.subheader("FDR/CVR 관리")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("새 FDR/CVR 등록", key="add_fdr_cvr_btn"):
                    st.session_state.show_add_fdr_cvr = True
                    st.rerun()
            with col2:
                if st.button("FDR/CVR 수정", key="edit_fdr_cvr_btn"):
                    st.session_state.show_edit_fdr_cvr = True
                    st.rerun()
            with col3:
                if st.button("테스트 등록", key="add_test_btn"):
                    st.session_state.show_add_test = True
                    st.rerun()
            with col4:
                if st.button("데이터 초기화", key="reset_fdr_cvr_data_btn", type="secondary"):
                    st.session_state.show_reset_fdr_cvr_confirm = True
                    st.rerun()
        
        # 각 FDR/CVR별 수정/삭제 버튼 (데이터가 있을 때만)
        if not fdr_cvr_df.empty and is_admin():
            st.markdown("---")
            st.subheader("기존 FDR/CVR 목록")
            
            for idx, row in fdr_cvr_df.iterrows():
                with st.expander(f"FDR/CVR: {row['equipment_type']} - {row['part_number']}", expanded=False):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("수정", key=f"edit_fdr_{row['id']}"):
                            st.session_state.show_edit_fdr_cvr = True
                            st.session_state.edit_fdr_id = row['id']
                            st.rerun()
                    
                    with col2:
                        if st.button("삭제", key=f"delete_fdr_{row['id']}"):
                            if st.session_state.get(f'confirm_delete_fdr_{row["id"]}', False):
                                try:
                                    conn = get_connection()
                                    cursor = conn.cursor()
                                    cursor.execute('DELETE FROM fdr_cvr_status WHERE id = ?', (row['id'],))
                                    
                                    # 감사 로그 기록
                                    user_info = get_user_info()
                                    if user_info:
                                        log_audit(
                                            table_name='fdr_cvr_status',
                                            record_id=row['id'],
                                            action='DELETE',
                                            field_name='ALL_FIELDS',
                                            old_value=f"FDR/CVR: {row['equipment_type']}, {row['part_number']}",
                                            new_value=None,
                                            user_id=user_info['user_id'],
                                            username=user_info['username'],
                                            ip_address=user_info['ip_address'],
                                            user_agent=user_info['user_agent']
                                        )
                                    
                                    conn.commit()
                                    conn.close()
                                    st.success("FDR/CVR이 삭제되었습니다!")
                                    st.session_state[f'confirm_delete_fdr_{row["id"]}'] = False
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"오류가 발생했습니다: {str(e)}")
                            else:
                                st.session_state[f'confirm_delete_fdr_{row["id"]}'] = True
                                st.rerun()
                    
                    with col3:
                        if st.session_state.get(f'confirm_delete_fdr_{row["id"]}', False):
                            st.warning("⚠️ 정말로 삭제하시겠습니까?")
    else:
        # 데이터가 없어도 관리자 기능은 표시
        if is_admin():
            st.markdown("---")
            st.subheader("FDR/CVR 관리")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("새 FDR/CVR 등록", key="add_fdr_cvr_btn"):
                    st.session_state.show_add_fdr_cvr = True
                    st.rerun()
            with col2:
                if st.button("FDR/CVR 수정", key="edit_fdr_cvr_btn"):
                    st.session_state.show_edit_fdr_cvr = True
                    st.rerun()
            with col3:
                if st.button("테스트 등록", key="add_test_btn"):
                    st.session_state.show_add_test = True
                    st.rerun()
            with col4:
                if st.button("데이터 초기화", key="reset_fdr_cvr_data_btn", type="secondary"):
                    st.session_state.show_reset_fdr_cvr_confirm = True
                    st.rerun()
        else:
            st.info("해당 항공기의 FDR/CVR 정보가 없습니다.")
    
    # 새 FDR/CVR 등록 폼
    if st.session_state.get('show_add_fdr_cvr', False):
        with st.expander("새 FDR/CVR 등록", expanded=True):
            with st.form("add_fdr_cvr_form"):
                col1, col2 = st.columns(2)
                with col1:
                    equipment_type = st.selectbox("장비 유형", ["FDR", "CVR", "QAR"], key="add_fdr_equipment_type")
                    part_number = st.text_input("부품번호", key="add_fdr_part_number")
                    serial_number = st.text_input("시리얼번호", key="add_fdr_serial_number")
                    installation_date = st.date_input("설치일", key="add_fdr_installation_date")
                    recording_duration_hours = st.number_input("녹화시간(시간)", min_value=0.0, key="add_recording_duration")
                    maintenance_status = st.selectbox("정비상태", ["Operational", "Maintenance", "Inactive"], key="add_maintenance_status")
                
                with col2:
                    last_maintenance_date = st.date_input("최종정비일", key="add_last_maintenance_date")
                    next_maintenance_date = st.date_input("차기정비일", key="add_next_maintenance_date")
                    test_status = st.selectbox("테스트상태", ["Pass", "Fail", "Pending"], key="add_test_status")
                    last_test_date = st.date_input("최종테스트일", key="add_last_test_date")
                    next_test_date = st.date_input("차기테스트일", key="add_next_test_date")
                    responsible_person = st.text_input("담당자", key="add_fdr_responsible_person")
                
                notes = st.text_area("비고", key="add_fdr_notes")
                
                if st.form_submit_button("FDR/CVR 등록", type="primary"):
                    if equipment_type and part_number:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO fdr_cvr_status 
                                (aircraft_id, equipment_type, part_number, serial_number, installation_date, 
                                 recording_duration_hours, maintenance_status, last_maintenance_date, 
                                 next_maintenance_date, test_status, last_test_date, next_test_date, 
                                 responsible_person, notes) 
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (aircraft_id, equipment_type, part_number, serial_number, installation_date, 
                                  recording_duration_hours, maintenance_status, last_maintenance_date, 
                                  next_maintenance_date, test_status, last_test_date, next_test_date, 
                                  responsible_person, notes))
                            conn.commit()
                            conn.close()
                            st.success("FDR/CVR가 성공적으로 등록되었습니다!")
                            st.session_state.show_add_fdr_cvr = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    else:
                        st.error("필수 항목을 입력해주세요.")
                
                if st.form_submit_button("취소", type="secondary"):
                    st.session_state.show_add_fdr_cvr = False
                    st.rerun()
    
    # FDR/CVR 데이터 초기화 확인
    if st.session_state.get('show_reset_fdr_cvr_confirm', False):
        with st.expander("FDR/CVR 데이터 초기화 확인", expanded=True):
            st.error("⚠️ 정말로 이 항공기의 모든 FDR/CVR 데이터를 삭제하시겠습니까?")
            st.warning("이 작업은 되돌릴 수 없습니다!")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("삭제 확인", key="confirm_reset_fdr_cvr", type="primary"):
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute('DELETE FROM fdr_cvr_status WHERE aircraft_id = ?', (aircraft_id,))
                        conn.commit()
                        conn.close()
                        st.success("FDR/CVR 데이터가 삭제되었습니다!")
                        st.session_state.show_reset_fdr_cvr_confirm = False
                        st.rerun()
                    except Exception as e:
                        st.error(f"오류가 발생했습니다: {str(e)}")
            
            with col2:
                if st.button("취소", key="cancel_reset_fdr_cvr"):
                    st.session_state.show_reset_fdr_cvr_confirm = False
                    st.rerun()

def emergency_equipment_management(aircraft_id, aircraft_registration):
    """비상장비 관리"""
    st.subheader(f"🚨 {get_text('emergency_equipment_management')}")
    st.markdown("---")
    
    # 비상장비 데이터 가져오기
    emergency_df = fetch_data(f"SELECT * FROM emergency_equipment WHERE aircraft_id = {aircraft_id} ORDER BY equipment_type")
    
    if not emergency_df.empty:
        # 통계 표시
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            total_equipment = len(emergency_df)
            st.metric("총 비상장비", total_equipment)
        with col2:
            active_equipment = len(emergency_df[emergency_df['status'] == 'Active'])
            st.metric("활성 장비", active_equipment)
        with col3:
            adt_qualified = len(emergency_df[emergency_df['adt_qualified'] == 1])
            st.metric("ADT 자격", adt_qualified)
        with col4:
            elt_qualified = len(emergency_df[emergency_df['elt_qualified'] == 1])
            st.metric("ELT 자격", elt_qualified)
        
        # 비상장비 목록 표시
        st.markdown("---")
        st.subheader("🚨 비상장비 목록")
        
        display_columns = ['id', 'equipment_type', 'equipment_name', 'part_number', 'serial_number', 
                          'installation_date', 'expiry_date', 'last_inspection_date', 'next_inspection_date', 
                          'test_status', 'adt_qualified', 'elt_qualified', 'status']
        display_df = emergency_df[display_columns].copy()
        display_df.columns = ['ID', '장비유형', '장비명', '부품번호', '시리얼번호', '설치일', '만료일', '최종점검일', '차기점검일', '테스트상태', 'ADT', 'ELT', '상태']
        
        # 날짜 포맷팅
        for col in ['설치일', '만료일', '최종점검일', '차기점검일']:
            if col in display_df.columns:
                display_df[col] = display_df[col].apply(lambda x: format_date(x))
        
        # Boolean 값 포맷팅
        for col in ['ADT', 'ELT']:
            if col in display_df.columns:
                display_df[col] = display_df[col].apply(lambda x: '✓' if x == 1 else '✗')
        
        st.dataframe(display_df, width='stretch')
        
        # 관리자 기능 - 항상 표시
        if is_admin():
            st.markdown("---")
            st.subheader("비상장비 관리")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("새 비상장비 등록", key="add_emergency_btn"):
                    st.session_state.show_add_emergency = True
                    st.rerun()
            with col2:
                if st.button("비상장비 수정", key="edit_emergency_btn"):
                    st.session_state.show_edit_emergency = True
                    st.rerun()
            with col3:
                if st.button("점검 등록", key="add_inspection_btn"):
                    st.session_state.show_add_inspection = True
                    st.rerun()
            with col4:
                if st.button("데이터 초기화", key="reset_emergency_data_btn", type="secondary"):
                    st.session_state.show_reset_emergency_confirm = True
                    st.rerun()
        
        # 각 비상장비별 수정/삭제 버튼 (데이터가 있을 때만)
        if not emergency_df.empty and is_admin():
            st.markdown("---")
            st.subheader("기존 비상장비 목록")
            
            for idx, row in emergency_df.iterrows():
                with st.expander(f"비상장비: {row['equipment_name']} - {row['equipment_type']}", expanded=False):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("수정", key=f"edit_emergency_{row['id']}"):
                            st.session_state.show_edit_emergency = True
                            st.session_state.edit_emergency_id = row['id']
                            st.rerun()
                    
                    with col2:
                        if st.button("삭제", key=f"delete_emergency_{row['id']}"):
                            if st.session_state.get(f'confirm_delete_emergency_{row["id"]}', False):
                                try:
                                    conn = get_connection()
                                    cursor = conn.cursor()
                                    cursor.execute('DELETE FROM emergency_equipment WHERE id = ?', (row['id'],))
                                    
                                    # 감사 로그 기록
                                    user_info = get_user_info()
                                    if user_info:
                                        log_audit(
                                            table_name='emergency_equipment',
                                            record_id=row['id'],
                                            action='DELETE',
                                            field_name='ALL_FIELDS',
                                            old_value=f"비상장비: {row['equipment_name']}, {row['equipment_type']}",
                                            new_value=None,
                                            user_id=user_info['user_id'],
                                            username=user_info['username'],
                                            ip_address=user_info['ip_address'],
                                            user_agent=user_info['user_agent']
                                        )
                                    
                                    conn.commit()
                                    conn.close()
                                    st.success("비상장비가 삭제되었습니다!")
                                    st.session_state[f'confirm_delete_emergency_{row["id"]}'] = False
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"오류가 발생했습니다: {str(e)}")
                            else:
                                st.session_state[f'confirm_delete_emergency_{row["id"]}'] = True
                                st.rerun()
                    
                    with col3:
                        if st.session_state.get(f'confirm_delete_emergency_{row["id"]}', False):
                            st.warning("⚠️ 정말로 삭제하시겠습니까?")
    else:
        # 데이터가 없어도 관리자 기능은 표시
        if is_admin():
            st.markdown("---")
            st.subheader("비상장비 관리")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("새 비상장비 등록", key="add_emergency_btn"):
                    st.session_state.show_add_emergency = True
                    st.rerun()
            with col2:
                if st.button("비상장비 수정", key="edit_emergency_btn"):
                    st.session_state.show_edit_emergency = True
                    st.rerun()
            with col3:
                if st.button("점검 등록", key="add_inspection_btn"):
                    st.session_state.show_add_inspection = True
                    st.rerun()
            with col4:
                if st.button("데이터 초기화", key="reset_emergency_data_btn", type="secondary"):
                    st.session_state.show_reset_emergency_confirm = True
                    st.rerun()
        else:
            st.info("해당 항공기의 비상장비 정보가 없습니다.")
    
    # 새 비상장비 등록 폼
    if st.session_state.get('show_add_emergency', False):
        with st.expander("새 비상장비 등록", expanded=True):
            with st.form("add_emergency_form"):
                col1, col2 = st.columns(2)
                with col1:
                    equipment_type = st.selectbox("장비 유형", ["ELT", "ADT", "Emergency Beacon", "Life Raft", "Other"], key="add_emergency_type")
                    equipment_name = st.text_input("장비명", key="add_emergency_name")
                    part_number = st.text_input("부품번호", key="add_emergency_part_number")
                    serial_number = st.text_input("시리얼번호", key="add_emergency_serial_number")
                    installation_date = st.date_input("설치일", key="add_emergency_installation_date")
                    expiry_date = st.date_input("만료일", key="add_emergency_expiry_date")
                
                with col2:
                    last_inspection_date = st.date_input("최종점검일", key="add_last_inspection_date")
                    next_inspection_date = st.date_input("차기점검일", key="add_next_inspection_date")
                    test_status = st.selectbox("테스트상태", ["Pass", "Fail", "Pending"], key="add_emergency_test_status")
                    last_test_date = st.date_input("최종테스트일", key="add_last_test_date")
                    next_test_date = st.date_input("차기테스트일", key="add_next_test_date")
                    adt_qualified = st.checkbox("ADT 자격", key="add_adt_qualified")
                    elt_qualified = st.checkbox("ELT 자격", key="add_elt_qualified")
                    status = st.selectbox("상태", ["Active", "Inactive", "Maintenance"], key="add_emergency_status")
                
                responsible_person = st.text_input("담당자", key="add_emergency_responsible_person")
                notes = st.text_area("비고", key="add_emergency_notes")
                
                if st.form_submit_button("비상장비 등록", type="primary"):
                    if equipment_name and equipment_type:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO emergency_equipment 
                                (aircraft_id, equipment_type, equipment_name, part_number, serial_number, 
                                 installation_date, expiry_date, last_inspection_date, next_inspection_date, 
                                 test_status, last_test_date, next_test_date, adt_qualified, elt_qualified, 
                                 status, responsible_person, notes) 
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (aircraft_id, equipment_type, equipment_name, part_number, serial_number, 
                                  installation_date, expiry_date, last_inspection_date, next_inspection_date, 
                                  test_status, last_test_date, next_test_date, adt_qualified, elt_qualified, 
                                  status, responsible_person, notes))
                            conn.commit()
                            conn.close()
                            st.success("비상장비가 성공적으로 등록되었습니다!")
                            st.session_state.show_add_emergency = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    else:
                        st.error("필수 항목을 입력해주세요.")
                
                if st.form_submit_button("취소", type="secondary"):
                    st.session_state.show_add_emergency = False
                    st.rerun()
    
    # 비상장비 데이터 초기화 확인
    if st.session_state.get('show_reset_emergency_confirm', False):
        with st.expander("비상장비 데이터 초기화 확인", expanded=True):
            st.error("⚠️ 정말로 이 항공기의 모든 비상장비 데이터를 삭제하시겠습니까?")
            st.warning("이 작업은 되돌릴 수 없습니다!")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("삭제 확인", key="confirm_reset_emergency", type="primary"):
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute('DELETE FROM emergency_equipment WHERE aircraft_id = ?', (aircraft_id,))
                        conn.commit()
                        conn.close()
                        st.success("비상장비 데이터가 삭제되었습니다!")
                        st.session_state.show_reset_emergency_confirm = False
                        st.rerun()
                    except Exception as e:
                        st.error(f"오류가 발생했습니다: {str(e)}")
            
            with col2:
                if st.button("취소", key="cancel_reset_emergency"):
                    st.session_state.show_reset_emergency_confirm = False
                    st.rerun()

def software_security_management(aircraft_id, aircraft_registration):
    """소프트웨어 보안관리"""
    st.subheader(f"🔒 {get_text('software_security_management')}")
    st.markdown("---")
    
    # 소프트웨어 보안 데이터 가져오기
    software_df = fetch_data(f"SELECT * FROM software_security WHERE aircraft_id = {aircraft_id} ORDER BY software_name")
    
    if not software_df.empty:
        # 통계 표시
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            total_software = len(software_df)
            st.metric("총 소프트웨어", total_software)
        with col2:
            secure_software = len(software_df[software_df['security_status'] == 'Secure'])
            st.metric("보안상태 양호", secure_software)
        with col3:
            loadable_software = len(software_df[software_df['loadable_software'] == 1])
            st.metric("로드가능 SW", loadable_software)
        with col4:
            current_backup = len(software_df[software_df['backup_status'] == 'Current'])
            st.metric("백업 완료", current_backup)
        
        # 소프트웨어 목록 표시
        st.markdown("---")
        st.subheader("🔒 소프트웨어 목록")
        
        display_columns = ['id', 'software_name', 'software_version', 'part_number', 'installation_date', 
                          'last_update_date', 'security_status', 'vulnerability_assessment_date', 
                          'next_assessment_date', 'loadable_software', 'backup_status', 'last_backup_date', 'responsible_person']
        display_df = software_df[display_columns].copy()
        display_df.columns = ['ID', '소프트웨어명', '버전', '부품번호', '설치일', '최종업데이트일', '보안상태', '취약점평가일', '차기평가일', '로드가능', '백업상태', '최종백업일', '담당자']
        
        # 날짜 포맷팅
        for col in ['설치일', '최종업데이트일', '취약점평가일', '차기평가일', '최종백업일']:
            if col in display_df.columns:
                display_df[col] = display_df[col].apply(lambda x: format_date(x))
        
        # Boolean 값 포맷팅
        display_df['로드가능'] = display_df['로드가능'].apply(lambda x: '✓' if x == 1 else '✗')
        
        st.dataframe(display_df, width='stretch')
        
        # 관리자 기능 - 항상 표시
        if is_admin():
            st.markdown("---")
            st.subheader("소프트웨어 보안관리")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("새 소프트웨어 등록", key="add_software_btn"):
                    st.session_state.show_add_software = True
                    st.rerun()
            with col2:
                if st.button("소프트웨어 수정", key="edit_software_btn"):
                    st.session_state.show_edit_software = True
                    st.rerun()
            with col3:
                if st.button("보안평가 등록", key="add_security_assessment_btn"):
                    st.session_state.show_add_security_assessment = True
                    st.rerun()
            with col4:
                if st.button("데이터 초기화", key="reset_software_data_btn", type="secondary"):
                    st.session_state.show_reset_software_confirm = True
                    st.rerun()
        
        # 각 소프트웨어별 수정/삭제 버튼 (데이터가 있을 때만)
        if not software_df.empty and is_admin():
            st.markdown("---")
            st.subheader("기존 소프트웨어 목록")
            
            for idx, row in software_df.iterrows():
                with st.expander(f"소프트웨어: {row['software_name']} - {row['software_version']}", expanded=False):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        if st.button("수정", key=f"edit_software_{row['id']}"):
                            st.session_state.show_edit_software = True
                            st.session_state.edit_software_id = row['id']
                            st.rerun()
                    
                    with col2:
                        if st.button("삭제", key=f"delete_software_{row['id']}"):
                            if st.session_state.get(f'confirm_delete_software_{row["id"]}', False):
                                try:
                                    conn = get_connection()
                                    cursor = conn.cursor()
                                    cursor.execute('DELETE FROM software_security WHERE id = ?', (row['id'],))
                                    
                                    # 감사 로그 기록
                                    user_info = get_user_info()
                                    if user_info:
                                        log_audit(
                                            table_name='software_security',
                                            record_id=row['id'],
                                            action='DELETE',
                                            field_name='ALL_FIELDS',
                                            old_value=f"소프트웨어: {row['software_name']}, {row['software_version']}",
                                            new_value=None,
                                            user_id=user_info['user_id'],
                                            username=user_info['username'],
                                            ip_address=user_info['ip_address'],
                                            user_agent=user_info['user_agent']
                                        )
                                    
                                    conn.commit()
                                    conn.close()
                                    st.success("소프트웨어가 삭제되었습니다!")
                                    st.session_state[f'confirm_delete_software_{row["id"]}'] = False
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"오류가 발생했습니다: {str(e)}")
                            else:
                                st.session_state[f'confirm_delete_software_{row["id"]}'] = True
                                st.rerun()
                    
                    with col3:
                        if st.session_state.get(f'confirm_delete_software_{row["id"]}', False):
                            st.warning("⚠️ 정말로 삭제하시겠습니까?")
    else:
        # 데이터가 없어도 관리자 기능은 표시
        if is_admin():
            st.markdown("---")
            st.subheader("소프트웨어 보안관리")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                if st.button("새 소프트웨어 등록", key="add_software_btn"):
                    st.session_state.show_add_software = True
                    st.rerun()
            with col2:
                if st.button("소프트웨어 수정", key="edit_software_btn"):
                    st.session_state.show_edit_software = True
                    st.rerun()
            with col3:
                if st.button("보안평가 등록", key="add_security_assessment_btn"):
                    st.session_state.show_add_security_assessment = True
                    st.rerun()
            with col4:
                if st.button("데이터 초기화", key="reset_software_data_btn", type="secondary"):
                    st.session_state.show_reset_software_confirm = True
                    st.rerun()
        else:
            st.info("해당 항공기의 소프트웨어 정보가 없습니다.")
    
    # 새 소프트웨어 등록 폼
    if st.session_state.get('show_add_software', False):
        with st.expander("새 소프트웨어 등록", expanded=True):
            with st.form("add_software_form"):
                col1, col2 = st.columns(2)
                with col1:
                    software_name = st.text_input("소프트웨어명", key="add_software_name")
                    software_version = st.text_input("버전", key="add_software_version")
                    part_number = st.text_input("부품번호", key="add_software_part_number")
                    installation_date = st.date_input("설치일", key="add_software_installation_date")
                    last_update_date = st.date_input("최종업데이트일", key="add_last_update_date")
                    security_status = st.selectbox("보안상태", ["Secure", "Vulnerable", "Unknown"], key="add_security_status")
                
                with col2:
                    vulnerability_assessment_date = st.date_input("취약점평가일", key="add_vulnerability_assessment_date")
                    next_assessment_date = st.date_input("차기평가일", key="add_next_assessment_date")
                    loadable_software = st.checkbox("로드가능 소프트웨어", key="add_loadable_software")
                    backup_status = st.selectbox("백업상태", ["Current", "Outdated", "None"], key="add_backup_status")
                    last_backup_date = st.date_input("최종백업일", key="add_last_backup_date")
                    responsible_person = st.text_input("담당자", key="add_software_responsible_person")
                
                notes = st.text_area("비고", key="add_software_notes")
                
                if st.form_submit_button("소프트웨어 등록", type="primary"):
                    if software_name and software_version:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute('''
                                INSERT INTO software_security 
                                (aircraft_id, software_name, software_version, part_number, installation_date, 
                                 last_update_date, security_status, vulnerability_assessment_date, 
                                 next_assessment_date, loadable_software, backup_status, last_backup_date, 
                                 responsible_person, notes) 
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (aircraft_id, software_name, software_version, part_number, installation_date, 
                                  last_update_date, security_status, vulnerability_assessment_date, 
                                  next_assessment_date, loadable_software, backup_status, last_backup_date, 
                                  responsible_person, notes))
                            conn.commit()
                            conn.close()
                            st.success("소프트웨어가 성공적으로 등록되었습니다!")
                            st.session_state.show_add_software = False
                            st.rerun()
                        except Exception as e:
                            st.error(f"오류가 발생했습니다: {str(e)}")
                    else:
                        st.error("필수 항목을 입력해주세요.")
                
                if st.form_submit_button("취소", type="secondary"):
                    st.session_state.show_add_software = False
                    st.rerun()
    
    # 소프트웨어 보안관리 데이터 초기화 확인
    if st.session_state.get('show_reset_software_confirm', False):
        with st.expander("소프트웨어 보안관리 데이터 초기화 확인", expanded=True):
            st.error("⚠️ 정말로 이 항공기의 모든 소프트웨어 보안관리 데이터를 삭제하시겠습니까?")
            st.warning("이 작업은 되돌릴 수 없습니다!")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("삭제 확인", key="confirm_reset_software", type="primary"):
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute('DELETE FROM software_security WHERE aircraft_id = ?', (aircraft_id,))
                        conn.commit()
                        conn.close()
                        st.success("소프트웨어 보안관리 데이터가 삭제되었습니다!")
                        st.session_state.show_reset_software_confirm = False
                        st.rerun()
                    except Exception as e:
                        st.error(f"오류가 발생했습니다: {str(e)}")
            
            with col2:
                if st.button("취소", key="cancel_reset_software"):
                    st.session_state.show_reset_software_confirm = False
                    st.rerun()
