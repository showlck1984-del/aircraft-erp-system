import sqlite3
import pandas as pd
import os
from datetime import datetime

def create_database():
    """데이터베이스 및 테이블 생성"""
    conn = sqlite3.connect('aircraft_erp.db')
    cursor = conn.cursor()
    
    # 사용자 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 항공기 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS aircraft (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            registration TEXT UNIQUE NOT NULL,
            manufacturer TEXT,
            model TEXT,
            variant TEXT,
            nationality TEXT,
            msn TEXT,
            engine_type TEXT,
            engine_serial TEXT,
            apu_type TEXT,
            apu_serial TEXT,
            mtom REAL,
            seating_capacity INTEGER,
            owner TEXT,
            operator TEXT,
            flight_hours REAL DEFAULT 0,
            cycles INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 정비이력 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS maintenance_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            maintenance_type TEXT,
            description TEXT,
            performed_date DATE,
            performed_hours REAL,
            performed_cycles INTEGER,
            next_due_hours REAL,
            next_due_cycles INTEGER,
            next_due_date DATE,
            technician TEXT,
            work_order TEXT,
            status TEXT DEFAULT 'Completed',
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id)
        )
    ''')
    
    # 시간교체부품 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS time_replacement_parts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            part_name TEXT,
            part_number TEXT,
            serial_number TEXT,
            installation_date DATE,
            installation_hours REAL,
            installation_cycles INTEGER,
            replacement_interval_hours REAL,
            replacement_interval_cycles INTEGER,
            current_hours REAL DEFAULT 0,
            current_cycles INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id)
        )
    ''')
    
    # 증명서 관리 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS certificates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            certificate_type TEXT NOT NULL,
            certificate_name TEXT NOT NULL,
            certificate_number TEXT,
            issued_date DATE,
            expiry_date DATE,
            issuing_authority TEXT,
            file_path TEXT,
            file_name TEXT,
            status TEXT DEFAULT 'Valid',
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id)
        )
    ''')
    
    # 중량평형 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS weight_balance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            weighing_date DATE,
            basic_weight REAL,
            basic_cg REAL,
            max_takeoff_weight REAL,
            max_landing_weight REAL,
            max_zero_fuel_weight REAL,
            cg_limits_forward REAL,
            cg_limits_aft REAL,
            weighing_authority TEXT,
            weighing_location TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id)
        )
    ''')
    
    # 중량평형 이력 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS weight_balance_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            weighing_date DATE,
            basic_weight REAL,
            basic_cg REAL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id)
        )
    ''')
    
    # 정비프로그램 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS maintenance_programs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            program_name TEXT,
            version TEXT,
            effective_date DATE,
            approval_authority TEXT,
            file_path TEXT,
            file_name TEXT,
            status TEXT DEFAULT 'Active',
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id)
        )
    ''')
    
    # 필수작업 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mandatory_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            task_name TEXT,
            task_description TEXT,
            task_type TEXT,
            interval_hours REAL,
            interval_cycles INTEGER,
            interval_days INTEGER,
            last_performed_date DATE,
            last_performed_hours REAL,
            last_performed_cycles INTEGER,
            next_due_date DATE,
            next_due_hours REAL,
            next_due_cycles INTEGER,
            priority TEXT DEFAULT 'Medium',
            status TEXT DEFAULT 'Pending',
            responsible_person TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id)
        )
    ''')
    
    # 정비작업 이력 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS maintenance_task_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            task_id INTEGER,
            task_name TEXT,
            performed_date DATE,
            performed_hours REAL,
            performed_cycles INTEGER,
            technician TEXT,
            work_order TEXT,
            status TEXT DEFAULT 'Completed',
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id),
            FOREIGN KEY (task_id) REFERENCES mandatory_tasks (id)
        )
    ''')
    
    # AD/SB/개조·수리 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS adsb_modifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            document_type TEXT,
            document_number TEXT,
            title TEXT,
            issue_date DATE,
            effective_date DATE,
            compliance_status TEXT DEFAULT 'Not yet',
            compliance_date DATE,
            compliance_hours REAL,
            compliance_cycles INTEGER,
            compliance_notes TEXT,
            reference_document TEXT,
            responsible_person TEXT,
            inspector TEXT,
            priority TEXT DEFAULT 'Medium',
            status TEXT DEFAULT 'Active',
            file_path TEXT,
            file_name TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id)
        )
    ''')
    
    # 운항·장비 구성 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS equipment_configuration (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            equipment_type TEXT NOT NULL,
            equipment_name TEXT NOT NULL,
            part_number TEXT,
            serial_number TEXT,
            installation_date DATE,
            certification_status TEXT DEFAULT 'Valid',
            rvsm_qualified BOOLEAN DEFAULT 0,
            rnp_pnb_qualified BOOLEAN DEFAULT 0,
            adsb_qualified BOOLEAN DEFAULT 0,
            tcas_qualified BOOLEAN DEFAULT 0,
            taws_qualified BOOLEAN DEFAULT 0,
            last_inspection_date DATE,
            next_inspection_date DATE,
            status TEXT DEFAULT 'Active',
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id)
        )
    ''')
    
    # MEL Item 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS mel_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            item_number TEXT NOT NULL,
            item_description TEXT NOT NULL,
            category TEXT,
            deferral_conditions TEXT,
            repair_interval_hours REAL,
            repair_interval_cycles INTEGER,
            repair_interval_days INTEGER,
            current_status TEXT DEFAULT 'Operational',
            deferral_date DATE,
            deferral_hours REAL,
            deferral_cycles INTEGER,
            responsible_person TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id)
        )
    ''')
    
    # FDR/CVR 상태 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fdr_cvr_status (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            equipment_type TEXT NOT NULL,
            part_number TEXT,
            serial_number TEXT,
            installation_date DATE,
            recording_duration_hours REAL,
            maintenance_status TEXT DEFAULT 'Operational',
            last_maintenance_date DATE,
            next_maintenance_date DATE,
            test_status TEXT DEFAULT 'Pass',
            last_test_date DATE,
            next_test_date DATE,
            responsible_person TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id)
        )
    ''')
    
    # 비상장비 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS emergency_equipment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            equipment_type TEXT NOT NULL,
            equipment_name TEXT NOT NULL,
            part_number TEXT,
            serial_number TEXT,
            installation_date DATE,
            expiry_date DATE,
            last_inspection_date DATE,
            next_inspection_date DATE,
            test_status TEXT DEFAULT 'Pass',
            last_test_date DATE,
            next_test_date DATE,
            adt_qualified BOOLEAN DEFAULT 0,
            elt_qualified BOOLEAN DEFAULT 0,
            status TEXT DEFAULT 'Active',
            responsible_person TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id)
        )
    ''')
    
    # 소프트웨어 보안관리 테이블
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS software_security (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            aircraft_id INTEGER,
            software_name TEXT NOT NULL,
            software_version TEXT,
            part_number TEXT,
            installation_date DATE,
            last_update_date DATE,
            security_status TEXT DEFAULT 'Secure',
            vulnerability_assessment_date DATE,
            next_assessment_date DATE,
            loadable_software BOOLEAN DEFAULT 0,
            backup_status TEXT DEFAULT 'Current',
            last_backup_date DATE,
            responsible_person TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (aircraft_id) REFERENCES aircraft (id)
        )
    ''')
    
    # 기존 테이블에 컬럼 추가 (마이그레이션)
    try:
        cursor.execute("ALTER TABLE maintenance_programs ADD COLUMN file_path TEXT")
    except:
        pass
    
    try:
        cursor.execute("ALTER TABLE maintenance_programs ADD COLUMN file_name TEXT")
    except:
        pass
    
    conn.commit()
    conn.close()

