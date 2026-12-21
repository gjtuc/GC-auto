# Origin — 엑셀까지 자동, Origin은 GUI 위탁

> **마스터 운영 가이드** (2026-11-19 차헌 데이터 PC 실증·합의).  
> 에이전트·사람 모두 이 문서를 Origin 구간 기준으로 본다.

관련: [`ORIGIN_PE_FOLDER.md`](ORIGIN_PE_FOLDER.md) · [`docs/rules/ORIGIN_BOOK_RULES.md`](../docs/rules/ORIGIN_BOOK_RULES.md) · [`DATA_PC_ORIGIN_SAVE.md`](DATA_PC_ORIGIN_SAVE.md) · 매핑 `data_pc_origin/o0_mapping.py`

---

## 0. 한 줄 요약

| 구간 | 담당 |
|------|------|
| 메일 → 계산 → 엑셀 → G:/연구노트 실험 폴더 | **`.py`** (`DATA_PC_SKIP_ORIGIN=1`) |
| 북시트 숫자·Comments · 그래프 Plot | **Origin 화면(GUI)으로 확인** (일상 `update_origin` COM 끄기) |

COM으로 Origin을 쓰다 **열 절단·행 밀림·축 깨짐·오삭제**가 반복되어 위탁으로 나눴다.

### 0-0. 용어 — 「GUI」≠ 화면 조작 도구(컴퓨터 사용)

| 말 | 뜻 | GC 작업에서의 역할 |
|----|-----|-------------------|
| **`.py` / 파이프라인** | `촉매 반응 계산.py` 등 | 메일→계산→엑셀→G: 폴더. **여기까지가 자동 본체** |
| **Origin GUI** | Origin **프로그램 화면** (시트·열 문자·Object Manager·그래프) | Origin 구간 **확인·조작의 기준**. 사람 눈 또는 에이전트가 화면을 보고 맞춤 |
| **COM / originpro / LabTalk** | Origin을 코드로 읽고 쓰는 API | **보조**. 값 기입·Plot 추가 등. COM 로그만으로 “완료” 금지 |
| **Computer Use** | Claude의 **화면 캡처·클릭** 도구(컴퓨터 사용) | 에이전트가 Origin GUI를 **볼 때 쓰는 수단 중 하나**. GC 파이프라인 자체가 아님 |

- 「Origin은 GUI로」= **Origin 창을 기준으로 검증·조작**하라는 뜻이지, “반드시 Computer Use로만 하라”가 아님.
- Computer Use가 되면 스크린샷으로 열 문자·Comments·Plot을 확인한다.
- Computer Use가 **막히면** (Origin **관리자 실행**, sidecar 거부 등) → LabTalk `name$`/`comment$` + **사용자 화면 확인**으로 검증. “스크린샷 없이 COM만 OK”는 금지.
- 열 문자(CM/CN/…)는 originpro 인덱스 변환으로 추측하지 말 것 (§4-3).

**검증:** Origin 작업은 **Origin GUI 기준**으로 확인한다 (시트 Comments·**열 문자**·열 위치·그래프 Object Manager·선 색).

### 0-1. 트리거 — 「GC 작업해줘」

데이터 PC(차헌·은규)에서 사용자가 **「GC 작업해줘」** / **「gc 작업해줘」** 라고 하면, 아래를 **이어서** 진행한다 (한 시료 단위·위탁 규칙 전부 적용).

1. 메일 후보 파악 — **같은 시료 구버전은 제외(시료별 최신 1건)**.  
   남은 **시료 종류가 둘 이상**이면 **계산·G: 전에** 「어느 시료인지」질문.  
   답이 오기 전에는 `.py`로 계산·G:를 돌리지 않음.  
2. 지정 시료만 `.py` 자동 (`DATA_PC_SKIP_ORIGIN=1`, 필요 시 `--sample-name "..."`) — 메일→계산→엑셀→실험 폴더  
3. Origin: opju·PE·기존/새 열 판별. **새 열·새 시료**면 Comments **제안 후 확인**.  
   **이미 같은 시료 열이 있으면**(§4-2) Comments 재질문 없이 숫자만 갱신.  
