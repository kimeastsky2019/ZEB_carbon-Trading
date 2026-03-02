# AI Sentinel (AI 보안 모니터링 솔루션)

## 개요

| 항목 | 내용 |
|------|------|
| URL | `https://test.gngmeta.com/aisentinel` |
| 프레임워크 | React (Vite 빌드) |
| 디렉토리 | `aisentinel/` |
| 설명 | AI 기반 실시간 이상 탐지 및 보안 모니터링 솔루션 |

## 핵심 기능

### 1. 실시간 AI 보안 감시

AI 기술을 활용한 보안 위협 실시간 모니터링 대시보드를 제공합니다.

- **이상 탐지 (Anomaly Detection)**: AI 모델 기반으로 비정상 패턴을 실시간 감지
- **보안 모니터링 대시보드**: 시각화된 보안 현황 대시보드 제공
- **리스크 분석**: 위험 수준 분석 및 시각화

### 2. UI 구성

| 에셋 | 설명 |
|------|------|
| `assets/dashboard_hero-DHrpzTzZ.png` | 대시보드 히어로 이미지 |
| `assets/risk_tech-BYgRdxBi.png` | 리스크 기술 관련 이미지 |
| `assets/data_viz-4q_OgEoY.png` | 데이터 시각화 이미지 |
| `assets/index-9JA4HmTA.js` | React 번들 앱 |
| `assets/index-x3hbgPTU.css` | 스타일시트 |

### 3. 특징

- **SPA(Single Page Application)**: React 기반 클라이언트 사이드 렌더링
- **반응형 디자인**: 다양한 기기에서 최적화된 UI 제공
- **Open Graph / Twitter Card**: SNS 공유 시 미리보기 최적화
  - 제목: "AI Sentinel – 실시간 AI 보안 감시"
  - 설명: "AI 기반 이상 탐지 및 보안 모니터링 솔루션"

### 4. 배포 구성

```
/aisentinel
├── index.html            # SPA 엔트리 포인트
├── favicon.ico           # 파비콘
├── placeholder.svg       # 플레이스홀더 이미지
├── robots.txt            # 검색엔진 크롤링 설정
└── assets/
    ├── index-9JA4HmTA.js     # React 번들
    ├── index-x3hbgPTU.css    # 스타일시트
    ├── dashboard_hero-*.png  # 대시보드 히어로
    ├── risk_tech-*.png       # 리스크 기술
    └── data_viz-*.png        # 데이터 시각화
```

- Nginx에서 정적 에셋은 1년 캐시 + immutable 설정
- HTML은 캐시 비활성화로 최신 버전 보장