def get_connection():
    """데이터베이스 연결 반환"""
    return sqlite3.connect('aircraft_erp.db')

def execute_query(query, params=None):
    """쿼리 실행"""
    conn = get_connection()
    cursor = conn.cursor()
    if params:
        cursor.execute(query, params)
    else:
        cursor.execute(query)
    conn.commit()
    conn.close()

def fetch_data(query, params=None):
    """데이터 조회"""
    conn = get_connection()
    if params:
        df = pd.read_sql_query(query, conn, params=params)
    else:
        df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def get_table_columns(table_name):
    """테이블 컬럼 정보 조회"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    conn.close()
    return columns

def add_column_to_table(table_name, column_name, column_type):
    """테이블에 컬럼 추가"""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}")
        conn.commit()
        return True
    except Exception as e:
        print(f"Error adding column: {e}")
        return False
    finally:
        conn.close()

def delete_column_from_table(table_name, column_name):
    """테이블에서 컬럼 삭제 (SQLite 제한으로 인해 테이블 재생성)"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # 기존 테이블 구조 조회
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        # 삭제할 컬럼 제외한 컬럼 목록 생성
        remaining_columns = [col[1] for col in columns if col[1] != column_name]
        
        if not remaining_columns:
            return False
        
        # 새 테이블 생성
        columns_sql = ", ".join([f"{col[1]} {col[2]}" for col in columns if col[1] != column_name])
        cursor.execute(f"CREATE TABLE {table_name}_new ({columns_sql})")
        
        # 데이터 복사
        cursor.execute(f"INSERT INTO {table_name}_new SELECT {', '.join(remaining_columns)} FROM {table_name}")
        
        # 기존 테이블 삭제 및 새 테이블 이름 변경
        cursor.execute(f"DROP TABLE {table_name}")
        cursor.execute(f"ALTER TABLE {table_name}_new RENAME TO {table_name}")
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error deleting column: {e}")
        return False
    finally:
        conn.close()

