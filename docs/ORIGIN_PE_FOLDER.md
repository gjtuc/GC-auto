# Origin PE 폴더 — 반응×장비 + 최신 opju 템플릿

> 확인·수동 정리: 2026-11-18 (차헌 데이터 PC).  
> 관련 규칙: `docs/rules/ORIGIN_BOOK_RULES.md`  
> **잠정 운영 (마스터):** 엑셀까지 자동 · Origin GUI 위탁·Comments·Plot·시료 단위 — [`ORIGIN_GUI_위탁.md`](ORIGIN_GUI_위탁.md)

---

## 1. 목표

| 예전 | 지금 |
|------|------|
| 메일/최신 기준 전 반응에서 가장 최근 opju 복사 (~2026-12-20) | **같은 반응 폴더**에서 이름 앞 날짜가 가장 최근인 폴더의 opju를 템플릿으로 복사 (2026-12-21~) |
| A / AB·B 이중 Long Name | PE 폴더를 **`반응-장비`** 로 나눔 (`DRE-GC3`, `DRME-GC3`) |
| 같은 Long Name 북을 전부 갱신 | **해당 PE 폴더 안** 북만 갱신 |

실험 폴더(G:)는 반응별 루트에 만들고, 템플릿도 **같은 반응 루트**에서 가져온다 (반응 교차 복사는 2026-12-21에 그만둠). 이미 여러 반응이 들어 있는 opju는 그대로 이어진다.

---

## 2. PE 트리 예시

```
20261115 DRME(1.5) Ni(0.1g-1.5g)-Al2O3.opju
├─ DRME-GC3    ← DRME + GC3 북·그래프
└─ DRE-GC3     ← DRE + GC3 (다른 날짜 실험에서 Append/이관)
```

- 레거시 `Folder1` / A 쪽 북은 정리 대상 (수동 삭제·이관 후).
- 폴더 이름 규칙: `{반응}-{장비}` → `DRE-GC3`, `DRME-GC3`, `DRM-GC2` …

---

## 3. 3단계 — 템플릿 선택

코드: `촉매 반응 계산.py` → `_find_latest_experiment_folder` / `setup_experiment_folder`

규칙 (2026-12-21 차헌 님 결정):

1. **이번 반응의 루트만** (`REACTION_ROOTS[반응]`) 본다. 다른 반응 루트의 폴더는 후보가 아니다.
2. 후보 = 이름이 `YYYYMMDD`로 시작하고 `.opju`가 있는 폴더 (의심 폴더명 제외).
3. 순서: **폴더 이름 앞 날짜** 최신 → 같은 날짜면 **opju 수정 시각** 최신 → 그다음 이름(사전순 뒤쪽). 메일 수신 시각은 보지 않는다.
4. 이름에 반응 표시(`DRE(`, `DRM(`, `DRME(`, `DRA(`, `OCM(`)가 있으면 바로 쓴다.
   없으면(`20260903 GC cali_OCM 장비`, test 등) 반응 실험 폴더인지 **한 번 묻고**, 답을
   `{KCH|PEG}\.data_pc_template_folder_rules.json` (Git 제외)에 저장한다. 다음부터는 묻지 않는다.
   형식: `{"version": 1, "folders": {"DRE/20260903 GC cali_OCM 장비": {"use": false, "decided_at": "…"}}}`.
   `use: false`면 그 폴더를 건너뛰고 다음 후보를 본다. 답을 바꾸려면 이 파일에서 그 줄을 지운다.
5. **반응 종류가 바뀔 때** (2026-12-21 추가): 모든 반응 루트에서 새 실험 날짜보다 **앞 날짜**인
   가장 최근 실험(반응 표시 있거나 저장된 답이 「넣기」인 폴더)의 반응이 이번 반응과 다르면 묻는다.
   ```
   ❓ 반응 종류가 바뀝니다: 바로 앞 실험은 DRE (20261101 DRE(1.5%)@600C …).
      DRME 처리할 건데 참조 폴더(템플릿)는 무엇으로 할까요?
      1) [DRME 최근] 20261020 DRME(3%)@600C …        ← Enter
      2) [바로 앞 실험 DRE] 20261101 DRE(1.5%)@600C …
      3) [DRME] 20261015 DRME(3%)@600C …              (같은 반응 폴더 최근순, 목록은 최대 5개)
   ```
   답은 저장하지 않는다(바뀔 때마다 묻는다). 같은 날짜의 다른 반응 실험은 「앞 실험」으로 보지 않는다.
   같은 반응 폴더가 비어 있으면 1번이 없고 다른 반응 폴더 중에서 고른다.
