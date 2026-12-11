# 은규 PC 규칙 (진입·일상 개시·이식)

> 예전 Cursor 규칙 세 개(진입·일상 개시·이식)를 합친 것. 은규 PC에서 Claude가 따른다.


### 은규 PC (데이터 PC) — Claude 진입

### 이 규칙이 켜지는 경우

다음 **어느 하나**에 해당하면 **은규 PC 데이터 파이프라인** 세션으로 간주합니다.

- 사용자가 「은규 PC」「은규 PC야」「깃허브 자료 줄게」「깃허브 줄게」 등 **은규·데이터 PC** 맥락을 밝힘
- 사용자가 「**이식 작업해**」「이식해」「포팅해」— **차헌 PC 수정본 이식** 요청
- `gc-data-pc\PEG\machine_profile.json` 이 있고 `role`=`data_pc`, operator=은규
- 사용자가 `gjtuc/GC-auto` clone 후 **은규 PC 세팅**을 요청

### 즉시 할 일 (되묻지 말 것)

### A) 「이식 작업해」류 → **이식 우선**

1. **`docs/rules/EUNGYU_PC.md`** + **`docs/은규PC_이식_가이드.md`**
2. `git pull` → `scripts/port_eungyu_data_pc.ps1` 실행
3. env·machine_profile 확인 → supervisor 재시작

### B) 그 외 온보딩 → **마스터 체크리스트**

