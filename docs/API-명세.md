# API 명세

## RAG Search API (FastAPI, :8000)

> Base URL: `https://test.gngmeta.com/rag/api`

### 인증

| 엔드포인트 | 메서드 | 인증 | 설명 |
|-----------|--------|------|------|
| `/token` | POST | - | OAuth2 로그인, JWT 토큰 발급 |
| `/register` | POST | - | 신규 사용자 등록 |
| `/users/me` | GET | Bearer | 현재 사용자 정보 조회 |

#### POST /token

```
Content-Type: application/x-www-form-urlencoded

username=info@gngmeta.com&password=admin1234
```

**응답:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer"
}
```

#### POST /register

```json
{
  "email": "user@example.com",
  "password": "securepass",
  "full_name": "홍길동"
}
```

### 컬렉션 관리

| 엔드포인트 | 메서드 | 인증 | 설명 |
|-----------|--------|------|------|
| `/collections` | GET | Bearer | 전체 컬렉션 목록 조회 |
| `/collections` | POST | Bearer | 새 컬렉션 생성 |
| `/collections/{id}` | GET | Bearer | 컬렉션 내 문서 목록 (?refresh=true로 상태 갱신) |
| `/collections/{id}` | DELETE | Bearer | 컬렉션 삭제 (문서 포함) |

#### POST /collections

```json
{
  "name": "Core Reports"
}
```

**응답:**
```json
{
  "id": 1,
  "name": "Core Reports",
  "xai_id": "col_abc123",
  "created_at": "2026-01-15T10:30:00",
  "documents_count": 0,
  "processing_count": 0,
  "failed_count": 0,
  "status": "active"
}
```

### 문서 관리

| 엔드포인트 | 메서드 | 인증 | 설명 |
|-----------|--------|------|------|
| `/collections/{id}/upload` | POST | Bearer | 문서 업로드 (multipart/form-data) |
| `/documents/{id}` | DELETE | Bearer | 문서 삭제 |

#### POST /collections/{id}/upload

```
Content-Type: multipart/form-data

file: (binary)
category: "정책보고서" (optional)
tags: "ZEB,탄소,에너지" (optional, 쉼표 구분)
version: "v1.0" (optional)
date: "2026-01-15" (optional)
```

**응답:**
```json
{
  "status": "uploaded",
  "document_id": 5,
  "xai_doc_id": "doc_xyz789"
}
```

### 채팅 (RAG)

| 엔드포인트 | 메서드 | 인증 | 설명 |
|-----------|--------|------|------|
| `/chat` | POST | Bearer | RAG 기반 질의응답 |

#### POST /chat

```json
{
  "query": "ZEB 인증 기준은?",
  "collection_id": 1,
  "filters": {
    "category": "정책보고서",
    "tags": ["ZEB"],
    "date_from": "2025-01-01",
    "date_to": "2026-12-31"
  }
}
```

**응답:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "answer": "ZEB 인증 기준은 다음과 같습니다...\n\n- 에너지 자립률 100% 이상\n- ...",
  "citations": [
    {"text": "ZEB 인증 가이드라인 2025, p.15"}
  ],
  "cached": false,
  "latency_ms": 2340
}
```

### 기타

| 엔드포인트 | 메서드 | 인증 | 설명 |
|-----------|--------|------|------|
| `/health` | GET | - | 헬스체크 (모델명 포함) |
| `/stats` | GET | Bearer | 사용량 통계 대시보드 |

---

## Ontology OAG API (Flask, :5001)

> Base URL: `https://test.gngmeta.com/oag/api`

### 인증

| 엔드포인트 | 메서드 | 설명 |
|-----------|--------|------|
| `/api/auth/login` | POST | 이메일 기반 로그인 |

### 데이터셋

| 엔드포인트 | 메서드 | 설명 |
|-----------|--------|------|
| `/api/datasets` | GET | 전체 데이터셋 조회 |
| `/api/datasets` | POST | 새 데이터셋 등록 (JSON 데이터 포함) |

### TTL 온톨로지

| 엔드포인트 | 메서드 | 설명 |
|-----------|--------|------|
| `/api/ttl` | POST | TTL 콘텐츠 저장 |
| `/api/fuseki/upload` | POST | TTL 데이터를 Fuseki에 업로드 |
| `/api/fuseki/status` | GET | Fuseki 서버 상태 확인 |

### SPARQL

| 엔드포인트 | 메서드 | 설명 |
|-----------|--------|------|
| `/api/sparql/execute` | POST | SPARQL 쿼리 실행 |
| `/api/sparql/history` | GET | 최근 10건 실행 이력 |

#### POST /api/sparql/execute

```json
{
  "query": "SELECT ?s ?p ?o WHERE { ?s ?p ?o } LIMIT 10",
  "fuseki_endpoint": "http://localhost:3030/fc/sparql",
  "executed_by": "admin-uuid-1234"
}
```

**응답:**
```json
{
  "results": { "head": { "vars": ["s","p","o"] }, "results": { "bindings": [...] } },
  "execution_time": 45
}
```

### 정책 관리

| 엔드포인트 | 메서드 | 설명 |
|-----------|--------|------|
| `/api/policies` | GET | 전체 정책 조회 |
| `/api/policies` | POST | 새 정책 생성 |
| `/api/policies/{id}` | PUT | 정책 수정 |
| `/api/policies/{id}` | DELETE | 정책 삭제 |

### 분석 및 파이프라인

| 엔드포인트 | 메서드 | 설명 |
|-----------|--------|------|
| `/api/analyze` | POST | LLM 기반 정책 분석 |
| `/api/analyses` | GET | 전체 분석 결과 조회 |
| `/api/run` | POST | 7단계 자동화 파이프라인 실행 |
| `/api/policy` | GET/POST | 레거시 파일 기반 정책 관리 |

### 프록시

| 엔드포인트 | 메서드 | 설명 |
|-----------|--------|------|
| `/api/proxy` | POST | 외부 API 프록시 (CORS 우회) |
