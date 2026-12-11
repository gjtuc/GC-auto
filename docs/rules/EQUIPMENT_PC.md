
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