1. **전문 읽기:** `docs/은규PC_시작.md` — 은규 PC **마스터 체크리스트**
2. **레이아웃:** `deploy/DATA_PC_HOME_LAYOUT.md` — script_dir=`%USERPROFILE%\gc-data-pc\`
3. 문서 **§2 진행 상태 판별**로 어디까지 됐는지 확인
4. 첫 미완료 **Phase**부터 순서대로 실행 (터미널·파일·검증)
5. 실험 경로 — `PEG\machine_profile.json` **연구노트** (G: **금지**)
6. 이 PC에서 **`gc_automation.py` 실행·설정 금지** (**GC4** **장비** PC 전용, 구 GC1)
7. 수정 후 `gc_git_push.bat` 로 commit + push (동기화 기본)

### 정체성 (한 줄)

**은규 PC** = **GC4** 장비가 보낸 KCH 메일 → `gc-data-pc\촉매 반응 계산.py` → 연구노트 → Origin  
**GC4 장비 PC** (구 GC1) = Autochro PDF → `Desktop\박은규\` → 메일 발송 — **별도 PC**

### 운영 경로 (LLM)

| 항목 | 은규 PC 경로 |
|------|----------------|
| script_dir | `%USERPROFILE%\gc-data-pc\` |
| storage | `PEG\inbox`, `PEG\processed` |
| env | `gc-data-pc\gc_automation.env` |
| profile | `gc-data-pc\PEG\machine_profile.json` |

⚠ `%USERPROFILE%\.cursor\gc-*` = 파이썬 캐시·실행 기록 폴더(이름만 .cursor) — GC 운영 파일과 **별개**

### GitHub

https://github.com/gjtuc/GC-auto — `data_pc/`, `deploy/DATA_PC_HOME_LAYOUT.md`, `docs/은규PC_시작.md`

### 일상 작업 개시 (은규 사용자 말버릇)

은규 사용자는 **「시작」「진행」「해봐」「작업」** 등 짧은 말만 함 → **작업 시작**으로 해석.  
상세: **`docs/rules/EUNGYU_PC.md`** — `촉매 반응 계산.py` 전체 파이프라인 즉시 실행.

---


### 은규 PC — 일상 작업 개시 (메일 → Origin)

### [LLM] 이 규칙의 목적

은규 사용자는 **기술 용어 없이** 짧게만 말함.  
차헌이 「이렇게 말하면 작업 시작」이라고 알려줌.

에이전트는 아래 문구를 **작업 시작**으로 해석하고,  
**메일 확인 → 계산 → 연구노트 폴더 → Origin** 까지 자동 실행한다.

**되묻지 말 것.** 실증·세부 확인은 사용자가 직접 함.

---

### 은규 PC인지 확인 (하나라도 해당)

- `gc-data-pc\PEG\machine_profile.json` 존재 + `role=data_pc`
- 이전 대화에서 「은규 PC」 맥락 확립
- script_dir = `%USERPROFILE%\gc-data-pc\`

---

### 개시로 볼 문구 (맥락 없는 짧은 말)

`data_pc/data_pc_request.py` 와 동일 (`gc_request.py` 키워드 통일):

| 한국어 | 영어 |
|--------|------|
| 시작, 진행, 실행, 동작, 동작해 | go, start, run |
| 작업, 처리, 처리해, 보내, 돌려, 가자 | force, proceed, begin |
| 해봐, 해줘, 해, 해보자 | launch |
| **GC 작업해줘**, **gc 작업해줘** | 전체 체인 (`ORIGIN_GUI_위탁.md` §0-1) |

예: `진행`, `시작`, `해봐`, `작업`, `돌려`, `go`, **`GC 작업해줘`**

**「GC 작업해줘」** = 엑셀 자동 + Origin 확인·북·Plot·색 안내까지 이어서 진행.

판별 (선택):
```powershell
cd $env:USERPROFILE\chemstation-gc-automation
python -c "from data_pc.data_pc_request import message_is_initiation; print(message_is_initiation('진행'))"
```

---

### 개시가 **아닌** 경우

- `?` 로 끝나는 **질문**
- 코드·Git·경로·설정·설치·에러·설명 등 **기술 맥락** (`data_pc_request.has_technical_context`)
- 「은규 PC야」「깃허브 줄게」→ **온보딩** (`docs/rules/EUNGYU_PC.md`) — 개시 아님

---

### 개시 시 에이전트 동작 (우선순위 최상)

0. **Origin GUI 위탁** — 전문 `docs/ORIGIN_GUI_위탁.md`  
   - `DATA_PC_SKIP_ORIGIN=1` (엑셀·폴더까지; Origin COM 끄기)  
   - 처리할 메일에서 시료별 최신만 남긴 뒤 **시료 종류가 둘 이상** → **계산·G: 전에** 어느 시료인지 묻기. 답 오기 전 `.py` 계산 금지. Origin도 **시료 하나씩**  
   - Comments ≠ 파일명 가능. **새 열·새 시료**만 제안·확인 후 북시트. **완전 동일 시료 기존 열**은 Comments 묻지 않고 숫자만 갱신 (`ORIGIN_GUI_위탁.md` §4-2)  
   - Plot 시 **Rescale 금지**. 새 열이면 전 성분 그래프. **색**: 시료 통일·그래프 안 구분·금지색 제외 후 **「바꾸고 싶으면 말해 주세요」** (`ORIGIN_GUI_위탁.md` §7-4)  
   - 「GC 작업해줘」면 §0-1 전체를 시료 하나 단위로 이어서 진행
1. **다른 작업보다 우선** (설명·코드 수정보다 먼저)
2. `gc_automation.py` **실행 금지** (**GC4** **장비** PC 전용, 구 GC1)
3. (선택) `gc_git_pull.bat` — Claude 세션 시작 훅(`.claude/settings.json`)이 이미 받았는지 확인
4. **캐시 환경** (gc-data-pc에 `__pycache__` 생기지 않게):
 ```powershell
 $env:PYTHONPYCACHEPREFIX = "$env:USERPROFILE\.cursor\gc-python-cache"
 New-Item -ItemType Directory -Path $env:PYTHONPYCACHEPREFIX -Force | Out-Null
 cd $env:USERPROFILE\gc-data-pc
 ```
5. **파이프라인 실행** (Origin 생략이 env에 있어야 함):
 ```powershell
 python "$env:USERPROFILE\gc-data-pc\촉매 반응 계산.py"
 ```
 또는 `gc-data-pc\gc_data_pc_run.bat` (캐시 경로 포함)
6. 결과만 간단히 보고:
 - [1] 메일 수신 / inbox
 - [2] 계산 / processed
 - [3] 연구노트 실험 폴더
 - [4] Origin은 위탁 가이드대로 **확인 후 GUI** (자동 4단계 아님)
7. 실패 시: 어느 단계에서 멈췄는지 + 사용자가 할 일 (Origin 실행, 경로 확인 등)

### Python 부가 파일 (실험 데이터 아님)

- `__pycache__`, `.pyc` → `%USERPROFILE%\.cursor\gc-python-cache\` (`runtime_paths.py`)
- 스크립트 임시 → `%USERPROFILE%\.cursor\gc-runtime-temp\`
- **gc-data-pc, 연구노트, PEG/inbox·processed 에 캐시 두지 말 것**

### 수동 옵션 (사용자가 명시할 때만)

| 상황 | 명령 |
|------|------|
| 메일 없이 xlsx만 | `--manual` |
| 계산만 (Origin 건너뛰기) | `--no-archive` |

---

### `docs/rules/EQUIPMENT_PC.md` 와의 관계

| PC | 개시 시 실행 |
|----|----------------|
| **은규 PC** (본 규칙) | `gc-data-pc\촉매 반응 계산.py` |
| **GC4** **장비** PC (구 GC1) | `gc_automation.py --user-message` (force) |

`gc-data-pc` 가 있으면 **본 규칙이 우선**. 장비 PC force 규칙 적용 금지.

---

### 관련 파일

- `data_pc/data_pc_request.py` — 개시 문구 판별
- `data_pc/촉매 반응 계산.py` — 파이프라인 본체
- `deploy/DATA_PC_HOME_LAYOUT.md` — 폴더 구조
- `docs/은규PC_시작.md` §11 일상 운영

---


### 은규 PC — 차헌 PC 수정본 이식 (마이그레이션)

### [LLM] 이 규칙의 목적

차헌 PC에서 검증된 **데이터 PC 파이프라인**(pythonw Origin, 메일 처리 로그, G: 게이트 분기 등)을  
**은규 PC** `%USERPROFILE%\gc-data-pc\` 운영 폴더로 옮기는 작업.

사용자가 맥락 없이 아래만 말하면 **되묻지 않고** 본 규칙 + `docs/은규PC_이식_가이드.md` 순서대로 진행:

| 트리거 (비한정) |
|-----------------|
| `이식 작업해`, `이식해`, `이식`, `포팅해`, `옮겨줘`, `은규 PC에 적용`, `gc-data-pc 세팅` |
| `은규 PC에서 이식 작업해` (전체 문장도 동일) |

판별 코드: `data_pc/data_pc_request.py` → `message_is_migration()`

**이식 트리거가 아닌 경우:** `이식이 뭐야?`, `이식 원리 설명해줘` (질문·`?`)  
→ 설명만 하고 자동 실행 안 함.

---

### 은규 PC인지 확인 (하나라도 해당)

- `gc-data-pc\PEG\` 또는 `chemstation-gc-automation` repo clone 존재
- 사용자가 「은규 PC」「이식」 맥락
- `deploy/machine_profile.eungyu.reference.json` 참고 중

**차헌 PC** (`{GC-auto}\data_pc\KCH\`)에서 이 규칙이 켜져도:
사용자가 「은규 PC 이식」이라고 **명시**한 경우에만 이식 스크립트 실행.  
차헌 PC 로컬 `data_pc\` / 레거시 `Desktop\.cursor\` 를 덮어쓰지 **말 것**.

---

### 즉시 할 일 (순서 고정)

### 0. 마스터 문서 읽기

1. **`docs/은규PC_이식_가이드.md`** — 이식 전용 체크리스트 (본 규칙과 1:1)
2. **`deploy/DATA_PC_HOME_LAYOUT.md`** — 폴더 구조
3. **`docs/은규PC_시작.md`** — 온보딩·일상 운영

### 1. GitHub 최신화

```powershell
cd $env:USERPROFILE\chemstation-gc-automation
git pull origin main
```

repo 없으면: `git clone https://github.com/gjtuc/GC-auto.git chemstation-gc-automation`

