
# GC 개시 요청 → force

사용자가 **맥락 없이** 진행만 요청하면 (코드 수정·설명·질문이 아님) **watch·핫스팟·메일 쿨다운 슬롯과 무관하게 force**로 전체 파이프라인을 실행한다.

## 개시로 볼 문구 (예)

- `시작`, `진행`, `go`, `동작`, `동작해`, `처리`, `처리해`, `작업해줘`, `실행`, `보내`, `start`, `run`, `force`
- 짧은 조합: `처리해 진행`, `동작 go`, `시작 동작 go`

## 개시가 **아닌** 경우

- `코드 수정해줘`, `watch 재시작`, `설명해`, 경로·파일·에러 등 **기술 맥락**이 섞인 메시지
- 판별: `gc_request.message_is_initiation()` / `python -c "from gc_request import message_is_initiation; print(...)"`

## 에이전트(Claude) 동작

**[LLM] 은규 PC 우선:** `%USERPROFILE%\gc-data-pc\` 가 있으면 **본 규칙 대신**
`docs/rules/EUNGYU_PC.md` 적용 — `촉매 반응 계산.py` 실행.  
`gc_automation.py` 는 **장비 PC 전용**, 은규 PC에서 실행 금지.

### GC4 장비 PC (구 GC1, Autochro)

실험실 자리만 GC1→**GC4**. 동일 PC·동일 Autochro. 표기·문서: `docs/PC_NAMING.md`.  
env `GC_INSTANCE=gc4` (또는 레거시 `gc1`).

### GC2 공유 (차완 / 차헌) — GC8860

한 GC2를 두 사용자가 씀. 수신 메일:

| 사용자 | 말 | MAIL_TO |
|--------|-----|---------|
| 차완 | `차완` | `yangcw0103@kier.re.kr` |
| 차헌 | `차헌` | `kimcha0809@naver.com` |

1. 사용자가 **「차완」또는「차헌」만** → `--user-message` 로 작업자 전환 (force 없음). watch도 즉시 그 메일 사용.
2. 개시 문구에 작업자가 있으면 (`차완 진행`, `차헌 작업해줘`) → 그대로 `--user-message` force.
3. 개시만 있고 작업자 없음 (`진행`, `작업해줘`) → `--user-message` 실행 후 **exit 3** 이면 **force 하지 말고** 「차완인가요, 차헌인가요?」한 번만 묻는다. 답을 받으면 `차완 진행` / `차헌 진행` 으로 재실행.
4. 되묻기 전에 추측으로 메일을 보내지 말 것.

#### GC2 평소 흐름 (2026-07~10 실제 운영 기준)

ChemStation Subdirectory 에 긴 이름·괄호를 넣으면 저장이 안 되고 `1` 로 돌아가므로, 사용자는 **짧은 날짜 폴더**(`YYYYMMDD`)를 만들고 **시료명은 따로** 알려 준다.

1. 「YYYYMMDD로 시퀀스 파일 만들었어」 → `Data\YYYYMMDD` 존재 확인 (아직 비어 있어도 정상).
2. 「시료 이름은 …, 차완/차헌에게 보내줘」 → `--user-message "차완"`(또는 `"차헌"`)로 작업자 전환 → watch 를 **시료명 + 그 폴더**로 다시 띄운다.
   ```powershell
   $py = "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe"
   $seq = 'C:\Users\Public\Documents\ChemStation\1\Data\YYYYMMDD'
   Start-Process $py "gc_automation.py --watch --sample-name `"<시료명>`" --sequence-folder `"$seq`"" -WindowStyle Hidden
   ```
   이후 `.gc_watch_status.json`, `.gc_operator.json` 확인.
3. 「시작했어」 → 그 폴더에 주입(F-*.D)이 생겼는지 확인. 필요하면 같은 `--sample-name`·`--sequence-folder` 로 force.
4. 「실험 종료했어」 → 같은 시료명·폴더로 최종 force (엑셀 덮어쓰기 + 메일).

주의 (실제로 일어난 일):

- `--sample-name` 만 주면 폴더는 **가장 최근 F- 주입이 있는 Data 폴더**로 자동 선택된다. 새 폴더에 주입이 아직 없으면 **이전 실험 데이터가 새 시료명으로** 메일이 나간다. 그래서 `--sequence-folder` 로 폴더를 같이 묶는다. 묶은 폴더가 비어 있으면 「피크 없음」으로 메일이 안 나가는 것이 정상.
- 시료명 없이 watch/force 를 띄우면 env `SAMPLE_NAME`(예전 값이 남아 있을 수 있음)이 쓰인다. GC2 에서는 항상 `--sample-name` 을 준다.
- 사용자가 「테스트용」이라고 한 시퀀스는 시료명·작업자를 받기 전까지 손대지 않는다. 「○○ 데이터는 건드리지 마」도 그대로 따른다.
- watch 재시작 시 종료는 CommandLine 에 `gc_automation` 이 있는 python 만. python 전체 종료 금지 (같은 PC의 다른 프로그램).
- 재부팅 뒤에는 watch 가 꺼져 있을 수 있다. 새 실험을 받기 전에 watch 상태·heartbeat(`바탕화면\KCH\MMDDHHmm.txt`, `gc_verify.bat`)를 먼저 확인한다.
- watch 가 오래 꺼져 있다가 다시 켤 때: `.gc_send_state.json` 의 마지막 처리 시점 이후 가장 최근 데이터가 **켜자마자 메일로 나갈 수 있다** (시료명이 없으면 env `SAMPLE_NAME` 이름으로). 이미 손으로 처리한 데이터라면, 켜기 전에 상태 파일을 백업하고 `gc_state.mark_sequence_processed()` 로 최신 acam 시각까지 처리됨 표시를 하거나, 새 실험의 `--sample-name`·`--sequence-folder` 를 지정해서 띄운다. 사용자 확인 후에만.
- 메일 자동 발송은 핫스팟(`REQUIRED_HOTSPOT`) 연결 중에만. 다른 Wi-Fi면 watch 는 `waiting_wifi` 로 기다린다.

### 공통 (장비 PC)

1. 사용자 메시지가 개시 문구면 **다른 작업보다 우선** force 실행 (**장비 PC만**). GC2는 위 공유 규칙 적용.
2. **GC4**(박은규 env, 구 GC1): repo에서 아래 실행 (핫스팟·Autochro·엑셀·메일, force 규칙).
   ```bat
   cd %USERPROFILE%\chemstation-gc-automation
   python gc_automation.py --user-message "<사용자 원문>"
   ```
   또는 바탕화면 `GC4_동작해줘.bat` (동일하게 `--request` → force).
3. exit 0 → 완료 보고만. exit 1 → watch/heartbeat 수리. exit 2 → 개시 아님, 일반 대화 계속. **exit 3 (GC2)** → 작업자(차완/차헌) 질문.
4. 개시 요청에 **시료 지정**이 있으면: `gc_동작해줘.bat --sample-name "..."` 또는 메시지에 `sample-name=...` 줄 추가.

## force 시 GC4 (구 GC1)

- Autochro PDF 재내보내기 + 파싱 + 엑셀 + 메일 (env의 NAVER/핫스팟 설정 사용)
- watch 세션·메일 쿨다운 슬롯·CRM-only 규칙 **적용 안 함**
