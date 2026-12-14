# GC-auto (chemstation-gc-automation)

> **통합 GitHub:** https://github.com/gjtuc/GC-auto  
> GC4(구 GC1)·GC2·GC3 **장비 PC 코드** + **데이터 PC 계산** + 문서를 **한 repo**에 모읍니다.

---

## 차헌 PC — Claude로 작업

차헌 PC는 Cursor 대신 Claude(Claude Code)로 작업합니다. 진입점은 [`CLAUDE.md`](CLAUDE.md) — 「GC 작업해줘」 흐름·파일 위치·Origin 규칙 요약. 마스터 규칙은 [`docs/ORIGIN_GUI_위탁.md`](docs/ORIGIN_GUI_위탁.md).

---

## 은규 PC — 처음 오셨나요?

**「안녕, 너는 은규 PC야. 깃허브 자료 줄게」** 만 말해도 Claude가 진행할 수 있도록:

| 문서 | 용도 |
|------|------|
| **[`docs/은규PC_시작.md`](docs/은규PC_시작.md)** | **은규 PC 마스터 체크리스트 (필독)** |
| [`docs/rules/EUNGYU_PC.md`](docs/rules/EUNGYU_PC.md) | 은규 PC 규칙 (진입·개시·이식) |

clone → `docs/은규PC_시작.md` Phase 1부터 순서대로.

---

## 차완 PC — 처음 오셨나요?

**「차완 PC야」「GC 작업해줘」** → [`docs/차완PC_시작.md`](docs/차완PC_시작.md) · [`scripts/run_gc_chawan.py`](scripts/run_gc_chawan.py)

---

## 전체 그림

```
GitHub GC-auto (클라우드 — 모든 코드·문서)
        │
        ├── GC4 장비 PC (은규, 구 GC1)  gc_automation.py — Autochro→PDF→메일
        ├── GC2/GC3 장비 PC (차헌·차완) gc_automation.py — ChemStation→메일
        ├── 은규 PC                data_pc/촉매 반응 계산.py — 메일→연구노트→Origin
        ├── 차헌 PC                data_pc/촉매 반응 계산.py — 메일→G:→Origin
        └── 차완 PC                scripts/run_gc_chawan.py — Downloads→kier→Origin
```

