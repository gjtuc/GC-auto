# GC-auto — Claude 작업 안내

연구실 GC(가스 크로마토그래피) 자동화 저장소. 장비 PC가 GC 결과를 메일로 보내면, 데이터 PC가 메일을 받아 수율·전환율을 계산하고 엑셀·실험 폴더·Origin까지 정리한다.

- 차헌 님은 Cursor에서 Claude(Claude Code)로 옮겼다. 이 파일이 Claude용 진입점이다.
- **같은 저장소를 동료 PC(은규 PC, 차완 PC, 장비 PC)도 쓴다.** 그 PC들의 Cursor 설정인 `.cursor/` 폴더(규칙·훅)는 지우거나 고치지 않는다.
- 상세 규칙의 원본(마스터)은 [`docs/ORIGIN_GUI_위탁.md`](docs/ORIGIN_GUI_위탁.md)다. 아래 요약과 다르면 마스터를 따르고, 차이를 차헌 님에게 알린다.

## 1. 지금 어느 PC인가 (먼저 판별)

PC 이름 규칙: [`docs/PC_NAMING.md`](docs/PC_NAMING.md)

| PC | 역할 | 실행 | 메모 |
|----|------|------|------|
| **차헌 PC** (`DESKTOP-290TDT4`) | 데이터 PC: 메일 → 계산 → G: → Origin | `data_pc\촉매 반응 계산.py` | 옛 차헌 데이터 PC(`DESKTOP-BFMLJ9J`)는 폐기. 그 디스크가 지금 E:로 붙어 있다 |
| 은규 PC | 데이터 PC (연구노트, G: 안 씀) | `%USERPROFILE%\gc-data-pc\촉매 반응 계산.py` | `.cursor/rules/eungyu-pc-*.mdc` |
| 차완 PC | Downloads xlsx → `Desktop\kier` → Origin | `scripts/run_gc_chawan.py` | `.cursor/rules/chawan-pc-entry.mdc` |
| GC4(구 GC1)·GC2·GC3 장비 PC | GC 결과 → 메일 발송 | `gc_automation.py` | **데이터 PC에서는 `gc_automation.py` 실행 금지** |

판별 근거: `KCH\machine_profile.json`의 `role`·PC 이름, `hostname`. 확실하지 않으면 실행 전에 묻는다.

## 2. 차헌 PC — 파일 위치

