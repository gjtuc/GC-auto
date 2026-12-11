
# 차완 PC (데이터 PC) — Claude 진입

## 트리거

- 「차완 PC」「차완 PC야」「GC 작업해줘」「작업해줘」 (차완 PC 맥락)
- `gc-data-pc-chawan\KCH\machine_profile.json` · operator=차완

## 즉시 할 일

1. **`docs/차완PC_시작.md`** 읽기
2. `git pull` (chemstation-gc-automation)
3. Downloads — **3시간 이내** GC xlsx 자동 선택 규칙 적용
4. **`python scripts/run_gc_chawan.py`** 실행

### Downloads 파일 선택 (GC 작업 지시 시)

- GC2 KCH **xlsx** 형식만
- **현재 시각 − 3시간** 이내 수정된 파일만 후보
- 후보 중 **mtime 최신** 1개
- **3시간 이내 파일 없음** → 사용자에게 **어떤 파일로 할지 확인** (exit 3, 자동 진행 금지)
- `파일 (1).xlsx` 등 브라우저 중복 접미사 허용 → `(1)` 제거 후 처리
- 파일명 `_DRM 장비`, `_OCM 장비` 등 **장비 표시 제거** 후 폴더·Origin 이름 생성

수동: `python scripts/run_gc_chawan.py --file "경로\xxx.xlsx"`

## 정체성

**차완 PC** = Downloads xlsx → 계산 → `Desktop\kier\촉매 반응 결과` → Origin  
**GC8860** = ChemStation 장비 PC — **별도 PC**, `gc_automation.py`

## 경로

| 항목 | 경로 |
|------|------|
| script_dir | `%USERPROFILE%\gc-data-pc-chawan\` |
| DRE | `%USERPROFILE%\Desktop\kier\촉매 반응 결과\DRE` |
| Origin 시드 | `paths.origin_seed_dre` in machine_profile |

## 금지

- `gc_automation.py` 실행 (장비 PC)
- G: / SecuYouSB 설정
- IMAP / 메일 env commit