4. 북시트 반영 (매핑·PE) — 새 Comments는 확인 후에만  

5. 새 열이면 Plot (전 성분 그래프, **Rescale 금지**, §7-4 색)  
6. 색 적용 후 **반드시** 「색 바꾸고 싶으면 말해 주세요」라고 안내  
7. opju 저장(Ctrl+S) 안내  

차완 PC의 「GC 작업해줘」는 Downloads 파이프라인(`chawan-pc-entry`) — **별도**.

---

## 1. 왜 COM을 일상에서 끄나 (실증)

| 현상 | 주의 |
|------|------|
| 짧은 `from_list` | 열 길이가 리스트 끝으로 **잘림** |
| `start=` | 문서(1-based)와 실제가 어긋날 수 있음 → 한 칸 밀림 |
| 셀 Clear(숫자만 삭제) | 그래프 **Plot은 남음** (“지웠는데 131까지” 체감) |
| `del_col`로 열 삭제 | 해당 Plot은 같이 사라지는 편 |
| Plot 추가 + Rescale on Apply | **축 스케일 깨짐** |
| 잘못된 열(CM vs CN)·Y축 잘림 | “그래프가 안 바뀐다”처럼 보임 |

**주의:** Plot 추가는 COM `add_plot`으로도 되지만, 축·실수 위험 때문에 **기본은 GUI**. 에이전트가 보조할 때도 **Rescale 금지·축 복구** 필수.

---

## 2. 자동 구간 (엑셀까지)

```powershell
python "촉매 반응 계산.py" --no-origin
# 또는 gc_automation.env:
DATA_PC_SKIP_ORIGIN=1
```

| 설정 | 의미 |
|------|------|
| `--no-origin` / `DATA_PC_SKIP_ORIGIN=1` | Origin 4단계만 생략 (폴더·xlsx 유지) |
| `--no-archive` | 폴더·Origin 둘 다 생략 — 위탁 기본 아님 |

로그: `[4단계] Origin 건너뜀` → 정상.  
차헌 `{GC-auto}\data_pc\gc_automation.env`, 은규 템플릿에 `=1` 반영. 은규 운영 env는 로컬에서 맞출 것.

**검증 쪼개기 예:** (1) env skip 인식 (2) inbox/profile (3) `--no-origin` 실행.

**짜잘:** 스크립트 끝 `메일 다시 확인 Enter/q` 는 비대화형에서 EOF → exit 1 날 수 있음 (본 작업 실패와 무관할 수 있음).

---

## 3. 구분 규칙 (확인 전에 이미 정해진 것)

### 3-1. 엑셀 열 → 북시트 Long Name

코드: `DEFAULT_ORIGIN_MAPPING` (`o0_mapping.py`)

| 엑셀 | Origin 북 |
|------|-----------|
| C2H6 Conversion (%) | C2H6 conversion |
| CH4 Conversion (%) | CH4 conversion |
| CO2 Conversion (%) | CO2 conversion |
| H2 Yield (%) | H2 yield |
| CO Yield (%) | CO yield |
| CH4 (%) | CH4 |
| C2H4 (%) | C2H4 |
| C2H6 (%) | C2H6 |

엑셀에 없는 열은 그 북은 **스킵**. 숫자는 **그래프가 아니라 북시트**에만.

### 3-2. 반응·장비 → opju / PE

| 구분 | 규칙 |
|------|------|
| 실험 폴더·opju | G: 반응 루트(DRE/DRM/DRME) + 날짜 폴더 |
| 새 폴더 템플릿 | **같은 반응 루트**에서 이름 앞 날짜가 가장 최근인 폴더 (2026-12-21). 반응 표시 없는 폴더는 한 번 묻고 저장. 바로 앞 날짜 실험과 반응 종류가 다르면 참조 폴더를 묻는다. 자동 실행 켜기 전 규칙 재확인 — [`ORIGIN_PE_FOLDER.md`](ORIGIN_PE_FOLDER.md) §3 |
| 한 opju 안 | PE `{반응}-{장비}` → `DRME-GC3`, `DRE-GC3` … |
| 장비 | 파일명·메일 GC (예 `_GC3_`) |