- 모든 것을 저장소 안에 둔다: `D:\GC-auto\` (레포 밖에 운영 파일을 흩지 않는다).
  **PC 폴더를 옮기기 전까지는 `D:\.cursor\repos\GC-auto\`가 실제 위치다.** 2026-12-11 기준 `D:\GC-auto\`는 비어 있다.
  작업 전에 어느 쪽에 저장소가 있는지 확인하고, 아래 `D:\GC-auto\` 경로는 그 위치로 바꿔 읽는다.
  옮길 때는 Git 제외 파일(`gc_automation.env`, `KCH\`)도 함께 옮기고 `KCH\machine_profile.json`의 `script_dir`을 새 경로로 고친다.
- 최신 코드를 받을 때는 `gc_git_pull.bat`을 쓴다. 그냥 `git pull`을 하면 `deploy\SYNC_STATUS.md`의 PC 동기화 기록이 갱신되지 않아 「need pull」로 남는다.
- script_dir = `D:\GC-auto\data_pc\` — 그 안의 `KCH\`(inbox·processed), `gc_automation.env`, `KCH\machine_profile.json`은 Git 제외(비밀·로컬).
- 레거시 `D:\.cursor\KCH`, `Desktop\.cursor\...` 복제 폴더를 script_dir로 쓰지 않는다.
- 실험 폴더는 G:(보안 USB) 반응 루트(DRE/DRM/DRME) + 날짜 폴더.
- 상세: [`deploy/DATA_PC_HOME_LAYOUT.md`](deploy/DATA_PC_HOME_LAYOUT.md), [`docs/DATA_PC_PATHS.md`](docs/DATA_PC_PATHS.md)

**다른 저장소가 이 파일을 읽는다:** A-sentence-reading이 `gc_automation.env`의 API 키를 읽는다. `D:\GC-auto\data_pc\`를 먼저 보고, 없으면 옛 위치 `D:\.cursor\repos\GC-auto\data_pc\`를 본다. 이 파일 이름을 바꾸지 않는다.

## 3. 「GC 작업해줘」 — 차헌 PC 전체 흐름

차헌 님이 **「GC 작업해줘」**라고 하면 지금까지 정한 흐름을 처음부터 끝까지 이어서 한다. (차완 PC의 「GC 작업해줘」는 Downloads 흐름으로 별개.)

1. **메일** — 안 읽은 GC 결과 메일만 본다(`촉매 반응 계산.py`가 IMAP `UNSEEN`으로 가져옴).
   - 같은 시료가 여러 통이면 그 시료의 **최신 1건만** 남기고 구버전은 뺀다.
   - 남은 시료가 **둘 이상**이면 계산·G: 전에 목록을 보여 주고 「어느 시료로 할까요?」라고 묻는다. 답을 받기 전에는 계산하지 않는다.
   - **한 번에 한 시료씩** 작업한다.
   - 차헌 님이 폐기했다고 한 실험은 메일을 읽음 처리하고 작업 목록에서 뺀다.
2. **계산·엑셀·G:** (자동, `.py`)
   ```powershell
   cd D:\GC-auto\data_pc
   python "촉매 반응 계산.py" --no-origin --sample-name "<시료 일부>"
   ```
   - `--no-origin` = `DATA_PC_SKIP_ORIGIN=1` (차헌 env에 이미 1). Origin은 COM으로 자동 처리하지 않는다 — COM이 열 절단·행 밀림·축 깨짐·오삭제를 반복했다.
   - 끝의 「메일 다시 확인 Enter/q」 입력 대기는 비대화형에서 exit 1이 날 수 있다(본 작업 실패와 무관할 수 있음).
3. **Origin 파일(opju)** — 메일 기준 가장 최근에 받은 Origin 파일을 찾아 이번 반응 실험 폴더에 복사·저장한 뒤 수정한다. 한 opju 안에 여러 반응을 함께 둔다. 프로젝트 폴더(PE) 트리는 `{반응}-{장비}`(예: `DRME-GC3`, `DRE-GC3`). 레거시 `Folder1`/A 계열은 정리 대상. 상세: [`docs/ORIGIN_PE_FOLDER.md`](docs/ORIGIN_PE_FOLDER.md)
4. **북시트 숫자** — 그래프가 아니라 **북시트에만** 넣는다. 엑셀 열 ↔ 북 Long Name 매핑은 `data_pc/data_pc_origin/o0_mapping.py`(`DEFAULT_ORIGIN_MAPPING`). 같은 PE·같은 Long Name 북이 둘이고 행 수가 같으면 양쪽, 다르면 멈춘다.
5. **Comments(코멘트)와 열**
   - 엑셀 파일명 ≠ Origin Comments일 수 있다(GC 이름 약 40자 제한, 파일명 금지 문자). 파일명을 그대로 복사하지 않는다. 차헌 님이 Comments를 고칠 수 있다.
   - **새 시료 = 새 열**: 기준(마지막) 시료 열의 **바로 오른쪽**. 바로 왼쪽 열의 Comments 문체 + 엑셀 이름으로 Comments를 **제안하고 확인받은 뒤** 넣는다.
   - **파일명에 정보가 빠졌을 때**(`.py`가 「Origin Comments 확인 필요」 — 온도 없음, CVD 조건 불완전 등): Origin 작업을 멈추지 않는다. 빠진 부분은 **바로 왼쪽 열(가장 최근 시료)의 Comments**에서 가져와 채우고, 채운 부분을 표시해 위 Comments 제안 **한 번에 함께** 확인받는다. 왼쪽 열에서도 알 수 없을 때만 그 부분을 묻는다.
   - **최근 작업한 시료와 완전히 같은 시료**(같은 실험일·같은 시료 열이 이미 있고 숫자만 늘어남)면 **묻지 않고** 기존 Comments 그대로 숫자만 갱신한다.
   - 애매할 때(동명 열 둘, 어느 열인지 불명)만 짧게 확인한다.
   - **열 문자(CM/CN/CO…)는 Origin 화면 헤더 또는 LabTalk `wks.colN.name$`/`comment$`로 확인**한다. `originpro` 인덱스를 A=1 식으로 바꿔 추측하지 않는다(한 칸 어긋난 사례 있음).
6. **Plot** (새 열일 때)
   - 해당 시료를 **모든 성분 그래프**(C2H6·CO2·H2·CO·CH4·C2H4 …)에 추가한다.
   - **Rescale on Apply / 자동 Rescale 금지.** 축은 그대로 둔다(보조 코드로 넣을 때도 `ylim`/`xlim` 저장 후 복구, `layer.rescale()` 금지).
   - **색:** 같은 시료는 모든 성분 그래프에서 같은 색. 한 그래프 안의 다른 시료와는 분명히 다른 색. 노랑·형광·매우 낮은 채도·검정·흰색 제외.
   - Plot·색을 적용한 뒤 **매번** 「이 색으로 두었는데, 바꾸고 싶으면 말해 주세요」라고 말한다.
7. **저장** — opju 저장(Ctrl+S).

### 주의
- 셀 값만 지우면(Clear) Plot은 남는다 — 「131행을 120행으로 지웠는데 그래프는 131까지」가 이 경우다. Plot 범위까지 함께 확인한다.
- **열을 지울 때**는 먼저 모든 성분 그래프에서 그 시료 Plot을 빼고, 그다음 **모든 북**에서 그 열을 지운다. 열은 인덱스가 아니라 **열 문자**로 지우고, 지운 뒤 이웃 열 Comments·행 수를 확인한다.
- 실험별 예외 지시(예: 특정 사이클을 빼고 빈칸으로 두기)는 그 실험에만 적용한다. 다음 실험에 일반 규칙으로 옮기지 않는다.

## 4. Origin 화면 작업 (도구 중립)

- 「Origin은 GUI로」 = **Origin 창을 기준으로 확인·조작**한다는 뜻이다. Origin 작업이 끝났다는 판단은 반드시 화면(시트 Comments·열 문자·Object Manager·선 색)으로 검증한다. COM 로그만으로 완료라고 하지 않는다.
- Cursor 시절에는 Cursor의 Computer Use로 화면을 봤다. Claude에서는 이 PC의 화면을 보고 조작할 수 있는 도구(컴퓨터 사용 등)가 있을 때 그것을 쓴다.
- 화면 도구가 없거나 막히면(관리자 권한 실행 등) LabTalk `name$`/`comment$`로 읽고 **차헌 님 화면 확인**을 받는다.
- 화면 도구는 주 모니터만 본다. Origin이 주 모니터에 없으면 창 포커스 후 `Win+Shift+←/→`로 주 모니터로 옮기고 작업한다.

## 5. Git 동기화 (여러 PC 공유)

- 코드·문서 수정 **전**: `gc_git_status.bat`로 최신인지 확인, 뒤처졌으면 `gc_git_pull.bat` 먼저. pull 없이 대량 수정·push 금지(다른 PC 작업 유실).
- 수정 **후**: Cursor에서는 stop 훅이 자동 commit+push 했다. Claude에는 그 훅이 없으므로 작업 끝에 `gc_git_push.bat`로 올린다(원격보다 뒤면 막힘).
- 커밋 금지: `gc_automation.env`, `machine_profile.json`, 비밀번호·메일 계정 정보(`.gitignore` 준수).
- 이 저장소는 **공개(public)** 다. 동료 이름·메일 내용·실험 데이터를 새로 올리지 않는다.
- 상세: [`docs/GIT_AUTO_SYNC.md`](docs/GIT_AUTO_SYNC.md)

## 6. 코드 구조·테스트

- 구조 안내: [`docs/CODEBASE_GUIDE.md`](docs/CODEBASE_GUIDE.md), 데이터 PC: [`data_pc/README.md`](data_pc/README.md)
- 데이터 PC 본체: `data_pc/촉매 반응 계산.py` (`--help`로 옵션 확인), Origin 보조: `data_pc/data_pc_origin/`, 상주 감시: `data_pc/data_pc_runtime/`
- 장비 PC 본체: `gc_automation.py`, GC4 런타임: `gc1_runtime/`
- 테스트: 루트 `test_*.py`, `tests/`, `data_pc/test_*.py` → `python -m pytest <파일>` (Windows 실장비·Origin이 필요한 live 테스트는 이름에 `live`가 들어 있음)
- Python 캐시는 `%USERPROFILE%\.cursor\gc-python-cache`(`PYTHONPYCACHEPREFIX`, `data_pc/runtime_paths.py`)로 간다. Cursor IDE 설정 폴더와 이름만 같다 — 지우지 않는다.

## 7. Cursor 시절 파일 (동료 PC용으로 유지)

| 경로 | 내용 |
|------|------|
| `.cursor/rules/*.mdc` | 은규·차완·장비 PC용 진입 규칙, Origin 규칙(`origin-book-not-graph.mdc`) |
| `.cursor/hooks.json`, `.cursor/hooks/` | Cursor 시작 시 pull, 종료 시 commit+push, 작업 큐 |
| `.cursor/AGENT_TASK_QUEUE.md` | GC1 런타임 개편 작업 큐(완료 상태) |
| `.vscode/settings.json` | 커밋 후 자동 push |
| `docs/*_Cursor_시작.md`, `deploy/*_Cursor_핸드오프.md` | 동료 PC Cursor 안내 |

차헌 PC의 Claude도 이 규칙들의 내용(특히 `origin-book-not-graph.mdc`)은 참고하되, 은규 PC·장비 PC 전용 지시(「진행」 한마디에 파이프라인 자동 실행 등)는 그 PC에서만 해당한다.