6. **물어볼 사람이 없는 실행**(stdin이 터미널이 아님 — `--watch`, 메일 감시, 배치, 입력을 파이프로 넣은 실행):
   묻지 않는다. 반응 표시 없는 폴더는 **이번 실행에서만** 빼고 다음 후보를 쓴다(저장 안 함).
   반응 종류가 바뀌어도 **같은 반응 폴더의 최근 폴더**를 쓴다(그 폴더가 없으면 템플릿 없음 오류로 그 시료만 실패).
   멈추거나 입력을 기다리지 않는다.
   ⚠️ **자동 실행을 켜기 전에 이 경우의 규칙을 차헌 님과 다시 정한다.** (2026-12-21: 「나중에 돌릴 때 보면 될 것 같다」)
7. 고른 폴더를 템플릿으로 **복사** → 이번 반응 루트에 새 실험 폴더로 저장. 로그: `템플릿 (같은 반응·최근 날짜): …`

기존 실험 폴더가 이미 있으면 **복사하지 않고** 그 폴더의 opju만 갱신한다 (xlsx 사이클 가드 동일).

---

## 4. 4단계 — 쓰기 범위

> 잠정: COM 4단계는 끄고 GUI로 붙인다. 실행은 `--no-origin` / `DATA_PC_SKIP_ORIGIN=1` — [`ORIGIN_GUI_위탁.md`](ORIGIN_GUI_위탁.md).  
> 아래는 코드가 다시 켤 때를 위한 범위 설명이다.

코드: `data_pc_origin/o0_pe_folder.py` → `o5_match` / `o5_duplicate_books` / `o8_job`

| 입력 | PE 폴더 |
|------|---------|
| `reaction_type=DRE`, `equipment=GC3` | `DRE-GC3` |
| `source_excel` 파일명 `_GC3_DRME_` | `DRME-GC3` |

- `find_all_worksheets_for_keyword(..., pe_folder=)` — 그 폴더 경로의 북만.
- `row_count_conflict_groups(..., pe_folder=)` — **폴더 안에서만** 행 수 충돌 검사.  
  `DRE-GC3`의 CO yield(80행)와 `DRME-GC3`의 CO yield(34행)는 서로 막지 않음.
- `pe_folder`를 못 정하면(장비 미상) 예전처럼 전체 북을 본다.

---

## 5. 수동으로 폴더 합치기 (GUI)

창 간 PE 드래그는 **안 됨**.

1. 소스에서 폴더 우클릭 → **Save As Project…** (또는 파일 복사본 Append)  
2. 대상 opju에서 **Append Project…** → 새 폴더로 받기  
3. 루트로 옮긴 뒤 이름을 `DRE-GC3` 등으로 변경  
4. LabTalk/COM: `pe_move`, `active_folder().name = "DRE-GC3"`

상세 실습은 2026-11-18 세션 (`20260716` Folder1 → `20261115` 의 `DRE-GC3`).

---

## 6. 관련 파일

| 경로 | 역할 |
|------|------|
| `data_pc_origin/o0_pe_folder.py` | 폴더 라벨·경로 필터 |
| `data_pc_origin/o5_match.py` | pe_folder 필터 매칭 |
| `data_pc_origin/o5_duplicate_books.py` | 폴더 범위 행 수 게이트 |
| `촉매 반응 계산.py` | 교차 템플릿 복사 · `update_origin(..., reaction/equipment)` |
| `docs/rules/ORIGIN_BOOK_RULES.md` | 북시트만 쓰기 · 레거시 A/AB 참고 |
