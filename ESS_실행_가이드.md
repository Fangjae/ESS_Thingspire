# 🔋 ESS 대시보드 실행 가이드

## 📋 개요
이 가이드는 ESS(Energy Storage System) 분석 및 모니터링 시스템의 실행 방법을 설명합니다.

## 🗂️ 파일 구조
```
ESS/
├── ess_dashboard.html              # 정적 ESS 대시보드
├── ess_analysis_advanced.py        # 고급 ESS 분석 스크립트
├── ess_realtime_monitor.py         # 실시간 모니터링 시스템
├── templates/
│   └── ess_monitor.html           # 실시간 모니터링 템플릿
├── requirements.txt               # Python 패키지 요구사항
├── ESS_실행_가이드.md             # 이 파일
└── 기존 데이터 파일들...
```

## 🚀 실행 방법

### 1. 전력요금 절감 대시보드 (추천)
계절별 시간대별 전력요금 구조를 반영한 ESS 경제성 분석 대시보드입니다.

```bash
# 웹 브라우저에서 파일 열기
start ess_tariff_dashboard.html
```

**특징:**
- ⚡ 계절별 시간대별 전력요금 구조 분석
- 🔋 ESS 충방전 전략 기반 경제성 분석
- 💰 전력요금 절감 효과 시각화
- 🌍 계절별 최적화 시나리오 제공

### 2. 정적 대시보드 실행
기존 데이터 기반 분석 결과를 표시합니다.

```bash
# 웹 브라우저에서 파일 열기
start ess_dashboard.html
```

**특징:**
- 📊 기존 데이터 기반 분석 결과 표시
- 📈 Chart.js를 이용한 인터랙티브 차트
- 💰 경제성 분석 및 권장사항 제공
- 📱 반응형 디자인

### 3. 전력요금 절감 분석 실행 (추천)
계절별 시간대별 전력요금 구조를 반영한 상세 분석을 실행합니다.

```bash
# 가상환경 생성 (권장)
python -m venv ess_env
ess_env\Scripts\activate  # Windows
# source ess_env/bin/activate  # Linux/Mac

# 패키지 설치
pip install -r requirements.txt

# 전력요금 절감 분석 실행
python run_ess_tariff_analysis.py

# 특정 데이터 파일로 분석
python run_ess_tariff_analysis.py "path/to/your/data.xlsx"
```

### 4. 고급 분석 실행
더 상세한 분석과 시각화를 원한다면 Python 스크립트를 실행하세요.

```bash
# 패키지 설치 (위에서 이미 설치했다면 생략)
pip install -r requirements.txt

# 분석 실행
python ess_analysis_advanced.py

# 특정 데이터 파일로 분석
python ess_analysis_advanced.py "path/to/your/data.xlsx"
```

**생성되는 파일:**
- `ess_tariff_analysis.png` - 전력요금 구조 분석 차트
- `ess_daily_operation.png` - 일별 운영 패턴 차트
- `ESS_전력요금_절감_보고서.md` - 전력요금 절감 분석 보고서
- `ess_tariff_analysis.csv` - 상세 분석 결과
- `ess_operation_data.csv` - 운영 데이터

**고급 분석 생성 파일:**
- `ess_analysis_comprehensive.png` - 종합 분석 차트
- `ess_peak_analysis.png` - 피크 분석 차트
- `ESS_분석_보고서.md` - 상세 분석 보고서
- `ess_requirements.csv` - ESS 요구사항
- `economic_analysis.csv` - 경제성 분석

### 5. 실시간 모니터링 실행
실시간 ESS 상태 모니터링과 제어 기능을 사용하려면 Flask 애플리케이션을 실행하세요.

```bash
# 패키지 설치 (위에서 이미 설치했다면 생략)
pip install -r requirements.txt

# 실시간 모니터링 서버 시작
python ess_realtime_monitor.py
```

**접속 방법:**
- 🌐 웹 브라우저에서 `http://localhost:5000` 접속
- 📱 모바일에서도 접속 가능 (같은 네트워크)

**주요 기능:**
- 📊 실시간 SoC, 전력, 온도 모니터링
- 🎛️ 원격 제어 (충전/방전/정지)
- 🚨 알람 및 경고 시스템
- 📈 실시간 차트 및 히스토리