동명 Long Name(`CO yield`)이라도 **PE 폴더가 다르면 다른 북**. 상세 [`ORIGIN_PE_FOLDER.md`](ORIGIN_PE_FOLDER.md).

---

## 4. Comments — 새 시료·새 열만 사용자 확인

### 4-1. 파일명 ≠ Comments (정상인 경우 많음)

| 원인 | 결과 |
|------|------|
| GC 이름 **~40자 제한** | 파일명 잘림 |
| 파일명 금지 문자 (`:`, `/`, `°` …) | 엑셀 저장 시 치환 |

- 파일명을 Comments에 **기계 복사 금지**
- **새 시료·새 열**일 때만 Comments 후보를 **제안 → 사용자 OK**
- 틀리면 **사용자가 Comments를 고쳐도 됨**

### 4-2. 기존 열 갱신 vs 새 열

| 경우 | 에이전트 |
|------|----------|
| **완전 동일 시료 · 기존 열** (같은 실험일·같은 시료 Comments 열이 이미 있음, 숫자만 늘어남/갱신) | Comments·유지/수정 **묻지 않음**. 기존 Comments 유지하고 숫자만 반영·저장. 보고는 「기존 ○열 N→M행」정도면 됨 |
| **새 샘플·새 열** | 기준 시료 열의 **바로 오른쪽**에 기입 (빈 열을 건너뛰고 멀리 두지 말 것). 왼쪽 Comments 문체 + 파일명 → Comments **제안** → OK 후 기입 |
| **애매할 때** (동명 열 둘, Comments 수정이 필요해 보임, 어느 열인지 불명) | 그때만 짧게 확인 |

**완전 동일 시료** = 메일/엑셀 시료가 Origin 해당 PE에 이미 있는 열과 **같은 실험(날짜+시료)** 이고, Comments 문구를 바꾸지 않는 갱신.  
예: 오늘 아침 `20261207 …Ni5` CR 55행 → 밤 메일로 같은 시료 68행 — Comments 재질문 금지.

예: 기준 시료 Comments 열의 **바로 오른쪽**에 기입. 빈 칸 너머에 넣으면 Plot·열 문자가 어긋난다.

**파일명 정보가 모자랄 때 (차헌 PC, 2026-12-12):** `촉매 반응 계산.py`가 「Origin Comments 확인 필요」(온도 숫자 없음, CVD 조건 불완전 등)를 내도 Origin 작업을 멈추지 않는다. 빠진 부분은 **바로 왼쪽 열(가장 최근 시료)의 Comments**에서 가져와 채우고, 어디를 채웠는지 표시해 평소 Comments 제안 한 번에 함께 확인받는다. 따로 묻는 단계를 만들지 않는다. 왼쪽 열에서도 알 수 없으면 그 부분만 묻는다.

새 열·새 시료일 때 확인할 것: (1) opju·PE (2) Comments 최종 문구 (3) 새 열 위치=바로 오른쪽.  
동일 시료 기존 열 갱신은 (1)만 맞으면 Comments 확인 단계 **생략**.

### 4-3. 열 문자(CM/CN/CO) — originpro 인덱스 ≠ GUI (2026-11-19 실증)

**금지:** `originpro` `to_list(i)` / `get_label(i)` 의 `i` 만으로 `A=1 → CM` 식 **글자 변환** 후 「CM에 있다」고 보고.

| 구분 | 역할 |
|------|------|
| **GUI 열 문자** (사용자가 보는 CM/CN/CO) | 보고·삭제·「바로 오른쪽」기준. **진실** |
| LabTalk `wks.colN.name$` / `comment$` | GUI와 같은 열 번호·문자로 맞음 (실증) |
| `originpro` 열 인덱스 | 값·Comments 읽기/쓰기용. **같은 숫자라도 GUI 문자와 1칸 어긋날 수 있음** |

실증 (`COyieldAB`, 20261119 opju):

| GUI / LabTalk | Comments | originpro 인덱스 (참고) |
|---------------|----------|-------------------------|
| CM | 20261105 | 90 |
| CN | 20261115 | 91 |
| CO | 20261119 | 92 |

