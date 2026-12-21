# PC sync status (auto-generated - do not edit)

> Updated: 2026-12-22 04:06:48 | HEAD: `923bf59` | docs: plot-selection findings for the C2H6 and CO2 graphs (cause still open)

## Summary (see docs/SYNC_TRACKING.md for Korean)

| PC | role | last push (who @ when) | push | last pull (who @ when) | pull | status |
|----|------|-------------------------|------|-------------------------|------|--------|
| `DESKTOP-290TDT4` | data_pc | DESKTOP-290TDT4\User @ 2026-12-22T04:06:48+09:00 | `923bf59` | DESKTOP-290TDT4\User @ 2026-12-14T15:45:07+09:00 | `06b534c` | [WARN] need pull |
| `DESKTOP-BFMLJ9J` | data_pc_retired | DESKTOP-BFMLJ9J\user @ 2026-09-17T14:28:03+09:00 | `f4f4028` | DESKTOP-BFMLJ9J\user @ 2026-09-15T16:41:05+09:00 | `579a8e0` | [WARN] need pull |
| `DESKTOP-MBGSSME` | gc4_pc | DESKTOP-MBGSSME\User @ 2026-07-02T00:21:27+09:00 | `f21dd44` | DESKTOP-MBGSSME\은규 @ 2026-07-01T19:50:13+09:00 | `43419e8` | [WARN] need pull |
| `DESKTOP-N89C874` | data_pc | - | - | - | - | [MISSING] run gc_git_pull.bat once |
| `DESKTOP-XXXXXXX` | data_pc | - | - | - | - | [MISSING] run gc_git_pull.bat once |
| `GC8860` | gc2_pc | GC8860\차헌 @ 2026-08-17T21:11:02+09:00 | `1a2eefc` | GC8860\차헌 @ 2026-12-12T17:07:08+09:00 | `e36f6597` | [WARN] need pull |

## Commands
- Start work: `gc_git_pull.bat`
- Check only: `gc_git_status.bat`
- Per-PC log: `deploy/sync_registry/COMPUTERNAME.json`


## 필수 규칙 (모든 PC)

**다른 PC가 GitHub에 최신본을 올렸다면, 이 PC는 반드시 `gc_git_pull.bat`으로 받은 뒤에만 수정·push 하세요.**

| 순서 | 할 일 |
|------|--------|
| 1 | `gc_git_status.bat` 또는 `deploy/SYNC_STATUS.md` — 내 PC가 `[WARN] need pull` 인지 확인 |
| 2 | **`gc_git_pull.bat`** — GitHub 최신본 받기 |
| 3 | 코드 수정 |
| 4 | commit → push (또는 Agent 종료 시 auto push) |

**pull 없이 push하면:** 다른 PC에서 올린 수정이 **덮어씌워지거나** merge 충돌로 **최신 작업이 날아갈 수 있습니다.**  
`gc_git_push.bat`은 원격보다 뒤처져 있으면 push를 막고 pull을 안내합니다.

---

## 상태 표 (한글)

| 표시 | 의미 | 할 일 |
|------|------|--------|
| [OK] latest | 이 PC pull commit == repo 최신 HEAD | 작업 계속 |
| [WARN] need pull | 다른 PC가 push 함, 아직 pull 안 함 | **gc_git_pull.bat** |
| [PUSH] pushed only | push 기록만 있고 pull 기록 없음 | pull 한 번 |
| [MISSING] | EXPECTED_PCS 에만 있고 json 없음 | gc_git_pull.bat 1회 |
| [?] check | 수동 확인 | gc_git_status.bat |

## PC별 json 필드

- `last_push_at` / `last_push_by` / `last_push_commit` — 이 PC가 GitHub에 **올린** 시각·담당·commit
- `last_pull_at` / `last_pull_by` / `last_pull_commit` — 이 PC가 GitHub에서 **받은** 시각·담당·commit
- `history[]` — 최근 20건 (push/pull 이벤트)

상세: docs/SYNC_TRACKING.md
