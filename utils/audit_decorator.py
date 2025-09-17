import functools
from database import log_audit, get_user_info

def audit_log(action, table_name, record_id_field='id'):
    """감사 로그 데코레이터"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # 함수 실행 전
            user_info = get_user_info()
            
            # 함수 실행
            result = func(*args, **kwargs)
            
            # 함수 실행 후 감사 로그 기록
            try:
                if user_info and result:
                    # record_id 추출 (kwargs에서 또는 result에서)
                    record_id = None
                    if record_id_field in kwargs:
                        record_id = kwargs[record_id_field]
                    elif hasattr(result, 'lastrowid') and result.lastrowid:
                        record_id = result.lastrowid
                    elif isinstance(result, (int, str)):
                        record_id = result
                    
                    if record_id:
                        log_audit(
                            table_name=table_name,
                            record_id=record_id,
                            action=action,
                            user_id=user_info['user_id'],
                            username=user_info['username'],
                            ip_address=user_info['ip_address'],
                            user_agent=user_info['user_agent']
                        )
            except Exception as e:
                print(f"Audit log error: {e}")
            
            return result
        return wrapper
    return decorator

def audit_log_field_changes(table_name, record_id, old_data, new_data):
    """필드별 변경사항 감사 로그 기록"""
    user_info = get_user_info()
    
    if not user_info:
        return
    
    # 변경된 필드 찾기
    for field, new_value in new_data.items():
        old_value = old_data.get(field)
        
        if old_value != new_value:
            log_audit(
                table_name=table_name,
                record_id=record_id,
                action='UPDATE',
                field_name=field,
                old_value=str(old_value) if old_value is not None else None,
                new_value=str(new_value) if new_value is not None else None,
                user_id=user_info['user_id'],
                username=user_info['username'],
                ip_address=user_info['ip_address'],
                user_agent=user_info['user_agent']
            )

def audit_log_insert(table_name, record_id, data):
    """삽입 작업 감사 로그 기록"""
    user_info = get_user_info()
    
    if not user_info:
        return
    
    log_audit(
        table_name=table_name,
        record_id=record_id,
        action='INSERT',
        field_name='ALL_FIELDS',
        old_value=None,
        new_value=str(data),
        user_id=user_info['user_id'],
        username=user_info['username'],
        ip_address=user_info['ip_address'],
        user_agent=user_info['user_agent']
    )

def audit_log_delete(table_name, record_id, data):
    """삭제 작업 감사 로그 기록"""
    user_info = get_user_info()
    
    if not user_info:
        return
    
    log_audit(
        table_name=table_name,
        record_id=record_id,
        action='DELETE',
        field_name='ALL_FIELDS',
        old_value=str(data),
        new_value=None,
        user_id=user_info['user_id'],
        username=user_info['username'],
        ip_address=user_info['ip_address'],
        user_agent=user_info['user_agent']
    )
