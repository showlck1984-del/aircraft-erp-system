# 항공기 정비 ERP 시스템

전문적인 항공기 정비 관리를 위한 웹 기반 ERP 시스템입니다.

## 🚀 주요 기능

### 📊 대시보드
- 직관적인 카드 기반 네비게이션
- 사용자 권한별 메뉴 표시
- 실시간 시스템 상태 모니터링

### ✈️ 항공기 관리
- **기체 프로필**: 항공기 기본 정보 관리
- **정비 이력**: 정비 작업 기록 및 추적
- **증명서 관리**: 각종 증명서 및 PDF 문서 관리
- **중량평형**: W&B 데이터 관리 및 계산
- **정비프로그램**: AD/SB/개조·수리 문서 관리
- **운항장비**: 장비 구성, MEL Item, FDR/CVR 관리

### 🔐 권한 관리
- **관리자**: 모든 기능 접근 가능
- **사용자**: 조회 전용, 제한된 기능

### 📈 감사 및 로깅
- 모든 데이터 변경 이력 추적
- 사용자별 활동 로그
- 데이터 무결성 보장

## 🛠️ 기술 스택

- **Frontend**: Streamlit
- **Backend**: Python
- **Database**: SQLite
- **Language**: Python 3.11+

## 📦 설치 및 실행

### 1. 저장소 클론
```bash
git clone https://github.com/yourusername/aircraft-erp.git
cd aircraft-erp
```

### 2. 가상환경 생성 및 활성화
```bash
# Windows
python -m venv aircraft_erp_env
aircraft_erp_env\Scripts\activate

# macOS/Linux
python -m venv aircraft_erp_env
source aircraft_erp_env/bin/activate
```

### 3. 의존성 설치
```bash
pip install -r requirements.txt
```

### 4. 애플리케이션 실행
```bash
streamlit run main.py
```

### 5. 브라우저에서 접속
- Local URL: http://localhost:8501
- 기본 로그인: admin/admin (관리자), user/user (사용자)

## 📁 프로젝트 구조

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
├── requirements.txt        # 의존성 패키지
├── CHANGELOG.md           # 변경 이력
└── README.md              # 프로젝트 설명
```

## 🔧 개발 가이드

### 데이터베이스 스키마
- `aircraft`: 항공기 기본 정보
- `maintenance_history`: 정비 이력
- `certificates`: 증명서 정보
- `weight_balance`: 중량평형 데이터
- `maintenance_programs`: 정비프로그램
- `adsb_modifications`: AD/SB/개조·수리
- `equipment_configuration`: 장비 구성
- `mel_items`: MEL Item 리스트
- `fdr_cvr_status`: FDR/CVR 상태
- `emergency_equipment`: 비상장비
- `software_security`: 소프트웨어 보안관리

### 권한 시스템
- `is_admin()`: 관리자 권한 확인
- `check_login()`: 로그인 상태 확인
- `log_audit()`: 감사 로그 기록

## 📝 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

## 🤝 기여하기

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📞 지원

문제가 있으시면 이슈를 생성해 주세요.

---

**개발자**: [Your Name]  
**버전**: 1.0.0  
**최종 업데이트**: 2025-09-18