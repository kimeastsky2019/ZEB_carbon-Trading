# RAG Search (Grok 기반 문서 검색 시스템)

## 개요

| 항목 | 내용 |
|------|------|
| URL | `https://test.gngmeta.com/rag` |
| API | `https://test.gngmeta.com/rag/api/` |
| 백엔드 | FastAPI (Python, 비동기) |
| AI 엔진 | xAI Grok API (grok-beta / grok-4-1-fast) |
| DB | SQLite (aiosqlite, 비동기) |
| 프론트엔드 | React (Vite 빌드) |
| 디렉토리 | `grok-rag/` |

## 핵심 기능

### 1. 사용자 인증 시스템

JWT 기반의 사용자 인증을 제공합니다.

- **회원가입** (`POST /register`): 이메일/비밀번호로 신규 사용자 등록
- **로그인** (`POST /token`): OAuth2 Password Flow로 JWT 액세스 토큰 발급
- **내 정보 조회** (`GET /users/me`): 현재 로그인 사용자 정보 반환
- **비밀번호 보안**: bcrypt 해싱 적용
- **토큰 유효기간**: 24시간 (갱신 가능)

### 2. 컬렉션 관리 (Collection Management)

문서를 논리적 그룹으로 묶어 관리합니다. xAI Collections API와 로컬 DB를 동기화합니다.

- **컬렉션 목록** (`GET /collections`): 전체 컬렉션 조회 (문서 수, 처리 상태 포함)
- **컬렉션 생성** (`POST /collections`): xAI에 컬렉션 생성 후 로컬 DB에 동기 저장
- **컬렉션 삭제** (`DELETE /collections/{id}`): xAI + DB 양쪽에서 삭제 (관련 문서도 함께 삭제)
- **문서 상태 조회** (`GET /collections/{id}?refresh=true`): 개별 문서의 인덱싱 상태를 xAI에서 실시간 확인

### 3. 문서 업로드 및 인덱싱

다양한 형식의 문서를 업로드하면 xAI 벡터 인덱스에 자동 등록됩니다.

- **파일 업로드** (`POST /collections/{id}/upload`): 최대 10MB 파일 업로드
- **지원 형식**: PDF, TXT, MD, JPG, JPEG, PNG
- **메타데이터 태깅**: 카테고리, 태그, 버전, 날짜 등 필터링용 메타데이터 첨부 가능
- **상태 추적**: `pending` → `processing` → `processed` / `failed`
- **문서 삭제** (`DELETE /documents/{id}`): xAI + DB 동시 삭제

### 4. 폴더 일괄 업로드 (CLI 도구)

`ingest_folder.py`를 통해 로컬 폴더 내 파일을 일괄 업로드할 수 있습니다.

```bash
python ingest_folder.py \
  --collection-name "Core Reports" \
  --folder ./documents \
  --category "정책보고서" \
  --tags "ZEB,탄소" \
  --version "v1.0"
```

- 지원 확장자: `.pdf`, `.txt`, `.md`, `.jpg`, `.jpeg`, `.png`
- 최대 동시 업로드: 4건 (Semaphore 제어)
- 업로드 후 자동으로 인덱싱 완료까지 폴링

### 5. RAG 채팅 (핵심 기능)

업로드된 문서 기반으로 Grok AI가 질의응답을 수행합니다.

- **채팅 API** (`POST /chat`): 질문을 받아 관련 문서를 검색 후 답변 생성
- **하이브리드 검색**: xAI `collections_search` 도구로 키워드 + 벡터 검색 결합
- **필터링**: 카테고리, 태그, 버전, 날짜 범위 기반 고급 필터 지원
- **Grounded 답변**: 시스템 프롬프트로 근거 없는 추측 방지
  > "반드시 제공된 컨텍스트에 근거해 답변하라. 컨텍스트에 없는 내용은 추측하지 말고 '제공된 문서 근거로는 확인할 수 없습니다'라고 답하라."
- **출처 인용**: 답변 끝에 핵심 근거(문서명/페이지) 2~5개 bullet 제공
- **응답 캐싱**: TTL 기반 캐시 (기본 5분, 최대 2,048개)로 반복 질의 시 빠른 응답

### 6. 사용량 추적 및 통계

API 호출량, 비용, 레이턴시를 자동 추적합니다.

- **통계 대시보드** (`GET /stats`):
  - 전체 컬렉션 수
  - 전체 문서 수
  - 활성 사용자 수
  - 총 질의 횟수
  - 평균 레이턴시 (ms)
  - 누적 비용 (USD)
- **비용 계산**: 입력 토큰 $0.20/1M, 출력 토큰 $0.50/1M 기준 자동 산출

## 데이터 모델

```
┌─────────────┐     ┌─────────────┐
│  Collection  │────<│   Document   │
├─────────────┤     ├─────────────┤
│ id (PK)     │     │ id (PK)     │
│ name        │     │ name        │
│ xai_id      │     │ xai_doc_id  │
│ created_at  │     │ collection_id│
└─────────────┘     │ status      │
                    │ created_at  │
┌─────────────┐     └─────────────┘
│    User      │
├─────────────┤     ┌─────────────┐
│ id (PK)     │     │ UsageEvent  │
│ email       │     ├─────────────┤
│ hashed_pw   │     │ id (PK)     │
│ full_name   │     │ endpoint    │
│ created_at  │     │ model       │
└─────────────┘     │ tokens      │
                    │ cost_usd    │
                    │ latency_ms  │
                    │ cached      │
                    └─────────────┘
```

## 주요 설정값

| 환경변수 | 기본값 | 설명 |
|----------|--------|------|
| `XAI_API_KEY` | (필수) | xAI Chat API 키 |
| `XAI_MANAGEMENT_API_KEY` | (필수) | xAI Collections 관리 API 키 |
| `XAI_MODEL` | `grok-4-1-fast` | 사용할 Grok 모델 |
| `TOP_K` | `5` | 검색 시 반환할 최대 문서 수 |
| `CACHE_TTL_SEC` | `300` | 캐시 유효기간 (초) |
| `CACHE_MAXSIZE` | `2048` | 최대 캐시 항목 수 |
