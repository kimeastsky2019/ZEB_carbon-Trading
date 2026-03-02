# Ontology OAG (온톨로지 기반 정책 관리 시스템)

## 개요

| 항목 | 내용 |
|------|------|
| URL | `https://test.gngmeta.com/oag` |
| API | `https://test.gngmeta.com/oag/api/` (→ Flask :5001) |
| 백엔드 | Flask (Python) |
| 트리플스토어 | Apache Jena Fuseki (SPARQL 엔드포인트, :3030) |
| DB | SQLite (`ontology_db.sqlite`) |
| ERP 연동 | Microsoft Business Central (OData API) |
| 프론트엔드 | React (Vite 빌드) |
| 디렉토리 | `ontology/` |

## 핵심 기능

### 1. 사용자 인증

간단한 이메일 기반 로그인을 제공합니다.

- **로그인** (`POST /api/auth/login`): 이메일로 사용자 조회 후 Mock JWT 발급
- **기본 관리자**: `admin@example.com` (자동 생성)

### 2. 데이터셋 관리

원시 데이터(JSON)를 데이터셋으로 등록하고 관리합니다.

- **데이터셋 목록 조회** (`GET /api/datasets`): 전체 데이터셋을 최신순으로 조회
- **데이터셋 등록** (`POST /api/datasets`): 이름, 설명, JSON 데이터, 파일 크기를 포함하여 저장
- JSON 데이터는 텍스트로 직렬화하여 SQLite에 저장

### 3. TTL(Turtle) 온톨로지 변환

데이터셋을 RDF Turtle 형식으로 변환하여 시맨틱 웹 데이터로 만듭니다.

- **TTL 저장** (`POST /api/ttl`): 변환된 TTL 콘텐츠를 데이터셋과 연결하여 저장
- TTL은 W3C 표준 RDF 직렬화 형식으로, 온톨로지 기반 데이터 표현에 사용

### 4. Apache Jena Fuseki 연동

TTL 데이터를 Fuseki 트리플스토어에 로드하여 SPARQL 쿼리가 가능하게 합니다.

- **Fuseki 업로드** (`POST /api/fuseki/upload`): TTL 데이터를 Fuseki에 직접 업로드
  - `Content-Type: text/turtle`로 Fuseki의 데이터 엔드포인트에 POST
  - 기본 데이터셋: `fc` (→ `http://localhost:3030/fc/data`)
- **Fuseki 상태 확인** (`GET /api/fuseki/status`): Fuseki 서버 구동 여부 확인 (ping)

### 5. SPARQL 쿼리 실행 엔진

온톨로지 데이터에 대해 SPARQL 쿼리를 실행하고 결과를 반환합니다.

- **SPARQL 실행** (`POST /api/sparql/execute`):
  - 사용자가 입력한 SPARQL 쿼리를 Fuseki 엔드포인트로 전송
  - 실행 시간(ms) 측정
  - 쿼리와 결과를 `query_executions` 테이블에 자동 로깅
- **쿼리 히스토리** (`GET /api/sparql/history`): 최근 10건의 SPARQL 실행 기록 조회

### 6. 정책(Policy) 관리

SPARQL 기반 정책 규칙을 CRUD로 관리합니다.

- **정책 목록** (`GET /api/policies`): 전체 정책 목록 조회
- **정책 생성** (`POST /api/policies`): 정책명, 설명, SPARQL 쿼리, 상태(`draft`/`active`) 포함
- **정책 수정** (`PUT /api/policies/{id}`): 정책 내용 업데이트
- **정책 삭제** (`DELETE /api/policies/{id}`): 정책 삭제

### 7. LLM 기반 정책 분석

정책을 AI(LLM)로 분석하여 품질 점수와 권고사항을 생성합니다.

- **정책 분석** (`POST /api/analyze`): 정책 ID를 받아 분석 실행
  - 품질 점수 (0~100) 산출
  - 분석 결과 텍스트 생성
  - 결과를 `llm_analyses` 테이블에 저장
- **분석 이력** (`GET /api/analyses`): 전체 분석 결과 조회

### 8. Business Central 연동 (BC Verification)

Microsoft Business Central ERP와 연동하여 정책 의사결정을 검증합니다.

- **파이프라인 실행** (`POST /api/run`): 7단계 자동화 파이프라인 실행
  1. Data Collection (데이터 수집)
  2. TTL Transformation (온톨로지 변환)
  3. Fuseki Load (트리플스토어 적재)
  4. SPARQL Feature Extraction (특성 추출)
  5. Policy Decision Engine (정책 결정)
  6. **BC Procedure Verification** (Business Central 검증)
  7. Quality Gate (최종 품질 게이트)

- **BC 검증 로직** (`bc_connector.py`):
  - OData Bound/Unbound Action으로 정책 결정을 BC에 전송
  - 고객 신용한도 초과 시 FAIL 반환 (`CREDIT_LIMIT_EXCEEDED`)
  - 정상 시 PASS 반환
  - 실패 시 LLM 기반 수정 권고 자동 생성

### 9. 레거시 정책 관리

파일 기반의 간단한 정책 저장/조회를 제공합니다.

- **정책 저장/조회** (`POST/GET /api/policy`): `policy_decision.json` 파일로 정책 관리

## 데이터베이스 스키마

```sql
users           -- 사용자 정보 (id, email, password_hash, full_name)
datasets        -- 원시 데이터셋 (id, name, json_data, file_size, uploaded_by)
ttl_files       -- TTL 변환 결과 (id, dataset_id, ttl_content, created_by)
policies        -- 정책 규칙 (id, name, sparql_query, status)
llm_analyses    -- LLM 분석 결과 (id, policy_id, quality_score, analysis_result)
query_executions -- SPARQL 실행 이력 (id, query, results, execution_time)
```

## 파이프라인 흐름

```
JSON 데이터 ──→ TTL 변환 ──→ Fuseki 업로드 ──→ SPARQL 실행
                                                    │
                                              정책 결정 엔진
                                                    │
                                          BC 검증 (Business Central)
                                                    │
                                              Quality Gate
                                                    │
                                            PASS / FAIL + 권고
```
