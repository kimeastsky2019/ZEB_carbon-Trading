# AI Guardian (GnG AI Guardian)

## 개요

| 항목 | 내용 |
|------|------|
| URL | `https://test.gngmeta.com/AI_gd` |
| 프레임워크 | React (Vite 빌드) |
| 디렉토리 | `AI_gd/` |
| 설명 | GnG AI Guardian 서비스 |

## 핵심 기능

### 1. AI Guardian 서비스

GnG에서 제공하는 AI Guardian 솔루션의 프론트엔드 인터페이스입니다.

- **AI 기반 보호 시스템**: 데이터 및 시스템 보호 기능 제공
- **통합 대시보드**: 상태 모니터링 및 관리 인터페이스

### 2. 배포 구성

```
/AI_gd
├── index.html                # SPA 엔트리 포인트
├── favicon.ico               # 파비콘
├── placeholder.svg           # 플레이스홀더 이미지
├── robots.txt                # 검색엔진 크롤링 설정
└── assets/
    ├── index-CyWamR_J.js     # React 번들
    └── index-BdVC-nJT.css    # 스타일시트
```

### 3. Nginx 라우팅

- `/AI_gd/` 경로로 서비스되며, `root` 디렉티브로 웹루트 하위에서 직접 서빙
- 정적 에셋은 1년 캐시 적용
- HTML은 `no-store` 캐시 정책으로 항상 최신 버전 제공
- `/var/www/test.gngmeta.com/AI_gd/` 심볼릭 링크 → `/home/metal/AI_gd/`