에이전트가 `get_label(91)` → 20261115 를 보고 `91→CM` 으로 불러 **한 칸 왼쪽**으로 보고한 실수.  
코드도 LT 삽입 시 `lt_col = col_idx + 1` (`o6_insert.py`) — 인덱스 체계가 GUI/LT와 다름을 이미 전제함.

**보고·검증 절차:**

1. Comments 문자열로 열을 찾는다 (날짜·시료).
2. 열 문자는 **GUI 헤더** 또는 LabTalk `name$` / `comment$` 로 확인한다.
3. 「CM에 있다」고 말하기 전에 시트 화면에서 해당 Comments 위 **글자**를 본다.
4. 삭제·Plot도 **열 문자** 기준 (인덱스만으로 `del_col` 금지 — §7-1).

---

## 5. 한 번에 시료 하나

| 규칙 | 내용 |
|------|------|
| Origin 붙이기 | **시료 하나씩** (한 턴에 여러 시료 연속 금지) |
| 메일 | 시료별 최신 1건만 후보. **다른 시료가 둘 이상**이면 **계산·G: 전**에 목록 요약 후 「어느 시료?」 |
| 동일 시료 구버전만 여러 통 | 최신 1건만 자동 선택(질문 없음). **다른 시료** 섞이면 질문 |

흐름: 메일 요약 → (시료 여러 개면) 「어느 시료?」→ 지정 시료만 계산·G: → (새 열이면 Comments 확인 / **동일 시료 기존 열이면 바로**) 북시트 → (새 열이면) Plot → 저장.

---

## 6. 북시트 붙이기 체크리스트

1. PE `DRME-GC3` 등만 연다.
2. 매핑된 **북시트**만 (그래프 Long Name에 숫자 넣지 않음).
3. 확인받은 Comments 열 (또는 새 열).
4. 계산완료 xlsx → 해당 지표 열 전체 행 복사/기입.
5. 같은 PE·같은 Long Name 북이 둘이고 행 수 같으면 **양쪽**. 행 수 다르면 멈춤.
6. **Ctrl+S** 저장.

실측 예 (20261115): GUI **CN** Comments 확인 후 6개 북 행 갱신.  
실측 예 (20261119): 새 열 GUI **CO** (CN=20261115 바로 오른쪽). 열 문자는 §4-3.

---

## 7. 그래프 Plot

### 7-1. 규칙

1. 새 열 → 해당 지표 그래프 Layer에 Plot 추가 (성분마다 그래프가 다름).
2. 시트 Clear만 하면 Plot은 남음 → 정리 시 Object Manager에서 Plot 제거.  
   **열 자체를 삭제할 때**는 반드시 **먼저 그래프에서 해당 시료 Plot을 제거**한 뒤 열을 지운다.  
   전 성분 북의 같은 시료 열도 **전 성분 Plot 제거 → 열 삭제** 순서.  
   (값만 줄이거나 고치는 것과 다름 — 열 삭제 = Plot 제거가 짝.)  
   **주의 (2026-11-19):** `del_col` 인덱스를 잘못 쓰면 **옆 시료 열(예: 20261115)이 지워질 수 있음**.  
   Comments로 열을 확인한 뒤 **열 문자(`CN` 등)로 삭제**하고, 삭제 후 이웃 Comments·행 수를 검증할 것. 불안하면 저장 전 `doc` 리로드로 복구.
3. **Rescale on Apply / 자동 Rescale 금지** — Plot만 추가, **축 유지**.  
   에이전트 보조 시: `add_plot` 직전 `ylim`/`xlim` 저장 → 추가 후 **즉시 복구**. `layer.rescale()` 호출 금지.
4. 축을 바꿀지는 **사용자 의도**일 때만.
5. **색** — §7-4.

### 7-4. Plot 색 (새 시료)

새 열에 Plot을 붙일 때 **색을 지정할 수 있다** (GUI 또는 COM 선 색). 규칙:

| 규칙 | 내용 |
|------|------|
| **같은 시료** | C2H6 / CO2 / H2 / CO / CH4 / C2H4 … **모든 성분 그래프에서 동일 색** |
| **한 그래프 안** | 이미 Plot된 **다른 시료와는 분명히 다른 색** (구분 가능하게) |
| **금지 색** | 발표·화면에 안 보이는 색 — **노란색**, **형광색**, **채도 매우 낮은 색**, **검정**, **흰색** |

