# 항공기 정비 ERP 시스템 - 변경 이력

## [v1.0.0] - 2025-09-18

### 🎯 주요 기능
- **대시보드**: 카드 기반 네비게이션 시스템
- **항공기 관리**: 기체 프로필, 정비이력, 증명서, 중량평형 관리
- **정비프로그램**: AD/SB/개조·수리, 작업 관리
- **운항장비**: 장비 구성, MEL Item, FDR/CVR, 비상장비 관리
- **관리자 기능**: 컬럼 관리, 감사 로그

### 🔧 기술적 개선사항
- **권한 관리**: 관리자/사용자 권한 분리
- **UI/UX**: 아이콘 제거, 전문적인 디자인 적용
- **데이터베이스**: SQLite 기반 데이터 저장
- **국제화**: 다국어 지원 (한국어/영어)

### 📁 프로젝트 구조
```
aircraft-erp/
├── main.py                 # 메인 애플리케이션
├── database.py             # 데이터베이스 관리
├── auth.py                 # 인증 시스템
├── pages_backup/           # 페이지 모듈들
│   ├── dashboard.py        # 대시보드
│   ├── aircraft_manager.py # 항공기 관리
│   ├── column_manager.py   # 컬럼 관리
│   └── audit_log.py        # 감사 로그
├── utils/                  # 유틸리티
│   ├── language.py         # 언어 설정
│   └── helpers.py          # 헬퍼 함수
└── requirements.txt        # 의존성 패키지
```

### 🚀 설치 및 실행
1. 가상환경 생성: `python -m venv aircraft_erp_env`
2. 가상환경 활성화: `aircraft_erp_env\Scripts\activate`
3. 패키지 설치: `pip install -r requirements.txt`
4. 애플리케이션 실행: `streamlit run main.py`

### 📝 개발 노트
- Streamlit 기반 웹 애플리케이션
- 반응형 디자인 적용
- 관리자 전용 기능 구현
- 데이터 무결성 보장을 위한 감사 로그
