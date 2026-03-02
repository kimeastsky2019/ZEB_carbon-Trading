# test.gngmeta.com 서비스 Wiki

## 개요

**test.gngmeta.com**은 GnG International에서 운영하는 AI 기반 통합 플랫폼입니다.
시민 투자형 공공 ZEB(Zero Energy Building) 프로젝트를 중심으로, 문서 RAG 검색, 온톨로지 기반 정책 관리, AI 보안 모니터링 등 다양한 서비스를 하나의 도메인 아래 제공합니다.

- **서버**: GCP VM (34.50.62.46)
- **OS**: Ubuntu (Debian 기반)
- **웹서버**: Nginx (HTTPS, Let's Encrypt SSL)
- **도메인**: test.gngmeta.com

---

## 서비스 목록

| 서비스 | URL 경로 | 설명 | 기술 스택 |
|--------|----------|------|-----------|
| [메인 포털](메인-포털) | `/` | GnG AI Project 랜딩 페이지 | React (Vite) |
| [RAG Search](RAG-Search) | `/rag` | Grok 기반 문서 RAG 검색 시스템 | FastAPI + xAI SDK + React |
| [Ontology (OAG)](Ontology-OAG) | `/oag` | 온톨로지 기반 데이터/정책 관리 | Flask + Apache Jena Fuseki + React |
| [AI Sentinel](AI-Sentinel) | `/aisentinel` | AI 기반 이상 탐지 및 보안 모니터링 | React (Vite) |
| [AI Guardian](AI-Guardian) | `/AI_gd` | AI Guardian 서비스 | React (Vite) |

---

## 아키텍처 다이어그램

```
                        ┌──────────────────────────────────┐
                        │         Nginx (Reverse Proxy)     │
                        │      HTTPS + Let's Encrypt SSL    │
                        └──────────┬───────────────────────┘
                                   │
           ┌───────────┬───────────┼───────────┬──────────────┐
           │           │           │           │              │
      /            /rag        /oag      /aisentinel     /AI_gd
      │           │    │       │    │         │              │
  ┌───┴───┐  ┌───┴┐ ┌─┴──┐ ┌──┴┐ ┌┴───┐  ┌──┴───┐    ┌────┴───┐
  │ Main  │  │RAG │ │Fast│ │OAG│ │Flask│  │Senti-│    │Guard-  │
  │Portal │  │ UI │ │API │ │ UI│ │ API │  │ nel  │    │ ian    │
  │(React)│  │    │ │:8000│ │   │ │:5001│  │(React)│   │(React) │
  └───────┘  └────┘ └──┬─┘ └───┘ └──┬─┘  └──────┘    └────────┘
                       │             │
                  ┌────┴───┐   ┌────┴────────┐
                  │xAI Grok│   │Apache Jena  │
                  │  API   │   │Fuseki :3030 │
                  └────────┘   └─────────────┘
```

---

## 페이지 목록

- [[메인 포털]] - 메인 랜딩 페이지 기능 설명
- [[RAG Search]] - Grok 기반 RAG 검색 시스템 상세
- [[Ontology OAG]] - 온톨로지 정책 관리 시스템 상세
- [[AI Sentinel]] - AI 보안 모니터링 솔루션
- [[AI Guardian]] - AI Guardian 서비스
- [[API 명세]] - 전체 REST API 엔드포인트 명세
- [[배포 및 인프라]] - 서버 구성 및 배포 가이드