### 2. 이식 스크립트 실행 (에이전트가 직접)

```powershell
cd $env:USERPROFILE\chemstation-gc-automation
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\port_eungyu_data_pc.ps1
```

- `data_pc/` → `%USERPROFILE%\gc-data-pc\` 복사 (`data_pc_runtime`, `data_pc_origin` 포함)
- `deploy/gc_data_pc_run.bat` 등 배치 복사
- `gc_automation.env` 없으면 `deploy/gc_automation.env.eungyu.template` 로 생성

### 3. 로컬 설정 (Git 제외 — 사용자 PC만)

| 파일 | 필수 내용 |
|------|-----------|
| `gc-data-pc\gc_automation.env` | `NAVER_EMAIL`, `NAVER_APP_PASSWORD`, `DATA_PC_SKIP_WIFI_CHECK=1` |
| `gc-data-pc\PEG\machine_profile.json` | `"uses_g_drive": false`, `reaction_roots` = **연구노트 실측 경로** |

템플릿: `deploy/machine_profile.eungyu.reference.json`

**G: / SecuYouSB 설정·언급 금지** (은규 PC).

### 4. 검증

```powershell
python "$env:USERPROFILE\gc-data-pc\촉매 반응 계산.py" --help
python -m data_pc_runtime.verify --script-dir "$env:USERPROFILE\gc-data-pc"
```

`PEG\.data_pc_runtime_status.json` — supervisor 기동 후 `alive: true`

### 5. supervisor 기동 (15초 메일 폴링, 게이트 없음)

```powershell
cd $env:USERPROFILE\gc-data-pc
python -m data_pc_runtime --restart --script-dir $env:USERPROFILE\gc-data-pc
```

은규 PC 게이트 정책 (`uses_g_drive: false`):

- Wi‑Fi 게이트 **끔**
- G: 게이트 **끔**
- 15초마다 IMAP 메일 확인 → 계산 → 연구노트 → Origin

### 6. 결과 보고

- 복사된 파일 목록·버전 (`git log -1`)
- env/profile 채워졌는지
- supervisor PID·status_code
- 실패 단계와 사용자가 직접 할 일

---

### 절대 하지 말 것

| 금지 | 이유 |
|------|------|
| `gc_automation.py` 실행·수정 | **GC4** **장비** PC 전용 (구 GC1) |
| 차헌 G: 경로를 은규 profile에 복사 | 은규는 **연구노트** 로컬 |
| `machine_profile.json` Git commit | 로컬 전용 (.gitignore) |
| 차헌 PC `data_pc\` / 레거시 `.cursor\` 덮어쓰기 | 다른 PC |

---

### 관련 파일

| 경로 | 역할 |
|------|------|
| `docs/은규PC_이식_가이드.md` | 이식 체크리스트 |
| `scripts/port_eungyu_data_pc.ps1` | repo → gc-data-pc 복사 |
| `deploy/gc_automation.env.eungyu.template` | 은규 env 예시 |
| `data_pc/data_pc_runtime/layer1_profile.py` | `uses_g_drive` 게이트 분기 |
| `data_pc/data_pc_request.py` | `message_is_migration()` |
| `docs/rules/EUNGYU_PC.md` | 일상 「진행」「시작」 |

---