절차 권장:

1. 대상 그래프(예: Graph19B)의 기존 Plot 색 목록을 본다.
2. 금지 목록·기존 색을 피한 **후보 1색**을 고른다 (파랑·빨강·초록·보라·주황·청록 등 채도 있는 계열).
3. (선택) 사용자에게 「이 시료는 ○○색으로 통일」확인.
4. **모든 성분 그래프**의 해당 시료 Plot에 **같은 색**을 적용한다.
5. 색을 적용한 뒤 에이전트는 **매번** 사용자에게 말한다:  
   **「이 색으로 두었는데, 바꾸고 싶으면 말해 주세요.」**

에이전트: 색만 바꾸고 Rescale 하지 말 것. 색 변경 안내를 빼먹지 말 것.

### 7-2. DRME-GC3 실습 대응 (AB 북 ↔ 그래프)

| 북 | 그래프 (예) |
|----|-------------|
| COyieldAB | Graph19B (CO yield) |
| H2yieldAB | Graph15B (H2 yield) |
| C2H6conversiB | Graph1B (C2H6 conversion) |
| CO2conversioB | Graph5B (CO2 conversion) |
| CH4AB | Graph26B (CH4 %) |
| C2H4AB | Graph27B (C2H4 %) |

새 Comments 열이 **여러 북 col에 같이** 있으면, Plot도 **성분 그래프마다** 같은 열(예: `CO`)을 붙여야 한다. CO만 하고 끝내면 안 됨.

### 7-3. 멀티 모니터

에이전트 화면 클릭은 **주 모니터만** 본다. Origin이 주 모니터에 안 보이면 **먼저 창 포커스**를 잡고 `Win+Shift+Left/Right` 같은 단축키로 **주 모니터 이동을 시도**한 뒤 GUI 실습한다. 이동이 안 되거나 Computer Use가 막히면 LabTalk `name$`/`comment$` + 사용자 화면 확인으로 진행한다. (같은 PC — 도구 제한일 뿐.)

---

## 8. 에이전트 동작 요약

| 단계 | 할 일 |
|------|--------|
| 개시·메일 | 시료 종류 여러 개 → **계산·G: 전 질문**. 하나(또는 `--sample-name`)만 진행 |
| 자동 | `--no-origin` / env skip. `gc_automation.py`는 장비 PC만 |
| Origin 전 | opju·PE·기존/새 열 판별. **동일 시료 기존 열 → Comments 묻지 않음** |
| 새 열 Comments | 왼쪽 Comments + 파일명 → **제안 후 OK** |
| 열 문자 | GUI/LabTalk `name$` (§4-3). originpro 인덱스→CM 변환 **금지** |
| 북시트 | 매핑대로 기입 (새 Comments는 확인 후). 일상 COM `update_origin` 끄기 |
| Plot | GUI 우선. 보조 시 **축 복구·Rescale 금지**. 전 성분 그래프·§7-4 색 |
| 색 후 | **「바꾸고 싶으면 말해 주세요」** 필수 안내 |
| 저장 | 사용자 Ctrl+S 안내 |
| 트리거 | 「GC 작업해줘」→ §0-1 전체 체인 |

PC별 개시: 은규 → `docs/rules/EUNGYU_PC.md` (위탁·시료 질문 포함). GC4 장비는 변경 없음.

---

## 9. 주의사항 체크리스트 (짧게)