def create_directories():
    """필요한 디렉토리 생성"""
    directories = ['certificates', 'maintenance_programs', 'adsb_attachments']
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)

def create_column_settings_table():
    """컬럼 설정 테이블 생성"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS column_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_name TEXT NOT NULL,
            column_name TEXT NOT NULL,
            display_name TEXT NOT NULL,
            is_visible BOOLEAN DEFAULT 1,
            column_order INTEGER DEFAULT 0,
            column_width INTEGER DEFAULT 150,
            column_type TEXT DEFAULT 'text',
            is_required BOOLEAN DEFAULT 0,
            default_value TEXT,
            validation_rule TEXT,
            dropdown_options TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(table_name, column_name)
        )
    ''')
    
    conn.commit()
    conn.close()

def create_audit_log_table():
    """감사 로그 테이블 생성"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_name TEXT NOT NULL,
            record_id INTEGER,
            action TEXT NOT NULL,
            field_name TEXT,
            old_value TEXT,
            new_value TEXT,
            user_id INTEGER,
            username TEXT,
            ip_address TEXT,
            user_agent TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def get_column_settings(table_name):
    """테이블의 컬럼 설정 조회"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT column_name, display_name, is_visible, column_order, column_width, 
               column_type, is_required, default_value, validation_rule, dropdown_options
        FROM column_settings 
        WHERE table_name = ? 
        ORDER BY column_order
    ''', (table_name,))
    
    settings = cursor.fetchall()
    conn.close()
    return settings

def save_column_settings(table_name, settings):
    """컬럼 설정 저장"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # 기존 설정 삭제
        cursor.execute('DELETE FROM column_settings WHERE table_name = ?', (table_name,))
        
        # 새 설정 저장
        for setting in settings:
            cursor.execute('''
                INSERT INTO column_settings 
                (table_name, column_name, display_name, is_visible, column_order, column_width,
                 column_type, is_required, default_value, validation_rule, dropdown_options)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (table_name, setting['column_name'], setting['display_name'], 
                  setting['is_visible'], setting['column_order'], setting['column_width'],
                  setting.get('column_type', 'text'), setting.get('is_required', False),
                  setting.get('default_value', ''), setting.get('validation_rule', ''),
                  setting.get('dropdown_options', '')))
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error saving column settings: {e}")
        return False
    finally:
        conn.close()

def get_table_columns(table_name):
    """테이블의 실제 컬럼 정보 조회"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    conn.close()
    return columns

def add_column_to_table_advanced(table_name, column_name, column_type, default_value=None, is_required=False):
    """테이블에 고급 컬럼 추가"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # 컬럼 추가
        if default_value:
            cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type} DEFAULT '{default_value}'")
        else:
            cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}")
        
        # 컬럼 설정에 추가
        cursor.execute('''
            INSERT INTO column_settings 
            (table_name, column_name, display_name, is_visible, column_order, column_width,
             column_type, is_required, default_value)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (table_name, column_name, column_name, True, 999, 150, column_type, is_required, default_value or ''))
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error adding column: {e}")
        return False
    finally:
        conn.close()

