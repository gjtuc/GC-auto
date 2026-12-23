
# Origin — 북시트만 쓴다. PE는 반응×장비

다른 채팅도 이 파일만 보고 판단할 것. 화면 캡처 한 장, Long Name 문자열, 미리보기 파일 하나만으로 추론하지 말 것.

가이드: `docs/ORIGIN_PE_FOLDER.md`. **운영 마스터(위탁·Comments·Plot·시료 단위):** `docs/ORIGIN_GUI_위탁.md`.  
코드: `o0_pe_folder.py`, `o0_mapping.py`, `o5_match`/`o5_duplicate_books`의 `pe_folder`, `촉매 반응 계산.py`의 교차 템플릿.

## 위탁·주의 (2026-11-19) — 상세는 `ORIGIN_GUI_위탁.md`

1. 엑셀·폴더까지 `.py` (`DATA_PC_SKIP_ORIGIN=1`). Origin 북시트·Plot은 **Origin 화면(GUI)으로 확인**. 일상 `update_origin` COM 끄기.  
   **「GUI」≠ 화면 조작 도구.** Claude의 컴퓨터 사용(화면 도구)은 에이전트가 화면을 볼 때 쓰는 **수단**일 뿐. GC 자동 본체는 `.py`.  
   COM/LabTalk 보조 후에도 **Origin 창 기준** 검증 (Comments·열 문자·Object Manager·선 색). COM 로그만으로 완료 금지.  
   Computer Use가 관리자 실행 등으로 막히면 LabTalk `name$`/`comment$` + 사용자 화면 확인 (`ORIGIN_GUI_위탁.md` §0-0).
2. 엑셀 열↔북 Long Name은 `o0_mapping`. 반응·장비는 PE `DRE-GC3`/`DRME-GC3`. 북시트만 (`pages("w")`).
3. **Comments ≠ 파일명** 가능 (GC ~40자·금지 문자). 파일명 기계 복사 금지. 사용자가 Comments 수정 가능.
4. **새 열:** 기준 시료 열의 **바로 오른쪽**(빈 열 건너뛰고 멀리 넣지 말 것). 왼쪽 Comments 문체 + 파일명 → Comments **제안** 후 확인.  
   **완전 동일 시료·기존 열**(같은 실험일·같은 시료 Comments 열이 이미 있고 숫자만 갱신): Comments **묻지 말고** 기존 문구 유지·숫자만 반영 (`ORIGIN_GUI_위탁.md` §4-2).
5. Origin은 **시료 하나씩**. 메일에서 시료별 최신만 남긴 뒤 **시료 종류가 여러 개면 계산·G: 전에** 「어느 시료인지」질문. 답 오기 전 파이프라인(계산·G:) 금지. 지정 후 `--sample-name` 등으로 한 시료만 진행.
6. Clear(숫자만) ≠ Plot 제거. **열 삭제 시 Plot을 먼저 제거**한 뒤 열 삭제(전 성분 동일). `del_col` 인덱스 실수 주의 — Comments 확인 후 **열 문자로 삭제·검증**. Plot 추가 시 **Rescale 금지**. 새 열이면 **전 성분 그래프**에 Plot.
6-1. **열 문자:** `originpro` 인덱스→`A=1` 글자 변환으로 CM/CN 보고 **금지**. GUI 헤더 또는 LabTalk `name$`/`comment$`로 확인 (`ORIGIN_GUI_위탁.md` §4-3). 예: 20261115=GUI **CN**, 20261119=GUI **CO**.
7. **Plot 색:** 같은 시료는 전 성분 그래프 **동일 색**. 한 그래프 안에서는 다른 시료와 **구분되는 색**. 금지: 노랑·형광·저채도·검정·흰색. 색 적용 후 **항상** 「바꾸고 싶으면 말해 주세요」. `ORIGIN_GUI_위탁.md` §7-4. 비교 그래프는 모델 촉매 검정·성능 좋은 시료 더 선명·나머지 약간 흐리게 — §7-5.
8. 데이터 PC **「GC 작업해줘」** → `ORIGIN_GUI_위탁.md` §0-1 체인 (시료 질문→엑셀→(새 열만 Comments 확인)→북→Plot→색 안내→저장). 동일 시료 기존 열은 Comments 생략.
9. 에이전트 GUI 클릭은 주 모니터. Origin이 주 모니터에 안 보이면 **먼저 창 포커스 → `Win+Shift+Left/Right` 등으로 주 모니터 이동을 시도**한 뒤 작업. 이동이 안 되거나 Computer Use가 막히면 LabTalk `name$`/`comment$` + 사용자 화면 확인으로 진행.