- [ ] `DATA_PC_SKIP_ORIGIN=1` (일상)
- [ ] 시료 여러 종류면 **계산·G: 전**에 물어보기 (`--sample-name`)
- [ ] Comments ≠ 파일명 가정; **새 시료·새 열만** 확인. **동일 시료 기존 열은 묻지 않음**
- [ ] 새 열 → **기준 열 바로 오른쪽** + 왼쪽 Comments 참고해 제안
- [ ] 열 문자 = **Origin GUI / LabTalk** (§4-3). originpro 인덱스만으로 CM/CN 보고 금지
- [ ] 「GUI」≠ Computer Use (§0-0). Computer Use 불가면 LabTalk+사용자 화면
- [ ] 엑셀↔북 매핑·PE 반응×장비 준수
- [ ] 북시트만; 그래프에 숫자 직접 넣지 않음
- [ ] Clear ≠ Plot 제거
- [ ] Plot 시 **Rescale 금지**
- [ ] 새 열 Plot은 **모든 해당 성분 그래프**
- [ ] Plot **색**: 시료 통일 / 그래프 안 구분 / 노랑·형광·저채도·검정·흰색 제외
- [ ] 색 적용 후 **「바꾸고 싶으면 말해 주세요」**
- [ ] 「GC 작업해줘」→ §0-1 전체 체인
- [ ] opju 저장
- [ ] (에이전트) Origin GUI는 주 모니터
- [ ] LabTalk 스크립트 **한 줄 4,000자 미만** (§9-1). 긴 값 목록은 60개씩 나눠 쓴다
- [ ] 시간축: 실험마다 자기 시간 열, 그래프는 **120 h까지** (§9-2)
- [ ] Excel **Paste Link 금지**. opju 열 때 Excel 창이 뜨면 연결 제거 (§9-3)
- [ ] 그래프 작업 뒤 Plot 클릭 → 다른 Plot이 흐려지는지 확인 (§9-4)
- [ ] 코드 밖 Origin 작업은 §9-5 방법대로

### 9-1. LabTalk 한 줄 길이 (2026-12-22 실증)

Origin 2025b는 LabTalk 한 줄이 약 4,096자를 넘으면 오류로 멈추거나, `ok.dll` 접근 위반으로 꺼지거나, 기록 없이 닫혔다(차헌 PC, 같은 날 5번). 짧은 줄로 나누자 같은 작업이 문제없이 끝났다.

- 스크립트(`.ogs`, Command Window, `LT_execute`) **한 줄은 4,000자 미만**으로 쓴다.
- 360행 같은 긴 값 목록은 `range r=[Book]Sheet1!N[1:60]; r={…};`처럼 **60개씩** 나눈다. 코드에서는 `data_pc_origin/labtalk_lines.py`의 `column_assign_lines()`를 쓴다.
- `o3_session._origin_lt_run`은 4,000자 이상인 줄을 Origin에 보내지 않고 오류로 돌려준다.
- Origin이 작업 중 갑자기 사라지면 먼저 스크립트 줄 길이를 확인한다. 앞에 있던 탐색기 창이 앞으로 나오는 것은 결과일 뿐이다.

### 9-2. 시간축 — 실험마다 시간 열, 그래프는 120 h까지 (2026-12-22 차헌 님 결정)

- 실험(run)마다 **자기 시간 X 열**을 둔다. 다른 실험의 시간 열을 같이 쓰지 않는다(간격이 실험마다 다르다: 약 0.3 h ~ 1.05 h).
- **시간 값은 주입마다 GC 엑셀에 찍힌 실제 시각으로 만든다** (2026-12-22 차헌 님 결정). 원시 GC 엑셀 TCD 시트의 피크 행 `Symmetry`에 주입 시각이 있다. 사이클 n의 시간 = **2 × 간격 + (n번째 주입 시각 − 첫 주입 시각)**, 간격 = (마지막 − 첫 주입 시각) ÷ (주입 수 − 1). 첫 점은 예전 평균 규칙((n+1) × 간격)과 같은 자리이고, 그 뒤는 실제 흐른 시간이라 GC가 멈췄던 구간도 그대로 드러난다. 시각이 없는 사이클(중단 표시로 건너뛴 사이클)은 앞뒤 시각 사이를 고르게 나눈다.
- **시간 열은 이 도구로 만든다** (손으로 평균 간격을 계산하지 않는다):
  ```powershell
  cd D:\GC-auto\data_pc
  python -m data_pc_origin.time_axis "<원시 GC xlsx>" --rows <북 행 수> --book <북> --col <시간 열 번호> --label <날짜> --ogs <출력.ogs>
  ```
  사이클마다 시간과 `120h_end_row`(그래프 표시 끝 행)를 찍고, `--ogs`에 시간 열을 채우는 LabTalk 줄(한 줄 4,000자 미만)을 쓴다. 그 `.ogs`를 Command Window에서 `run.file`로 돌린 뒤 Plot 표시 끝은 `set <plot> -e <120h_end_row>`. 원시 xlsx는 메일 첨부 원본(KCH inbox 또는 재계산 폴더)이고 `_계산완료` 파일이 아니다.
