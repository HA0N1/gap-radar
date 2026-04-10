# GapRadar — 미장 급등주 실시간 스크리너

> 프리마켓/장중 급등주를 자동 탐지하고, 거래량·뉴스 필터를 거쳐 "이유 있는 급등"만 알림으로 발송하는 파이프라인 서버
>
> **워밍업 프로젝트 | 난이도 ⭐⭐~⭐⭐⭐**

---

## 프로젝트 컨셉

미국 주식 프리마켓(04:00~09:30 ET) 및 장중 급등주를 주기적으로 스캔하여, 거래량 필터 → 뉴스 필터를 통과한 종목만 Slack/Discord로 알림 발송하는 서버.

---

## 로드맵

```
[MVP — 3~4주]                        [2차 — 2~3주]
 급등주 스캔 (STEP 1)                  차트 구조 분석 (STEP 4)
 거래량 필터 (STEP 2)                  눌림 vs 폭락 판별 (STEP 5)
 뉴스 필터 (STEP 3)                    리스크 체크 (STEP 6)
 알림 발송 + 이력 저장                  종합 스코어링
 JWT 인증 + 조회 API
 Docker 구성
```

---

## MVP 아키텍처

```
[Celery Beat]
  │  프리마켓: 1분 / 장중: 30초
  ▼
[STEP 1] 급등주 스캔 ──── Alpaca API
  │  상승률 +5% 이상 + 거래대금 기준
  │  → 후보 10~20개
  ▼
[STEP 2] 거래량 필터 ──── Redis (평균 거래량 캐싱)
  │  volume_ratio >= 3
  │  → 5~10개
  ▼
[STEP 3] 뉴스 필터 ──── Finnhub News API
  │  최근 24h 뉴스 + 키워드 매칭
  │  → 3~7개
  ▼
[알림 발송] ──── Slack / Discord Webhook
  ▼
[PostgreSQL 이력 저장]
```

---

## MVP 기능 목록

### 1) 사용자 인증

- 회원가입 / 로그인 (JWT)
- 알림 채널 설정 (Slack/Discord Webhook URL)

### 2) 급등주 스캔 — STEP 1

- Celery Beat 주기 실행
- Alpaca API로 상승률 상위 종목 조회
- 기준: 상승률 +5% 이상 AND 거래대금 일정 이상
- 결과 Redis 캐싱 (TTL 60초)

### 3) 거래량 필터 — STEP 2

- 최근 5일 평균 거래량 대비 비율 계산
- volume_ratio >= 3 → 통과
- 평균 거래량은 Redis에 캐싱 (TTL 1시간)

### 4) 뉴스 필터 — STEP 3

- Finnhub API로 종목별 최근 24시간 뉴스 조회
- 긍정 키워드: contract, earnings, FDA, approval, acquisition, merger, partnership
- 부정 키워드: offering, dilution, SEC, lawsuit
- 뉴스 없음 → "이유 불명" 태그 (제거는 안 함)

### 5) 알림 발송

- 최종 통과 종목 Slack/Discord 발송
- 알림 내용: 종목명 | 현재가 | 상승률 | volume_ratio | 뉴스 요약
- 동일 종목 쿨다운 30분 (Redis TTL)
- 알림 이력 PostgreSQL 저장

### 6) 조회 API

- 최신 스캔 결과 (각 STEP별 통과 종목)
- 알림 발송 이력
- 종목별 뉴스 조회

---

## 핵심 API

| Method | Endpoint               | 설명                              |
| ------ | ---------------------- | --------------------------------- |
| `POST` | `/auth/register`       | 회원가입                          |
| `POST` | `/auth/login`          | 로그인 (JWT 발급)                 |
| `GET`  | `/scan/latest`         | 최신 스캔 결과 (STEP별 통과 종목) |
| `GET`  | `/stock/{symbol}/news` | 종목 뉴스 조회                    |
| `GET`  | `/alerts/history`      | 알림 발송 이력                    |
| `PUT`  | `/settings/webhook`    | Slack/Discord Webhook 설정        |