| PC | `machine_profile` / env | 실행 | 비고 |
|----|-------------------------|------|------|
| **GC4** 장비 PC (구 GC1) | `Desktop\박은규\gc_automation.env` | repo `gc_automation.py --watch` | **Autochro→PDF** (ChemStation 아님) |
| GC2/GC3 장비 PC | KCH 폴더의 `gc_automation.env` (GC2: `C:\Users\Public\Documents\ChemStation\1\KCH`, 환경변수 `EXCEL_OUTPUT_DIR` / GC3: `Desktop\KCH`) | repo `gc_automation.py --watch` | ChemStation acam / Chem32 Report |
| 은규 PC | `gc-data-pc\` 또는 `Desktop\.cursor\` | `data_pc/촉매 반응 계산.py` | IMAP **수신** (장비 env 와 별개) |
| 차헌 PC | `D:\GC-auto\data_pc\gc_automation.env` | `data_pc/촉매 반응 계산.py` | 동일 |
| **차완 PC** | `gc-data-pc-chawan\` (메일 없음) | `scripts/run_gc_chawan.py` | Downloads xlsx |

**비밀번호·machine_profile.json 실본은 Git에 없음** — 템플릿만 repo.  
**PC 명칭:** [`docs/PC_NAMING.md`](docs/PC_NAMING.md) — GC4=자리 이동(이름만), 앞으로의 GC1=새 장비용.

---

## PC 간 Git 필수 규칙

**어느 PC든 GitHub에 최신본을 올린 뒤, 다른 PC는 반드시 `pull` 받고 나서 수정·`push` 하세요.**

**자동 파이프라인:** [`docs/GIT_AUTO_SYNC.md`](docs/GIT_AUTO_SYNC.md) — Claude 세션 시작=pull · 수정 후 `gc_git_push.bat`

```powershell
.\gc_git_begin.bat     # 작업 시작 (pull + 현황) — 권장
.\gc_git_pull.bat      # pull 만
# ... 수정 ...
.\gc_git_push.bat      # 수정 후 push
.\gc_git_status.bat    # 다른 PC도 [OK] latest 인지 확인
```

- 현황: [`deploy/SYNC_STATUS.md`](deploy/SYNC_STATUS.md) — `[WARN] need pull` 이면 **push 금지**, pull 먼저  
- 상세: [`docs/SYNC_TRACKING.md`](docs/SYNC_TRACKING.md)  
- **E2E 테스트:** [`deploy/STEP8_e2e.md`](deploy/STEP8_e2e.md)

---

## repo 구조

| 경로 | 내용 |
|------|------|
| `gc_*.py`, `gc_automation.py` | GC1/2/3 **장비 PC** 통합 CLI |
| `data_pc/` | **은규 PC / 차헌 PC** — 촉매 반응 계산, KCH inbox/processed |
| `deploy/` | env 템플릿, PC별 핸드오프, Step 가이드 |
| `docs/` | 인수인계 설명 (차헌→은규) |
| `.claude/settings.json` | Claude **세션 시작=pull** · 수정 후 `gc_git_push.bat` (`docs/GIT_AUTO_SYNC.md`) |

---

## 설정 진행 (Step)

| Step | 내용 | 문서 |
|------|------|------|
| 1 | GitHub 연동 | ✅ 완료 |
| 2 | PC 식별 `machine_profile` | [`deploy/STEP2_machine_profile.md`](deploy/STEP2_machine_profile.md) |
| 3 | 데이터 PC `data_pc/` | [`deploy/STEP3_data_pc.md`](deploy/STEP3_data_pc.md) |
| 4 | 인수인계·README | [`docs/00_인수인계_설명.md`](docs/00_인수인계_설명.md) |

---

## GC1 장비 PC (은규) — 매일

```powershell
cd C:\Users\User\chemstation-gc-automation
git pull
python gc_automation.py --show-profile   # gc1, iPhone
```

- env: `Desktop\박은규\gc_automation.env` (덮어쓰지 않음)
- PC ID: `Desktop\박은규\machine_profile.json` (로컬)

---

## GC2/GC3 장비 PC (차헌) — 수정 후

```powershell
git pull
# ... 수정 ...
git add .
git commit -m "변경 요약"
git push
```

---

## 자동 GitHub 업로드

- Agent 작업 **종료 시** → auto commit + push + **PC 동기화 기록**
- **`deploy/SYNC_STATUS.md`** — 어느 PC가 pull/push 했는지 표
- 작업 시작: **`gc_git_pull.bat`** | 현황: **`gc_git_status.bat`**
- 상세: [`docs/SYNC_TRACKING.md`](docs/SYNC_TRACKING.md)

---

## 문서

| 파일 | 용도 |
|------|------|
| **`docs/GIT_AUTO_SYNC.md`** | **GitHub 자동 동기화 (모든 PC)** |
| **`docs/PC_NAMING.md`** | **PC 명칭 규칙 (은규 PC / 차헌 PC / 장비 PC)** |
| **`docs/은규PC_시작.md`** | **은규 PC 온보딩 (마스터 체크리스트)** |
| **`docs/DATA_PC_PATHS.md`** | **연구원별 G:·실험 폴더 경로 (은규 PC 필독)** |
| **`docs/CODEBASE_GUIDE.md`** | **다른 PC에서 처음 읽을 때 (PC·파일·Git)** |
| `gc_architecture.py` | 장비 PC 코드 맵 (실행 없음) |
| `deploy/GC1_핸드오프.md` | GC1 통합 체크리스트 |
| `docs/00_인수인계_설명.md` | 2-PC 파이프라인 전체 설명 |
| `docs/GC1_장비PC_README.md` | GC1 장비 PC — Autochro PDF (ChemStation 아님) |

---

## GC1 vs GC2/GC3 (장비)

| | GC1 | GC2 | GC3 |
|---|-----|-----|-----|
| 데이터 | Autochro PDF | ChemStation acam | Chem32 Report |
| 모듈 | `gc_autochro`, `gc_gc1` | `gc_chemstation` | `gc_chem32` |
| 분기 | `gc_profiles.py` + env | 동일 | `GC_INSTANCE=gc3` |