- 코드 안에서 쓸 때: `time_axis.read_injection_stamps(<원시 xlsx>)` → `actual_time_values(...)` → `time_column_lines_from_values(...)`, 120 h 끝 행은 `display_end_row_from_times(...)`. 예전 평균 방식(`run_time_values`)은 시각이 없는 파일에만 쓴다.
- 2026-12-22 확인(7건): 평균 방식과의 차이는 최대 ±0.3 h(1217만 끝에서 −0.8 h — 그때 쓴 간격 0.3036이 중앙값이었기 때문). 간격 1.5배를 넘는 멈춤은 없었고, 120 h 끝 행도 같다.
- 시간 열은 북의 맨 오른쪽에 추가하고 Long Name은 `Time <날짜> (h)`. 그 실험의 Y를 이 X로 다시 Plot한다(`plotxy iy:=[북]Sheet1!(X열,Y열) plot:=201 ogl:=[그래프]1! rescale:=0`).
- 그래프는 **120 h까지만** 보인다. 값은 북에 그대로 두고, Plot 표시 끝 행만 자른다: `set <plot> -e <120 h 이하 마지막 행>`. 120 h에 못 미치는 실험은 자르지 않는다.
- 축·색·점 모양은 그대로 둔다(§7-1 Rescale 금지, §7-4 색). 다시 Plot하기 전 `get <plot> -k/-z`로 점 모양·크기를 받아 두고 되돌린다.
- 코드: `data_pc_origin/time_axis.py` — `cycle_hours`, `time_column_lines`(4,000자 미만으로 나눔), `display_end_row`/`display_cut_line`(120 h 자르기 행).

### 9-3. Excel 연결(DDE) — 「Remote data is not accessible. Start application Excel?」 (2026-12-22 실증)

- **증상:** opju를 열면 약 30 s 뒤(파일에 따라 최대 약 4분 멈춘 뒤) 위 창이 뜬다. 빈 Origin은 9 s 안에 열린다.
- **원인:** 어떤 북의 셀 범위가 **다른 실험 엑셀로의 붙여넣기 연결(Paste Link, DDE)** 로 저장돼 있었다(opju 안에 `[R2C10:R130C10] [G:\…\[파일.xlsx]Sheet1] [Excel]` 형태). 새 실험 폴더는 최근 폴더를 템플릿으로 복사하므로 **연결이 그 뒤 모든 opju로 퍼졌다**.
- **피하기:** 엑셀 값을 Origin에 넣을 때 **Paste Link(연결하여 붙여넣기)를 쓰지 않는다.** 값 붙여넣기 또는 LabTalk 값 대입만.
- **고치기(값 유지, 되돌릴 수 있음 — 먼저 백업):** 워크시트 셀 우클릭 → **Remove Links...** → Remove Links in: **Project**, **Excel(DDE) Links만** 체크(Cell Formula and Links·Column Formula는 끔) → OK → 값이 그대로인지 보고 저장. 다시 열어 창이 안 뜨고 빨리 열리는지 확인.
- **찾기(코드):** `python -m data_pc_origin.opju_links <opju>…` (연결 있으면 출력·exit 1). `촉매 반응 계산.py`는 템플릿을 복사한 직후 새 opju에 연결이 있으면 경고를 찍는다.
- 열 때 이 창이 뜨면 **아니요**로 닫는다(예를 누르면 Excel이 뜨고 G: 파일을 찾는다).

### 9-4. 그래프에서 Plot을 클릭해도 다른 Plot이 흐려지지 않음 (2026-12-22, **원인 미확정**)

