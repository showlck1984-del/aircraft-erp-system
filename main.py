import streamlit as st
import pandas as pd
import sqlite3
from database import create_database, create_directories, create_column_settings_table, create_audit_log_table
from auth import login, check_login, logout
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'pages_backup'))

from dashboard import main_dashboard
from aircraft_manager import aircraft_manager
from column_manager import column_management
from audit_log import audit_log_page
from utils.language import language_selector, get_text

def main():
    """메인 애플리케이션"""
    # 페이지 설정
    st.set_page_config(
        page_title="항공기 정비 ERP 시스템",
        page_icon="✈️",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # 데이터베이스 및 디렉토리 초기화
    create_database()
    create_directories()
    create_column_settings_table()
    create_audit_log_table()
    
    # 샘플 데이터 생성 (데이터베이스에 데이터가 없을 때만)
    conn = sqlite3.connect('aircraft_erp.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM aircraft")
    aircraft_count = cursor.fetchone()[0]
    conn.close()
    
    if aircraft_count == 0:
        create_sample_data()
    
    # 로그인 상태 확인
    if not check_login():
        return
    
    # 언어 선택 (우측 상단)
    language_selector()
    
    # 좌측 상단에 로그인 상태 표시
    with st.sidebar:
                # 로그인 상태 표시
                if 'user' in st.session_state and st.session_state.user:
                    user_role = st.session_state.user[3]
                    st.markdown(f"""
                    <div style="
                        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
                        padding: 16px;
                        border-radius: 8px;
                        margin-bottom: 16px;
                        border: 1px solid #e0e0e0;
                        border-left: 4px solid #1f77b4;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
                    ">
                        <h4 style="margin: 0; color: #1f77b4; font-size: 16px; font-weight: 600;">{st.session_state.user[1]}</h4>
                        <p style="margin: 4px 0 0 0; color: #666; font-size: 12px; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px;">{user_role.upper()}</p>
                    </div>
                    """, unsafe_allow_html=True)
        
                st.markdown("---")
                
                # 네비게이션 메뉴
                st.markdown("### 네비게이션")
                
                # 대시보드로 돌아가기 버튼
                if st.button("대시보드", key="nav_dashboard", width='stretch'):
                    st.session_state.current_page = "dashboard"
                    st.rerun()
                
                # 로그아웃 버튼
                logout()
    
    # 페이지 라우팅
    current_page = st.session_state.get('current_page', 'dashboard')
    
    if current_page == 'dashboard':
        main_dashboard()
    elif current_page == 'aircraft_manager':
        aircraft_manager()
    elif current_page == 'maintenance_manager':
        maintenance_manager()
    elif current_page == 'column_management':
        column_management()
    elif current_page == 'audit_log':
        audit_log_page()
    else:
        main_dashboard()

def maintenance_manager():
    """정비 관리자 페이지 (임시)"""
    st.title("🔧 Maintenance Manager")
    st.markdown("---")
    st.info("Maintenance Manager 기능이 여기에 구현됩니다.")
    
    if st.button("대시보드로 돌아가기"):
        st.session_state.current_page = "dashboard"
        st.rerun()

def create_sample_data():
    """샘플 데이터 생성"""
    conn = sqlite3.connect('aircraft_erp.db')
    cursor = conn.cursor()
    
    # 사용자 데이터
    users_data = [
        ('admin', 'admin123', 'admin'),
        ('user1', 'user123', 'user'),
        ('user2', 'user123', 'user')
    ]
    
    for user in users_data:
        cursor.execute('''
            INSERT OR IGNORE INTO users (username, password, role) 
            VALUES (?, ?, ?)
        ''', user)
    
    # 항공기 데이터
    aircraft_data = [
        ('HL1234', 'Boeing', '737-800', 'BBJ', 'Korea', '12345', 'CFM56-7B24', 'CFM123456', 'GTCP85-129', 'Honeywell789', 79000, 189, 'Korean Air', 'Korean Air', 15000, 8500)
    ]
    
    for aircraft in aircraft_data:
        cursor.execute('''
            INSERT OR IGNORE INTO aircraft 
            (registration, manufacturer, model, variant, nationality, msn, engine_type, engine_serial, apu_type, apu_serial, mtom, seating_capacity, owner, operator, flight_hours, cycles) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', aircraft)
    
    # 정비 이력 데이터
    maintenance_data = [
        (1, 'A Check', '정기점검 A', '2024-01-15', 15000, 8500, 20000, 10000, '2024-07-15', '김기술', 'WO-2024-001', 'Completed', '정상 완료')
    ]
    
    for maintenance in maintenance_data:
        cursor.execute('''
            INSERT OR IGNORE INTO maintenance_history 
            (aircraft_id, maintenance_type, description, performed_date, performed_hours, performed_cycles, next_due_hours, next_due_cycles, next_due_date, technician, work_order, status, notes) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', maintenance)
    
    # 시간교체부품 데이터
    parts_data = [
        (1, '엔진 오일 필터', 'EO-001', 'SN123456', '2024-01-15', 15000, 8500, 500, 100, 15000, 8500, 'Active')
    ]
    
    for part in parts_data:
        cursor.execute('''
            INSERT OR IGNORE INTO time_replacement_parts 
            (aircraft_id, part_name, part_number, serial_number, installation_date, installation_hours, installation_cycles, replacement_interval_hours, replacement_interval_cycles, current_hours, current_cycles, status) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', part)
    
    # 증명서 데이터
    certificates_data = [
        (1, '감항', '항공기 감항증명서', 'CERT-001', '2023-01-01', '2025-01-01', 'Korea Civil Aviation Authority', 'Valid', '정상')
    ]
    
    for cert in certificates_data:
        cursor.execute('''
            INSERT OR IGNORE INTO certificates 
            (aircraft_id, certificate_type, certificate_name, certificate_number, issued_date, expiry_date, issuing_authority, status, notes) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', cert)
    
    # 중량평형 데이터
    weight_balance_data = [
        (1, '2024-01-15', 45000, 2500, 79000, 75000, 70000, 2000, 3000, 'Korea Civil Aviation Authority', 'Incheon Airport', '정상')
    ]
    
    for wb in weight_balance_data:
        cursor.execute('''
            INSERT OR IGNORE INTO weight_balance 
            (aircraft_id, weighing_date, basic_weight, basic_cg, max_takeoff_weight, max_landing_weight, max_zero_fuel_weight, cg_limits_forward, cg_limits_aft, weighing_authority, weighing_location, notes) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', wb)
    
    # 정비프로그램 데이터
    maintenance_programs_data = [
        (1, 'Boeing 737-800 MP', 'Rev. 1.0', '2024-01-01', 'Korea Civil Aviation Authority', 'Active', '정상')
    ]
    
    for mp in maintenance_programs_data:
        cursor.execute('''
            INSERT OR IGNORE INTO maintenance_programs 
            (aircraft_id, program_name, version, effective_date, approval_authority, status, notes) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', mp)
    
    # 필수작업 데이터
    mandatory_tasks_data = [
        (1, 'A Check', '정기점검 A', 'Scheduled', 500, 100, 30, '2024-01-15', 15000, 8500, '2024-07-15', 20000, 10000, 'High', 'Pending', '김기술', '정상')
    ]
    
    for task in mandatory_tasks_data:
        cursor.execute('''
            INSERT OR IGNORE INTO mandatory_tasks 
            (aircraft_id, task_name, task_description, task_type, interval_hours, interval_cycles, interval_days, last_performed_date, last_performed_hours, last_performed_cycles, next_due_date, next_due_hours, next_due_cycles, priority, status, responsible_person, notes) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', task)
    
    # AD/SB/개조·수리 데이터
    adsb_data = [
        (1, 'AD', 'AD-2024-001', '엔진 오일 필터 교체', '2024-01-01', '2024-02-01', 'Complied', '2024-01-15', 15000, 8500, '정상 완료', 'REF-001', '김기술', '이검사', 'High', 'Active', '정상')
    ]
    
    # 운항·장비 구성 샘플 데이터
    equipment_config_data = [
        (1, 'Navigation', 'GPS/INS', 'GPS-001', 'SN123456', '2023-01-15', 'Valid', 1, 1, 1, 1, 1, '2024-01-15', '2025-01-15', 'Active', 'RVSM, RNP/PNB, ADS-B, TCAS, TAWS 자격')
    ]
    
    # MEL Item 샘플 데이터
    mel_items_data = [
        (1, 'MEL-001', '엔진 오일 필터', 'Critical', '10일 이내 교체', 500, 100, 10, 'Operational', None, None, None, '김기술', '정상')
    ]
    
    # FDR/CVR 상태 샘플 데이터
    fdr_cvr_data = [
        (1, 'FDR', 'FDR-001', 'SN123456', '2023-01-15', 25.0, 'Operational', '2024-01-15', '2025-01-15', 'Pass', '2024-01-15', '2025-01-15', '김기술', '정상')
    ]
    
    # 비상장비 샘플 데이터
    emergency_equipment_data = [
        (1, 'ELT', 'Emergency Locator Transmitter', 'ELT-001', 'SN123456', '2023-01-15', '2025-01-15', '2024-01-15', '2025-01-15', 'Pass', '2024-01-15', '2025-01-15', 1, 1, 'Active', '김기술', 'ADT, ELT 자격')
    ]
    
    # 소프트웨어 보안관리 샘플 데이터
    software_security_data = [
        (1, 'Flight Management System', 'V2.1.0', 'FMS-001', '2023-01-15', '2024-01-15', 'Secure', '2024-01-15', '2025-01-15', 1, 'Current', '2024-01-15', '김기술', '로드가능 소프트웨어')
    ]
    
    for adsb in adsb_data:
        cursor.execute('''
            INSERT OR IGNORE INTO adsb_modifications 
            (aircraft_id, document_type, document_number, title, issue_date, effective_date, compliance_status, compliance_date, compliance_hours, compliance_cycles, compliance_notes, reference_document, responsible_person, inspector, priority, status, notes) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', adsb)
    
    # 운항·장비 구성 데이터 삽입
    for equipment in equipment_config_data:
        cursor.execute('''
            INSERT OR IGNORE INTO equipment_configuration 
            (aircraft_id, equipment_type, equipment_name, part_number, serial_number, installation_date, 
             certification_status, rvsm_qualified, rnp_pnb_qualified, adsb_qualified, tcas_qualified, 
             taws_qualified, last_inspection_date, next_inspection_date, status, notes) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', equipment)
    
    # MEL Item 데이터 삽입
    for mel_item in mel_items_data:
        cursor.execute('''
            INSERT OR IGNORE INTO mel_items 
            (aircraft_id, item_number, item_description, category, deferral_conditions, 
             repair_interval_hours, repair_interval_cycles, repair_interval_days, 
             current_status, deferral_date, deferral_hours, deferral_cycles, 
             responsible_person, notes) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', mel_item)
    
    # FDR/CVR 데이터 삽입
    for fdr_cvr in fdr_cvr_data:
        cursor.execute('''
            INSERT OR IGNORE INTO fdr_cvr_status 
            (aircraft_id, equipment_type, part_number, serial_number, installation_date, 
             recording_duration_hours, maintenance_status, last_maintenance_date, 
             next_maintenance_date, test_status, last_test_date, next_test_date, 
             responsible_person, notes) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', fdr_cvr)
    
    # 비상장비 데이터 삽입
    for emergency in emergency_equipment_data:
        cursor.execute('''
            INSERT OR IGNORE INTO emergency_equipment 
            (aircraft_id, equipment_type, equipment_name, part_number, serial_number, 
             installation_date, expiry_date, last_inspection_date, next_inspection_date, 
             test_status, last_test_date, next_test_date, adt_qualified, elt_qualified, 
             status, responsible_person, notes) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', emergency)
    
    # 소프트웨어 보안관리 데이터 삽입
    for software in software_security_data:
        cursor.execute('''
            INSERT OR IGNORE INTO software_security 
            (aircraft_id, software_name, software_version, part_number, installation_date, 
             last_update_date, security_status, vulnerability_assessment_date, 
             next_assessment_date, loadable_software, backup_status, last_backup_date, 
             responsible_person, notes) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', software)
    
    conn.commit()
    conn.close()

if __name__ == "__main__":
    main()