## 📊 대시보드 기능 설명

### 정적 대시보드 (ess_dashboard.html)
1. **부하 시계열 분석**
   - 시간대별 부하 패턴
   - 피크 시간 식별
   - 부하 분포 분석

2. **ESS 용량 산정**
   - 피크 절감률별 필요 용량
   - 최적 ESS 사양 추천
   - 기술적 요구사항

3. **경제성 분석**
   - 투자비용 및 수익 분석
   - 투자회수기간 계산
   - NPV (순현재가치) 분석

4. **운영 전략**
   - 피크 시이프팅 전략
   - 충전 최적화 방안
   - DR 참여 수익 모델

### 실시간 모니터링 (ess_realtime_monitor.py)
1. **실시간 상태 모니터링**
   - SoC (State of Charge)
   - 전력, 전압, 전류
   - 온도 및 건강도

2. **원격 제어**
   - 자동/수동/점검 모드
   - 충전/방전 제어
   - 운영 모드 전환

3. **알람 시스템**
   - SoC 경고
   - 온도 이상
   - 시스템 오류

4. **데이터 로깅**
   - 24시간 히스토리
   - 실시간 차트
   - 알람 로그

## 🔧 설정 및 커스터마이징

### ESS 파라미터 수정
`ess_analysis_advanced.py`에서 다음 파라미터를 수정할 수 있습니다:

```python
# ESS 비용 (kWh당)
ess_cost_per_kwh = 14000000  # 원/kWh

# 전력요금 (kWh당)
electricity_price = 120  # 원/kWh

# DR 보상 (kWh당)
dr_price = 700  # 원/kWh

# 배터리 효율
DoD = 0.9  # Depth of Discharge
eta_rt = 0.9  # Round-trip efficiency
```

### 실시간 모니터링 설정
`ess_realtime_monitor.py`에서 다음을 수정할 수 있습니다:

```python
# 업데이트 주기 (초)
time.sleep(5)  # 5초마다 업데이트

# ESS 사양
'capacity_kwh': 200,  # ESS 용량
'max_charge_kw': 100,  # 최대 충전 전력
'max_discharge_kw': 100,  # 최대 방전 전력
```

## 🐛 문제 해결

### 1. 패키지 설치 오류
```bash
# pip 업그레이드
python -m pip install --upgrade pip

# 개별 패키지 설치
pip install Flask pandas numpy matplotlib seaborn openpyxl
```

### 2. 데이터 파일 오류
- Excel 파일이 올바른 컬럼명을 가지고 있는지 확인
- `_time`, `active_power_total` 컬럼이 존재하는지 확인
- 데이터에 결측값이 없는지 확인

### 3. 실시간 모니터링 접속 오류
- 방화벽 설정 확인
- 포트 5000이 사용 중인지 확인
- `http://localhost:5000` 대신 `http://127.0.0.1:5000` 시도

### 4. 차트가 표시되지 않는 경우
- 인터넷 연결 확인 (Chart.js CDN 사용)
- 브라우저 개발자 도구에서 오류 메시지 확인
- JavaScript가 활성화되어 있는지 확인

## 📞 지원 및 문의

### 기술 지원
- Python 관련: Python 공식 문서 참조
- Flask 관련: Flask 공식 문서 참조
- Chart.js 관련: Chart.js 공식 문서 참조

### 데이터 분석 문의
- ESS 용량 산정 방법론
- 경제성 분석 기준
- 운영 전략 최적화

## 🔄 업데이트 및 개선

### 향후 개선 계획
1. **데이터베이스 연동**
   - MySQL/PostgreSQL 연동
   - 실시간 데이터 저장

2. **고급 분석 기능**
   - 머신러닝 기반 예측
   - 최적화 알고리즘 개선

3. **모바일 앱**
   - React Native 앱 개발
   - 푸시 알림 기능

4. **API 확장**
   - RESTful API 완성
   - 외부 시스템 연동

---

**📅 최종 업데이트: 2025년 1월**
**🔧 버전: 1.0.0**
**👨‍💻 개발자: ESS 분석 시스템**
