# test.gngmeta.com - GnG AI Platform

시민 투자형 공공 ZEB(Zero Energy Building) 플랫폼을 중심으로, AI 기반 문서 검색, 온톨로지 정책 관리, 보안 모니터링 등 다양한 서비스를 통합 제공하는 플랫폼입니다.

## 서비스 구성

| 서비스 | URL 경로 | 설명 | 기술 스택 |
|--------|----------|------|-----------|
| 메인 포털 | `/` | GnG AI Project 랜딩 페이지 | React (Vite) |
| RAG Search | `/rag` | Grok 기반 문서 RAG 검색 시스템 | FastAPI + xAI SDK + React |
| Ontology (OAG) | `/oag` | 온톨로지 기반 데이터/정책 관리 | Flask + Apache Jena Fuseki + React |
| AI Sentinel | `/aisentinel` | AI 기반 이상 탐지 및 보안 모니터링 | React (Vite) |
| AI Guardian | `/AI_gd` | AI Guardian 서비스 | React (Vite) |

## 아키텍처

```
                    ┌──────────────────────────────────┐
                    │       Nginx (Reverse Proxy)       │
                    │     HTTPS + Let's Encrypt SSL     │
                    └──────────┬───────────────────────┘
                               │
       ┌───────────┬───────────┼───────────┬──────────────┐
       │           │           │           │              │
  /            /rag        /oag      /aisentinel     /AI_gd
  │           │    │       │    │         │              │
┌─┴──┐   ┌───┴┐ ┌─┴──┐ ┌──┴┐ ┌┴───┐  ┌──┴───┐    ┌────┴───┐
│Main│   │RAG │ │Fast│ │OAG│ │Flask│  │Senti-│    │Guard-  │
│Page│   │ UI │ │API │ │ UI│ │ API │  │ nel  │    │ ian    │
└────┘   └────┘ └──┬─┘ └───┘ └──┬─┘  └──────┘    └────────┘
                   │             │
              ┌────┴───┐   ┌────┴────────┐
              │xAI Grok│   │Apache Jena  │
              │  API   │   │Fuseki :3030 │
              └────────┘   └─────────────┘
```

## 문서

상세 기능 설명은 [`docs/`](docs/) 디렉토리를 참조하세요.

- [Home (전체 개요)](docs/Home.md)
- [메인 포털](docs/메인-포털.md)
- [RAG Search](docs/RAG-Search.md) - Grok 기반 RAG 문서 검색 시스템
- [Ontology OAG](docs/Ontology-OAG.md) - 온톨로지 정책 관리 시스템
- [AI Sentinel](docs/AI-Sentinel.md) - AI 보안 모니터링 솔루션
- [AI Guardian](docs/AI-Guardian.md) - AI Guardian 서비스
- [API 명세](docs/API-명세.md) - REST API 엔드포인트 전체 명세
- [배포 및 인프라](docs/배포-및-인프라.md) - 서버 구성 및 배포 가이드

## 서버 정보

- **도메인**: test.gngmeta.com
- **인프라**: GCP VM (Ubuntu)
- **웹서버**: Nginx + Let's Encrypt SSL

## 주의사항

- `.env` 파일은 보안상 Git에 포함되지 않습니다
- 서버 배포 시 `.env` 파일을 별도 구성해야 합니다