## 0. 2026-11-18 이후 — PE 폴더 · 템플릿 (우선)

1. PE 하위 폴더 이름: `{반응}-{장비}` 예 `DRE-GC3`, `DRME-GC3`. 레거시 `Folder1`/A 쪽은 정리·삭제 대상.
2. **한 opju에 여러 반응**을 둔다. 새 실험 폴더(G:)는 반응별 루트에 만들되, 템플릿 opju는 **메일 수신·최신 기준 전 반응**에서 고른다 (DRE→DRE 계보 금지).
3. 쓰기는 `pages("w")` 중 **해당 pe_folder 경로**만. `DRE-GC3`와 `DRME-GC3`의 동명 Long Name은 행 수 게이트를 **서로 비교하지 않는다**.
4. 창 간 PE 드래그로 폴더 이동은 안 됨 → Save As Project / Append Project (가이드 §5).

확인 날짜 2026-09-17 (A/AB 실증). 2026-11-18 (PE·교차 템플릿). 차헌 데이터 PC. 대상은 G: 실험 파일이며 미리보기가 아니다.

`G:\연구소\실험\실험데이터\촉매 반응\DRME 반응 (C2H6+CH4)\20260909 DRME(3%)@600C Ni0.1-Ni5-Al2O3_OCM 장비\20260909 DRME(3%)@600C Ni0.1-Ni5-Al2O3_OCM 장비.opju`

읽기 전용으로 연 결과: 그래프 `pages("g")` 72개, 워크북 `pages("w")` 12개, 행렬 0개. 그래프가 읽는 열은 `Plot.GetDatasetName()` 으로 확인했다. 값은 바꾸지 않았다.

## 1. 먼저 할 일

1. 숫자는 워크북 시트에만 넣는다. `op.pages("w")` 만 검색한다. `pages("g")` 는 검색·쓰기·삭제하지 않는다.
2. 같은 Long Name 워크북이 둘 이상이면 하나를 고르거나 지우지 않는다. 각 북에 그래프가 따로 붙어 있다.
3. 행 수가 같으면 그 북시트 **양쪽**에 같은 열을 쓴다. 한쪽만 쓰면 그쪽 그래프만 바뀐다.
4. 행 수가 다르면 저장하지 않는다. 메일은 미처리로 남긴다. 140행과 114행이 그 예다.
5. 그래프를 지우면 그림만 없어진다. 북을 지우면 그 북을 그리는 그래프가 빈다. 둘 다 남긴다.

코드: 검색 `data_pc/data_pc_origin/o5_match.py` 의 `iter_pages_w` → `pages("w")`. 게이트 `o5_duplicate_books.py` 의 `row_count_conflict_groups`. 쓰기는 `o8_job.py` `find_all_worksheets_for_keyword` 가 같은 Long Name 북시트 전부.

## 2. 이름이 같아도 종류가 다르다

Origin 창에는 짧은 이름(`name`)과 Long Name(`lname`)이 있다. 프로젝트 탐색기 목록은 Long Name이라, 그래프와 북시트가 같은 글자로 보인다.

| 보는 것 | 그래프 | 북시트 |
|---------|--------|--------|
| 창 제목 | `Graph10B - CO yield` | `C2H6conversiB - [C2H6conversion]Sheet1` |
| Object Manager | `Layer1` | `Sheet1` |
| 코드 | `pages("g")` | `pages("w")` |
| 하는 일 | 북 열을 읽어 그림 | 숫자 저장 |

그래프 이름을 `C2H6 conversion - Ni NP` 에서 `C2H6 conversion` 으로 바꿔도 북시트와 섞이지 않는다. 매칭 문자열은 `book.name + sheet.name + book.lname` 이고, 대상은 워크북뿐이다.

한 북을 네 가지로 본 그래프다. 북이 네 개가 아니다. 지표마다 요약 그래프 1개와 아래 4개가 있다.

- Ni NP
- Ni SAC + Ni NP
- Ni SAC + Ni NP + Ce
- Ni NP + Ce

예: `C2H6 conversion - Ni NP` 는 그래프 Long Name. 숫자가 있는 북은 `C2H6conversiA` 또는 `C2H6conversiB` 의 `Sheet1` 이다. `CH4 %`, `CO2 conversion`, `H2 yield`, `CO yield`, `C2H4 %` 도 같은 네 벌이다.

## 3. A와 AB/B는 그래프와 데이터가 아니다

사용자가 A만 파일을 열면 그래프가 앞에 나왔고, B만 파일을 열면 북시트만 나왔다. 그래서 “Origin이 B 북에서 숫자를 뽑아 A 그래프에 넣는다”처럼 보였다. 파일은 그렇지 않다.