- **증상:** 그래프(예: C2H6·CO2)에서 Plot을 클릭하거나 Object Manager에서 골라도 레이어 틀만 선택되고 다른 Plot이 흐려지지 않는다. 같은 opju의 다른 그래프(CO 등)는 정상.
- **확인한 것:** 시간축 스크립트, Plot 숨김(체크 해제), 120 h 자르기, 텍스트 라벨, 그래프 이미지 캐시(Raster/None)는 원인이 아니다. 차헌 님 저장본 사이(정상 → 증상)에서 생겼고, 같은 시기에 CO2 그래프에 숨겨진 연결 레이어(`TopX`, 위쪽 X축 레이어, Plot 없음)가 생겼다 — 관련 여부 미확인.
- **두 그래프는 증상이 다르다** (사본으로 확인):
  - C2H6: Object Manager에서 Plot을 고르면 선택은 된다(상태 표시줄에 그 Plot) — **흐려지는 그림만 안 그려진다.** 레이어는 1개. 텍스트 라벨·범례를 지워도, CO 그래프 서식 전체(All Style Formats)를 붙여도, 이미지 캐시를 None으로 해도, 창을 복제해도 그대로다 → 서식·객체가 아닌, 그래프에 저장된 다른 속성으로 보인다(미확정).
  - CO2: Object Manager로 고르면 **정상으로 흐려진다.** 마우스 클릭만 Layer1 틀을 고른다. 이 그래프에만 페이지 전체 크기(100×100)의 숨긴 연결 레이어 `TopX`(x 0–10)가 위에 있다 → 클릭이 이 레이어 때문에 Plot에 닿지 않는 것으로 보인다(미확정). `TopX`를 뒤로 보내면 레이어 순서와 X축 연결이 바뀌어 시험이 되지 않았다.
- **다음에 확인할 것:** 증상이 생기기 전·후 저장본에서 차헌 님이 그 그래프에 한 조작(라벨 정리, 위쪽 X축 추가 등)을 하나씩 되풀이해 어느 조작에서 생기는지 본다. 확인 전에는 **레이어를 지우지 않는다**(차헌 님 것).
- **지금 쓸 수 있는 우회:** 그 그래프에서 Plot은 Object Manager에서 고른다(CO2는 흐려짐이 보인다).
- 에이전트는 그래프 작업 뒤 Plot 하나를 클릭해 **다른 Plot이 흐려지는지** 화면으로 확인하고, 안 되면 저장 전에 보고한다.

### 9-5. 에이전트가 코드 밖에서 Origin을 다루는 방법 (2026-12-22 기준)

`DATA_PC_SKIP_ORIGIN=1`이라 Origin 단계는 `.py`가 하지 않고, 세션이 GUI·Command Window로 한다. 그때 지킬 것:

- **실행:** `Origin64.exe "<opju>"`로 직접 연다. 제목에 `(Government)`와 `[`가 뜰 때까지 기다린다. Excel 창은 §9-3대로 **아니요**.
- **스크립트:** `.ogs` 파일(UTF-8 BOM)로 써서 Command Window에서 `type -gb <결과.txt>; run.file("<ogs>"); type -ge;`로 돌리고 결과 파일을 읽는다. 한 줄 4,000자 미만(§9-1), 북 하나씩, 매번 저장.
- **Command Window 입력 위치를 먼저 클릭**한다. 클릭이 빗나가면 입력한 글자가 그래프에 텍스트 라벨(`Text`)로 들어간다 → `label -r Text;`로 지우고 Object 목록이 원래대로인지 확인.
- **저장 확인:** File → Save Project 뒤 파일 수정 시각과 제목에 `*`가 없는지 본다. 끝나면 자기가 연 Origin만 닫는다.
- **백업:** 바꾸기 전에 opju를 복사하고 해시가 같은지 확인한다.

---

## 10. COM 4단계 재개 시 (나중)

1. `from_list` 절단·`start=` 수정 후  
2. `DATA_PC_SKIP_ORIGIN=0`  
3. Plot은 계속 수동/`Rescale` 주의 권장  

`workflow_bridge` 의 `skip_peer_sync` 인자는 촉매 스크립트와 맞춰 둘 것 (누락 시 TypeError).

---

## 11. 명령 요약

```powershell
python "촉매 반응 계산.py" --no-origin
# env: DATA_PC_SKIP_ORIGIN=1
```
