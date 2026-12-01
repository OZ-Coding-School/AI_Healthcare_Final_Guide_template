# AI Healthcare Project Template

건강 정보 관리 서비스를 만들기 위한 프로젝트 템플릿입니다. 저장소는 React 프론트엔드, FastAPI 백엔드, AI 데이터 처리용 Python 모듈로 구성되어 있습니다.

이 브랜치에는 프로필·월간 설문·혈당 기록·연간 건강검진 등 기본 API와 화면 템플릿이 있습니다. **AI 모델 학습과 실제 위험도 추론 API, LLM 챌린지 추천까지 완성된 상태는 아닙니다.** 화면이나 Worker의 현재 제공 범위는 아래 [예시 화면과 구현 범위](#현재-제공-범위와-예시-화면)를 확인하세요.

---

## 기술 스택

- **Backend:** Python 3.13 이상, `uv`, FastAPI, Pydantic, Tortoise ORM, Aerich
- **Database:** PostgreSQL 17
- **Cache·메시지 시스템:** Redis
- **Frontend:** React, TypeScript, Vite, npm
- **실행 환경:** Docker Compose, Nginx
- **품질 검사:** Backend·AI의 Ruff, Backend의 Pytest, Frontend의 ESLint·Prettier

---

## 프로젝트 구조

```text
.
├── apps/
│   ├── ai/                         # 데이터 로딩·KNHANES 전처리 보조 코드와 Worker 진입점
│   │   ├── core/
│   │   ├── schemas/
│   │   ├── tasks/
│   │   ├── data/                   # 직접 준비하는 데이터; Git에 포함되지 않음
│   │   ├── main.py                 # 현재는 예시 Worker 진입점
│   │   ├── pyproject.toml
│   │   └── uv.lock
│   ├── backend/                    # FastAPI 애플리케이션
│   │   ├── app/
│   │   │   ├── apis/v1/            # API 라우터
│   │   │   ├── core/               # 설정, DB·Redis 연결, 예외 처리
│   │   │   ├── dependencies/
│   │   │   ├── models/             # Tortoise ORM 모델
│   │   │   ├── repositories/
│   │   │   ├── schemas/            # Pydantic 요청·응답 스키마
│   │   │   └── services/
│   │   ├── migrations/             # Aerich 데이터베이스 마이그레이션
│   │   ├── templates/              # 이메일 템플릿
│   │   ├── tests/
│   │   ├── main.py
│   │   ├── pyproject.toml
│   │   └── uv.lock
│   └── frontend/                   # React + TypeScript + Vite
│       ├── src/pages/
│       ├── src/shared/api/
│       ├── src/shared/components/
│       ├── package.json
│       └── package-lock.json
├── docs/api_spec/                  # 기본 API 명세
├── envs/                           # 로컬·배포 환경변수 예시
├── infra/nginx/                    # 로컬 Nginx 설정과 Dockerfile
├── scripts/ci/                     # Bash 기반 품질 검사 스크립트
├── docker-compose.yml              # 로컬 개발용 PostgreSQL·Redis·Backend·Worker·Nginx
└── docker-compose.prod.yml         # 배포 참고 파일; 현재 브랜치에서는 사용 전 별도 점검 필요
```

Python 프로젝트 설정은 저장소 루트가 아니라 `apps/backend`와 `apps/ai`에 각각 있습니다. 루트에서 `uv sync`를 실행하지 말고 각 앱 디렉터리에서 실행합니다.

---

## 사전 준비

- **Git**: 저장소 내려받기
- **Python 3.13 이상**
- **uv**: [공식 설치 안내](https://docs.astral.sh/uv/getting-started/installation/)
- **Node.js와 npm**: CI에서 사용하는 Node.js 22 권장
- **Docker Desktop과 Docker Compose**: 전체 Backend 개발 환경 실행

---

## 설치 및 로컬 환경 설정

모든 명령은 저장소 루트에서 시작합니다.

### 1. Backend와 AI Python 의존성 설치

`--frozen`은 각 `uv.lock`에 기록된 패키지 버전을 사용합니다.

```powershell
Set-Location "apps/backend"
uv sync --frozen

Set-Location "../ai"
uv sync --frozen

Set-Location "../.."
```

macOS·Linux에서도 각 앱 디렉터리에서 `uv sync --frozen`을 실행하면 됩니다.

### 2. Frontend 의존성 설치

```powershell
Set-Location "apps/frontend"
npm.cmd ci
Set-Location "../.."
```

macOS·Linux 또는 Windows 명령 프롬프트에서는 `npm ci`를 사용합니다. Windows PowerShell에서 `npm` 스크립트 실행이 정책에 막히면 `npm.cmd`로 실행할 수 있습니다.

### 3. 환경 파일 만들기

Docker Compose와 Vite는 저장소 루트의 `.env`를 읽습니다. 아래 복사는 처음 한 번만 하세요. 이미 `.env`가 있다면 덮어쓰지 말고 기존 설정을 사용합니다.

**Windows PowerShell**

```powershell
Copy-Item "envs/example.local.env" "envs/.local.env"
Copy-Item "envs/.local.env" ".env"
```

PowerShell에서 두 번째 파일은 심볼릭 링크가 아니라 복사본입니다. 로컬에서 실제로 읽는 파일은 루트의 `.env`이므로 설정을 바꿀 때는 `.env`를 수정하세요.

**macOS·Linux**

```bash
cp envs/example.local.env envs/.local.env
ln -s envs/.local.env .env
```

### 4. 로컬 환경변수 확인

루트 `.env`에서 다음 항목을 확인합니다.

| 변수 | 설정 기준 |
|---|---|
| `DB_USER`, `DB_PASSWORD`, `DB_NAME` | 로컬 PostgreSQL 접속 계정입니다. 예시 파일 값을 그대로 쓰거나 원하는 값으로 바꿉니다. PostgreSQL 데이터 볼륨을 이미 만든 뒤 계정 정보를 바꾸면 기존 데이터베이스 계정은 자동 변경되지 않습니다. |
| `DB_PORT`, `DB_EXPOSE_PORT` | 컨테이너 내부 DB 포트는 `5432`, 호스트에서 접속할 포트는 `DB_EXPOSE_PORT`입니다. 기본 포트가 다른 프로그램에 사용 중이면 호스트 노출 포트를 바꿉니다. |
| `DB_HOST`, `REDIS_HOST` | 로컬에서 Backend를 직접 실행할 때는 `localhost`를 사용합니다. Docker Compose는 컨테이너 내부 연결 주소를 서비스 이름(`postgres`, `redis`)으로 지정합니다. |
| `REDIS_PASSWORD` | 로컬 Redis 컨테이너의 비밀번호입니다. Compose가 이 값으로 Redis를 실행하고 Backend·Worker 연결 주소를 설정합니다. |
| `SECRET_KEY` | 로컬 개발용 값은 예시입니다. 개인 환경에서 사용할 값으로 바꾸고 실제 비밀값을 Git에 올리지 않습니다. |
| `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM` | 회원가입 이메일 인증을 실제로 테스트할 때 본인의 SMTP 계정 정보로 바꿉니다. 예시값으로는 메일이 발송되지 않습니다. |
| `CORS_ALLOW_ORIGINS` | 프론트엔드 주소 목록입니다. 기본값에는 `http://localhost:5173`이 포함되어 있습니다. |
| `VITE_BACKEND_URL` | 기본값 `http://localhost`는 Nginx를 거쳐 Backend로 요청합니다. Nginx 없이 FastAPI에 직접 요청할 때는 `http://localhost:8000`을 사용합니다. |
| `DOCKER_USER`, `DOCKER_REPOSITORY`, `APP_VERSION`, `AI_WORKER_VERSION` | Compose 이미지 이름과 태그를 구성합니다. 로컬에서 이미지를 빌드하는 것만으로 Docker Hub에 업로드되지는 않습니다. |

---

## 로컬 서비스 실행

Docker Desktop이 실행 중이고 Engine이 준비된 상태에서 저장소 루트에서 실행합니다.

```powershell
Set-Location "C:\path\to\AI_Healthcare_Final_Guide_template"
docker compose up --build -d
docker compose ps -a
```

실제 프로젝트 폴더 경로에 맞게 `Set-Location` 경로를 바꾸세요. `docker compose up --build -d`는 PostgreSQL, Redis, FastAPI, AI Worker, Nginx 이미지를 빌드하고 컨테이너를 백그라운드에서 시작합니다. Backend 컨테이너는 먼저 Aerich 마이그레이션을 적용한 뒤 FastAPI를 실행합니다.

상태와 로그 확인:

```powershell
docker compose ps -a
docker compose logs --tail 100 fastapi
docker compose logs --tail 100 postgres redis
```

컨테이너를 중지할 때는 저장소 루트에서 실행합니다.

```powershell
docker compose down
```

이 명령은 PostgreSQL 데이터 볼륨을 삭제하지 않습니다.

### 접속 주소

- **Swagger UI (Nginx 경유):** [http://localhost/api/docs](http://localhost/api/docs)
- **Swagger UI (FastAPI 직접 접속):** [http://localhost:8000/api/docs](http://localhost:8000/api/docs)
- **Frontend 개발 서버:** [http://localhost:5173](http://localhost:5173)

Nginx는 `/api/` 요청을 FastAPI의 8000 포트로 전달합니다. 현재 Nginx 설정은 정적 Frontend 페이지를 제공하지 않으므로 Frontend는 아래 절차처럼 별도로 실행합니다.

---

## Frontend 실행

Backend 서비스가 실행 중인 상태에서 새 터미널을 열고:

```powershell
Set-Location "C:\path\to\AI_Healthcare_Final_Guide_template\apps\frontend"
npm.cmd run dev
```

실제 프로젝트 경로에 맞게 경로를 바꾸세요. macOS·Linux에서는 `npm run dev`를 사용합니다. 루트 `.env`의 `VITE_BACKEND_URL` 기본값은 Nginx 주소인 `http://localhost`입니다. 환경변수를 수정했다면 Vite 개발 서버를 다시 시작합니다.

---

## API 및 테스트

Swagger UI에서 현재 Backend API의 요청·응답을 확인할 수 있습니다. 기본 API 라우터는 다음 영역을 제공합니다.

- 인증: `/api/v1/auth`
- 사용자 정보: `/api/v1/users`
- 건강 프로필: `/api/v1/health-profiles`
- 월간 건강 설문: `/api/v1/health-surveys`
- 혈당 기록: `/api/v1/blood-sugar-measurements`
- 연간 건강검진: `/api/v1/annual-health-screenings`

세부 요청·응답 형식은 [`docs/api_spec/`](docs/api_spec/)의 명세를 참고하세요.

### Backend 테스트

Backend 테스트는 로컬 PostgreSQL에 접속합니다. 먼저 PostgreSQL 컨테이너를 실행하고 테스트 프로세스의 `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` 값이 해당 데이터베이스와 일치하는지 확인합니다. CI에서 사용하는 기본 접속값은 `localhost:5432`, 사용자 `postgres`, 데이터베이스 `ai_health`입니다.

테스트는 실제 개발 DB와 분리된 `test` 데이터베이스를 생성해 사용합니다. 테스트 DB를 만들 때 연결할 PostgreSQL 기본 DB는 `postgres`로 지정합니다. Bash 테스트 스크립트는 호스트 접속 주소와 `PGDATABASE=postgres`를 설정합니다. Windows PowerShell에서 직접 실행할 때는 아래처럼 환경변수도 지정합니다.

Docker Compose는 저장소 루트의 `.env`를 읽지만, Backend를 직접 실행하거나 테스트할 때는 현재 작업 폴더인 `apps/backend`의 `.env`를 읽습니다. 로컬 테스트에서 Compose와 같은 DB 계정을 사용하려면 저장소 루트에서 아래 명령으로 환경 파일을 복사합니다. 이미 `apps/backend/.env`가 있다면 덮어쓰지 말고 두 파일의 DB 설정이 같은지 확인하세요. 두 `.env` 파일은 Git에 올리지 않습니다.

```powershell
Copy-Item ".env" "apps/backend/.env"
```

macOS·Linux에서는 `cp .env apps/backend/.env`를 사용합니다. 이후 루트 `.env`의 DB 계정을 바꾸면 `apps/backend/.env`에도 같은 값을 반영해야 합니다.

저장소 루트에서 Bash를 사용할 수 있는 환경(macOS·Linux·Git Bash·WSL)에서는:

```bash
./scripts/ci/run_test.sh
```

Windows PowerShell에서 시간대 데이터 오류가 발생한다면 `apps/backend` 디렉터리에서 `tzdata`를 해당 실행에만 추가해 테스트할 수 있습니다. 이때 DB 접속 환경변수는 먼저 현재 로컬 PostgreSQL 값으로 설정합니다.

```powershell
Set-Location "C:\path\to\AI_Healthcare_Final_Guide_template\apps\backend"
$env:DB_HOST = "127.0.0.1"
$env:PGDATABASE = "postgres"
uv run --with tzdata python -m pytest -x -vv --tb=short
```

### AI와 Frontend 품질 검사

각 Python 앱은 해당 앱 디렉터리에서 실행합니다.

```powershell
Set-Location "apps/ai"
uv run ruff check .
uv run ruff format . --check
Set-Location "../.."
```

현재 `review/main-template-hardening` 브랜치에는 `apps/ai/tests`의 테스트 원본 파일이 포함되어 있지 않습니다. 따라서 AI 모듈은 위 정적 검사만 실행하며, AI 테스트 명령은 제공하지 않습니다.

저장소 루트로 돌아온 뒤 Frontend 검사는 `apps/frontend`에서 실행합니다.

```powershell
Set-Location "apps/frontend"
npm.cmd run typecheck
npm.cmd run lint
npm.cmd exec -- prettier --check "src/**/*.{ts,tsx,css,md}"
npm.cmd run build
Set-Location "../.."
```

저장소의 GitHub Actions는 변경된 앱에 따라 검사합니다. Backend와 AI는 Ruff 검사·포맷 확인을 하고, Backend는 PostgreSQL을 사용하는 Pytest를 실행합니다. Frontend는 TypeScript 검사, ESLint, Prettier, 프로덕션 빌드를 실행합니다.

---

## 현재 제공 범위와 예시 화면

- `apps/ai`에는 SAS7BDAT·CSV·Excel·Parquet 파일을 읽는 `DataLoader`와 KNHANES 전처리 보조 코드가 있습니다. 원시 데이터는 직접 준비해야 하며 `apps/ai/data/`는 Git 추적 대상이 아닙니다. 사용할 조사 연도와 변수는 데이터 및 이용지침에 따라 결정합니다.
- `apps/ai/Dockerfile`의 실행 명령(`CMD`)은 현재 `echo` 예시입니다. 실제 AI 모델을 로드하거나 추론하지 않으므로 `ai-worker`가 종료 후 재시작되는 상태는 완성된 Worker가 동작한다는 뜻이 아닙니다.
- AI 위험도 분석·리포트·챌린지 화면에는 UI 설명을 위한 예시 데이터와 동작이 있습니다. 이 브랜치의 Backend에는 해당 화면을 위한 질병 예측·LLM 추천 API가 없으므로, 화면에 표시되는 예측값이나 챌린지를 실제 분석 결과로 해석하지 마세요.
- 로컬 개발용 설정은 PostgreSQL을 사용하지만, `docker-compose.prod.yml`과 배포 스크립트에는 현재 프로젝트 구조와 맞지 않는 이전 경로·DB 구성이 남아 있습니다. **이 브랜치의 배포 설정은 운영 환경에서 사용하기 전에 별도 수정과 검증이 필요합니다.**

이 템플릿은 기본 API와 화면 구조를 바탕으로 프로젝트별 기능을 추가할 수 있도록 제공됩니다. 데이터셋, 모델, 서비스 요구사항에 맞는 학습·추론·LLM 기능은 별도로 구현해야 합니다.