def delete_column_from_table_advanced(table_name, column_name):
    """테이블에서 고급 컬럼 삭제"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # 컬럼 설정에서 삭제
        cursor.execute('DELETE FROM column_settings WHERE table_name = ? AND column_name = ?', 
                      (table_name, column_name))
        
        # 실제 컬럼 삭제 (SQLite 제한으로 인해 테이블 재생성)
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        # 삭제할 컬럼 제외한 컬럼 목록 생성
        remaining_columns = [col[1] for col in columns if col[1] != column_name]
        
        if not remaining_columns:
            return False
        
        # 새 테이블 생성
        columns_sql = ", ".join([f"{col[1]} {col[2]}" for col in columns if col[1] != column_name])
        cursor.execute(f"CREATE TABLE {table_name}_new ({columns_sql})")
        
        # 데이터 복사
        cursor.execute(f"INSERT INTO {table_name}_new SELECT {', '.join(remaining_columns)} FROM {table_name}")
        
        # 기존 테이블 삭제 및 새 테이블 이름 변경
        cursor.execute(f"DROP TABLE {table_name}")
        cursor.execute(f"ALTER TABLE {table_name}_new RENAME TO {table_name}")
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Error deleting column: {e}")
        return False
    finally:
        conn.close()

def get_column_types():
    """지원하는 컬럼 타입 목록 반환"""
    return {
        'text': '텍스트',
        'integer': '정수',
        'real': '실수',
        'date': '날짜',
        'datetime': '날짜시간',
        'boolean': '참/거짓',
        'dropdown': '드롭다운',
        'multiselect': '다중선택',
        'textarea': '긴 텍스트',
        'email': '이메일',
        'url': 'URL',
        'phone': '전화번호'
    }

def log_audit(table_name, record_id, action, field_name=None, old_value=None, new_value=None, user_id=None, username=None, ip_address=None, user_agent=None):
    """감사 로그 기록 (재시도 로직 포함)"""
    import time
    import sqlite3
    
    max_retries = 3
    retry_delay = 0.1  # 100ms
    
    for attempt in range(max_retries):
        conn = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO audit_logs 
                (table_name, record_id, action, field_name, old_value, new_value, 
                 user_id, username, ip_address, user_agent)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (table_name, record_id, action, field_name, old_value, new_value, 
                  user_id, username, ip_address, user_agent))
            
            conn.commit()
            return True
            
        except sqlite3.OperationalError as e:
            if "database is locked" in str(e) and attempt < max_retries - 1:
                print(f"Database locked, retrying in {retry_delay}s... (attempt {attempt + 1}/{max_retries})")
                time.sleep(retry_delay)
                retry_delay *= 2  # 지수 백오프
                continue
            else:
                print(f"Error logging audit: {e}")
                return False
        except Exception as e:
            print(f"Error logging audit: {e}")
            return False
        finally:
            if conn:
                conn.close()
    
    return False

def get_audit_logs(table_name=None, record_id=None, user_id=None, limit=100):
    """감사 로그 조회"""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM audit_logs WHERE 1=1"
    params = []
    
    if table_name:
        query += " AND table_name = ?"
        params.append(table_name)
    
    if record_id:
        query += " AND record_id = ?"
        params.append(record_id)
    
    if user_id:
        query += " AND user_id = ?"
        params.append(user_id)
    
    query += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    logs = cursor.fetchall()
    conn.close()
    return logs

def get_user_info():
    """현재 사용자 정보 조회"""
    import streamlit as st
    if 'user' in st.session_state and st.session_state.user:
        return {
            'user_id': st.session_state.user[0],
            'username': st.session_state.user[1],
            'ip_address': st.session_state.get('client_ip', 'Unknown'),
            'user_agent': st.session_state.get('user_agent', 'Unknown')
        }
    return None