미리보기(실험 파일 아님, G: 반응 루트에 두지 말 것): `C:\Users\user\Desktop\Origin확인_20260909\`

- `20260909_A만.opju` — 워크북은 A 접미만 남김. 그래프 페이지는 지우지 않았다.
- `20260909_B만.opju` — 워크북은 AB/B만 남김.
- `20260909_AB둘다.opju` — 둘 다.

A만에서 본 창은 `Folder1/Folder1/Folder1` 의 `Graph10B` (`CO yield`)였다. 점은 없었다. B 쪽 북을 A만 파일에서 지워서, 그 북을 그리던 그래프가 빈 것이다. B만에서 본 창은 더 안쪽 폴더의 `C2H6conversiB` / `Sheet1` 이었다. 프로젝트 탐색기는 **지금 폴더의 창만** 보여 준다. 한쪽 목록만 보고 다른 쪽을 지운 것으로 보지 말 것.

연동은 같은 북의 열이다. `GetDatasetName` 형식은 `북짧은이름_열문자` 다. Origin은 숫자를 그래프에 복사해 두지 않는다.

- `Graph11A` (Long Name `CH4 %`, 폴더 `.../Folder1/Folder1`) → `CH4A_B`, `CH4A_C` … 북 `CH4A`
- `Graph11AB` (같은 Long Name, 더 안쪽 폴더) → `CH4AB_B`, `CH4AB_C` … 북 `CH4AB`
- `Graph1B` (`C2H6 conversion - Ni NP`) → `C2H6conversiB_B` 북 `C2H6conversiB`

`CH4A` 에 넣으면 `Graph11A` 와 A 폴더의 Ni NP 네 개만 다시 그려진다. `CH4AB` 와 `Graph11AB` 는 그대로다. 반대도 같다. B에 넣은 값이 A 북으로 동기화되지 않는다.

## 4. 폴더와 짧은 이름

140행짜리 잘못된 북을 지운 뒤, 같은 Long Name 이 114행 북 두 개로 남았다. 지운 북을 그리던 그래프는 점이 0개다. `Folder1` 의 `Graph7`–`Graph12`, `Folder1/Folder1/Folder1` 의 `Graph7B`–`Graph12B`. 이것도 지우지 말 것. 자동화는 `pages("w")` 만 보므로 빈 그래프는 쓰기를 막지 않는다.

| Long Name | A 폴더 `.../Folder1/Folder1` | 안쪽 폴더 `.../Folder1/Folder1/Folder1/Folder1` |
|-----------|------------------------------|--------------------------------------------------|
| CH4 % | `CH4A` | `CH4AB` |
| C2H4 % | `C2H4A` | `C2H4AB` |
| CO yield | `COyieldA` | `COyieldAB` |
| H2 yield | `H2yieldA` | `H2yieldAB` |
| C2H6 conversion | `C2H6conversiA` | `C2H6conversiB` |
| CO2 conversion | `CO2conversioA` | `CO2conversioB` |

`C2H6conversiB`, `CO2conversioB` 의 끝 `B` 는 사용자가 붙인 이름이 아니다. Origin 짧은 이름 길이 제한 때문에 `C2H6conversion` 복제가 `C2H6conversiA` / `C2H6conversiB` 로 잘린 것이다. 사용자가 말한 B 쪽이다. `CH4AB` 처럼 `AB` 로 끝난 것도 그 안쪽 폴더, 같은 쪽이다. A만 보고 B를 지우면 안쪽 그래프가 빈다.

시트 이름은 거의 `Sheet1` 이다. 중복은 시트 이름이 아니라 **워크북 Long Name** 이다. 숨은 시트 이름이 같아서가 아니다.

## 5. 행 수 게이트를 만든 이유

같은 Long Name 북에 날짜 열 `20260811 DRME(3%)@600°C Ni5/Ce5/Al2O3_OCM 장비` 가 140행과 114행으로 같이 있었다. 머리 값은 같고 끝 값이 달랐다. 사용자는 140행이 잘못된 데이터라고 했다. C2H6, CO2, H2, CO, CH4, C2H4 가 같은 증상이었다. 자동화가 같은 이름 북을 전부 쓰면 잘못된 열에도 새 시료가 들어간다.

그래서 그 140행 북은 백업 뒤 지웠다. 백업은 `C:\Users\user\Desktop\.cursor\gc-runtime-temp\opju-backup-20260917-102345`. 남은 쌍은 114행끼리였다.

행 수는 마지막 날짜 열(Comments 가 `YYYYMMDD` 로 시작)의 비어 있지 않은 칸 수다. Long Name 이 빈 북은 묶지 않는다. 그래프는 묶지 않는다.

- 행 수가 둘 이상이면 `duplicate_long_name` 으로 멈추고 저장하지 않는다. 화면 문구: 어느 쪽이 맞는 데이터인지 정하기 전에는 쓰지 않는다. 메일은 처리됨으로 표시하지 않는다. (**같은 pe_folder 안**에서만 비교 — §0)
- 행 수가 하나면 멈추지 않는다. 증거 단계 `duplicate_long_name_same_rows` 를 남기고, 북시트 양쪽에 쓴다. 경고 `duplicate_origin_books` 는 실패가 아니다. “동명 Origin 북 N개 — 전부 갱신” 이다.

## 6. 다시 확인할 때

Origin을 읽기 전용으로 연다. 저장하지 않는다. 사용자가 그 파일을 Origin에 열어 둔 상태면 열지 않는다.

1. `pages("w")` 의 `name`, `lname`, `pe.search(name)` 폴더.
2. `pages("g")` 의 `name`, `lname`, 폴더, `plot_list()` 의 `GetDatasetName`.
3. 데이터 이름이 `어느북_열` 인지 본다. A 그래프가 B 북을 가리키면 그때만 “B에서 A로”라고 말한다. 20260909 파일은 그렇지 않았다.
4. 같은 Long Name 워크북의 날짜 열 행 수를 비교한다. 다르면 쓰지 않는다. 같으면 워크북만 양쪽에 쓴다.

## 7. 하지 말 것

- A만 화면을 보고 “데이터는 그래프에 있다”, B만 화면을 보고 “그래프는 없다”고 한쪽을 삭제
- B 시트에 넣은 값이 A 북으로 복사된다고 가정
- 같은 Long Name 이라는 이유만으로 A 또는 AB/B 중 하나를 선택
- 그래프 Long Name (`C2H6 conversion - Ni NP` 등)에 값 넣기
- 미리보기 opju 를 G: 반응 루트에 두기
- 같은 반응 폴더명 max 만 보고 템플릿을 고르기 (교차 반응·메일 최신 무시)
- 140행/114행처럼 **같은 PE 폴더 안**에서 행 수가 다른데 임의로 한쪽만 골라 쓰기

## 8. 장비 접미사 — 2026-09-17부터 새 이름에 붙이지 않음

예전에는 GC에 따라 Origin Comments와 G: 폴더 끝에 붙였다.

| GC | 예전 접미사 |
|----|-------------|
| GC3 | `_OCM 장비` |
| GC2, GC1 | `_DRM 장비` |

지금은 붙이지 않는다. 예: `20260909 DRME(3%)@600°C Ni0.1/Ni5/Al2O3`. 계산에 어느 GC 교정을 쓸지는 그대로다. 이름에만 안 쓴다.

이미 붙은 폴더(`..._OCM 장비`)는 이름을 바꾸지 않고 그 폴더를 갱신한다. 접미사 없는 복사 폴더를 새로 만들지 않는다. 기존 열 Comments에 접미사가 있어도, 비교할 때 끝의 `_OCM 장비`/`_DRM 장비`는 떼고 같은 실험인지 본다.

## 9. LabTalk 한 줄 4,000자 미만

Origin에 보내는 LabTalk 한 줄은 4,000자 미만으로 쓴다. 더 길면 Origin이 꺼질 수 있다(2026-12-22). 긴 값 목록은 60개씩 나눈다. 상세: [`../ORIGIN_GUI_위탁.md`](../ORIGIN_GUI_위탁.md) §9-1.

## 10. 시간축·Excel 연결·Plot 선택 (2026-12-22)

- 실험마다 자기 시간 X 열. 시간 값은 **GC 엑셀에 찍힌 주입마다의 실제 시각**으로, 도구 `python -m data_pc_origin.time_axis "<원시 GC xlsx>" --rows <행 수> …`가 만든다(첫 점 = 2 × 간격, 이후 실제 경과 시간). 평균 간격을 손으로 계산하지 않는다. 그래프는 120 h까지만 표시(`set <plot> -e <도구가 찍은 120h_end_row>`). §9-2.
- Excel 값을 북에 **Paste Link로 넣지 않는다.** 연결이 템플릿 복사로 다음 opju에 퍼져, 열 때마다 Excel 확인 창·수 분 지연이 생긴다. 찾기: `python -m data_pc_origin.opju_links <opju>`, 제거: Remove Links(Excel(DDE) Links만). §9-3.
- 그래프 작업 뒤 Plot을 클릭해 다른 Plot이 흐려지는지 본다(원인 미확정 사례 있음). §9-4.
- 코드 밖(GUI·Command Window)으로 Origin을 다룰 때의 방법: §9-5.