---

## 기술 스택

| 영역       | 기술                                     |
| ---------- | ---------------------------------------- |
| API 서버   | FastAPI + Pydantic                       |
| DB         | PostgreSQL                               |
| 캐시       | Redis (시세 캐싱 + 평균 거래량 + 쿨다운) |
| 스케줄러   | Celery Beat                              |
| 파이프라인 | Celery Chain (STEP 1 → 2 → 3 → 알림)     |
| 시세 API   | Alpaca Markets API (무료, 프리마켓 지원) |
| 뉴스 API   | Finnhub (무료 60 calls/min)              |
| 알림       | Slack / Discord Webhook (httpx)          |
| 인증       | JWT (python-jose)                        |
| 컨테이너   | Docker + docker-compose                  |

---

## 알고리즘

| 이름         | 설명                                     | 적용   |
| ------------ | ---------------------------------------- | ------ |
| Volume Ratio | 현재 거래량 / 5일 평균 거래량            | STEP 2 |
| 키워드 매칭  | 뉴스 제목+본문에서 긍정/부정 키워드 탐지 | STEP 3 |

---

## DB 스키마

```
users
├── id (PK)
├── email
├── password_hash
├── slack_webhook_url
├── discord_webhook_url
└── created_at

scan_results
├── id (PK)
├── scanned_at
├── step_number (1~3)
├── symbols (JSONB)         -- 통과 종목 리스트 + 상세 데이터
└── created_at

alerts_history
├── id (PK)
├── user_id (FK)
├── symbol
├── price
├── change_pct
├── volume_ratio
├── news_summary
├── channel ('slack' / 'discord')
└── sent_at
```

**Redis 키:**

```
price:{symbol}         -- 현재가 (TTL 30s)
volume_avg:{symbol}    -- 5일 평균 거래량 (TTL 1h)
scan:latest            -- 최신 스캔 결과 (TTL 60s)
cooldown:{symbol}      -- 알림 쿨다운 (TTL 30min)
```

---

## 주차별 로드맵 (MVP)

| 주차 | 목표                                                                                 | 난이도 |
| ---- | ------------------------------------------------------------------------------------ | ------ |
| 1주  | FastAPI 셋업 + JWT 인증 + 조회 API 뼈대 + Docker 기본                                | ⭐⭐   |
| 2주  | Alpaca 연동 + STEP 1(급등주 스캔) + STEP 2(거래량 필터) + Redis 캐싱 + Celery Beat   | ⭐⭐   |
| 3주  | Finnhub 연동 + STEP 3(뉴스 필터) + Celery Chain 파이프라인 연결 + Slack/Discord 알림 | ⭐⭐⭐ |
| 4주  | 쿨다운 로직 + 이력 저장 + docker-compose 완성 + README                               | ⭐⭐   |

---

## 2차 확장 (MVP 이후)

| 기능                   | 설명                                                  |
| ---------------------- | ----------------------------------------------------- |
| STEP 4: 차트 구조 분석 | VWAP 계산, 위꼬리 비율, 고점 돌파 시도 감지           |
| STEP 5: 눌림 vs 폭락   | 고점 대비 하락률 기반 판별 (-3~10% 정상 / -20%↑ 제거) |
| STEP 6: 리스크 체크    | 오퍼링/증자 뉴스 재확인, float 체크                   |
| 종합 스코어링          | 각 STEP 결과에 가중치 → 0~100 스코어                  |

---

## 이 프로젝트에서 얻는 것

> "외부 API 데이터를 수집하고, 다단계 필터 파이프라인으로 의미 있는 시그널만 추출하는 비동기 시스템을 설계했습니다."

- FastAPI + Pydantic으로 API 서버 구성
- Celery Beat + Chain으로 주기적 다단계 파이프라인 구현
- Redis를 캐시 + 쿨다운 제어 용도로 활용
- 외부 API 2개(시세 + 뉴스) 조합하여 데이터 파이프라인 구성
- docker-compose 멀티 컨테이너 운영
