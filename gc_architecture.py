# -*- coding: utf-8 -*-
"""
gc_architecture.py — GC 자동화 코드베이스 개요 (실행 코드 없음, LLM·신규 개발자용)

이 파일은 import 되지 않아도 됩니다. **목적·원리·파일 관계**만 문서화합니다.
구현 세부는 각 모듈 상단 docstring 을 참고하세요.

=============================================================================
[한 줄 요약]
=============================================================================

  GC2/GC3: ChemStation 데이터 → KCH 엑셀 → (핫스pot 시) 네이버 메일
  GC1:     Autochro UI → PDF → gc_gc1 파싱/trim → 엑셀 → (iPhone 핫스pot 시) 메일

  공통 CLI: gc_automation.py
  설정:     Desktop\\박은규\\_GC자동화\\gc_automation.env (GC1) / KCH 폴더\\... (GC2/GC3. GC2=ChemStation\\1\\KCH)
  GC1 데이터: xlsx·pdf 는 Desktop\\박은규 루트 — 자동화·watch·로그는 _GC자동화 (2026-06, deploy/GC1_FEAT_2026-06.md)

=============================================================================
[PC / 프로필]  gc_profiles.py
=============================================================================

  GC1  박은규  Desktop\\박은규 (+ _GC자동화)   REQUIRED_HOTSPOT=iPhone    CHEMSTATION_MODE=gc1
  GC2  kimcha  ChemStation\\1\\KCH iptime / iptime 2 / iptime_5G  8860 (acam)
  GC3  kimcha  Desktop\\KCH      iptime / iptime 2 / iptime_5G  chem32 (Report)

=============================================================================
[실행 모드 3가지]
=============================================================================

  1) watch (--watch, GC1_감시시작.bat)
     · GC1: 핫스pot **연결 edge** 세션당 1회
     · GC2/GC3: Wi-Fi 유지 중 poll + 메일 **1시간 쿨다운**(핫스pot 세션 무관)
     · GC1: **세션당 1회** PDF·엑셀·메일 (쿨다운 없음)
     · 순간 끊김 → 중복 방지용 debounce (GC1 90s, GC2/GC3 45s)

  2) force (--force, gc_동작해줘.bat, --request)
     · 핫스pot·메일 쿨다운 무시
     · GC1: Autochro PDF 재내보내기 + 전체 pipeline

  3) Cursor 개시 (--user-message "진행" 등)  gc_request.py
     · message_is_initiation() == True → force 와 동일 + heartbeat 검증
     · exit 0/1/2 → Cursor 후속 행동

=============================================================================
[GC1 end-to-end 데이터 흐름]
=============================================================================

  [Autochro CRM 갱신]
         ↓
  gc_autochro.run_autochro_export()  ← pywinauto UI 5단계
         ↓
  Desktop\\박은규\\*.pdf  (125p 등)
         ↓
  gc_gc1.parse_gc1_pdf_path()
    · overflow 페이지 병합
    · maybe_drop_last_incomplete_gc1_cycle (B 채널 전압선 길이)
    · trim_reduction_and_first_reaction
         ↓
  YYYYMMDD 시료명.xlsx  (FID/TCD, 「분석된 원소」열)
         ↓
  gc_mailer.send_email_via_smtp()  (NAVER_EMAIL → MAIL_TO)

=============================================================================
[주요 모듈 맵]
=============================================================================

  gc_automation.py   CLI 진입, watch/force/user-message 분기
  gc_watch.py        Wi-Fi tick, GC1 edge / GC2·GC3 poll
  gc_pipeline.py     run_processing_gc1 / chem32 / 8860
  gc_autochro.py     Autochro-3000 PDF UI 자동화
  gc_gc1.py          PDF 파싱, trim, cleanup, 엑셀
  gc_state.py        .gc_send_state.json (한도, pending 메일, mtime)
  gc_wifi.py         SSID, SMTP 게이트, check_runtime_gate
  gc_request.py      「시작」「go」 개시 문구 → force
  gc_mailer.py       네이버 SMTP
  gc_config.py       AppConfig, hotspot_reconnect_min_sec
  gc_profiles.py     GC1/GC2/GC3 env 탐색
  gc_status.py       MMDDHHmm.txt heartbeat

=============================================================================
[GC1 UI 자동화에서 자주 깨지는 경우]
=============================================================================

  · Autochro 창이 화면 밖 → AUTOCHRO_AUTO_POSITION, 상대 좌표 list/tree
  · Ctrl+A 실패 → 소유자 ID 열 드롭다운 → AUTOCHRO_LIST_NEUTRAL_X_FRAC
  · PDF 3페이지만 저장 → 위 Ctrl+A 문제
  · Hancom 창 잔류 → AUTOCHRO_HANCOM_WAIT_SEC
  · PDF 잠금 → GC1_PDF_READY_WAIT_SEC

=============================================================================
[상태 파일 위치]
=============================================================================

  Desktop\\박은규\\.gc_send_state.json
  Desktop\\박은규\\.gc_watch_status.json
  Desktop\\박은규\\GC_감시_상태.txt
  Desktop\\박은규\\MMDDHHmm.txt  (watch heartbeat. GC2/GC3 는 KCH 폴더\\MMDDHHmm.txt)

=============================================================================
[배포]
=============================================================================

  GC2 역배포 (통합 repo — GC1+GC2 코드 공존, GC1 삭제 금지):
    deploy\\GC2_baseline_chemstation-gc-automation.zip
    gc2_make_deploy_zip.bat
    deploy\\gc_automation.env.gc2  → KCH 폴더\\gc_automation.env (GC2/GC3 장비 PC)
    deploy\\gc_automation.env.gc1  → Desktop\\박은규\\... (GC1 장비 PC만)

  GC1 장비 PC 설치: 동일 zip 또는 gc1_make_deploy_zip.bat, 32-bit Python 권장

  GC2 Cursor 핸드오프: deploy\\GC2_핸드오프.md

=============================================================================
[GitHub 통합 repo — gjtuc/GC-auto]
=============================================================================

  모든 PC가 **같은 repo** 를 clone/pull 합니다. 코드는 클라우드, 설정은 로컬.

  git pull  … 작업 시작 (다른 PC 변경 반영) — Cursor sessionStart / gc_git_begin.bat
  git push  … 작업 끝 — Cursor stop hook / gc_git_push.bat

  자동 파이프라인: docs/GIT_AUTO_SYNC.md

  Git에 **넣지 않음**: gc_automation.env, machine_profile.json, KCH/inbox xlsx

  상세: docs/CODEBASE_GUIDE.md, deploy/ROADMAP.md

=============================================================================
[은규 PC / 차헌 PC — data_pc/촉매 반응 계산.py]  (장비 PC와 별개)
=============================================================================

  장비 PC gc_automation.py 가 보낸 **KCH 원본** 메일을 은규 PC 또는 차헌 PC가 수신·계산.

  1) IMAP → KCH/inbox
  2) Area → 수율/전환율 → KCH/processed
  3) G: 실험 폴더
  4) Origin .opju

  GC2/GC3 교정: USER SETTINGS (차헌 실측)
  GC1 교정:     USER SETTINGS GC1 블록 — **아직 실측 필요**

  설치: deploy/STEP3_data_pc.md
  자동 감시: deploy/DATA_PC_WATCH.md
    · data_pc_watch.py — Wi-Fi poll, 1h 쿨다운, G: 잠금 15min 재시도
    · data_pc_watchdog.py — Task Scheduler + pythonw 숨김 실행
    · 로그: %USERPROFILE%\\.cursor\\gc-runtime-temp\\data_pc_watch.log

=============================================================================
[PC 식별 — machine_profile.json]
=============================================================================

  Cursor/에이전트가 「장비 PC vs 은규 PC/차헌 PC」 구분할 때 참고.

  GC1 장비: Desktop\\박은규\\machine_profile.json  (로컬, Git 제외)
  템플릿:   deploy/machine_profile.template.gc1.json

  GC2/GC3 장비: KCH 폴더\\machine_profile.json
  템플릿:       deploy/machine_profile.template.gc2.json

  은규 PC / 차헌 PC: Desktop\\.cursor\\KCH\\machine_profile.json
  템플릿:            data_pc/KCH/machine_profile.template.json
  차헌 PC 참고:      deploy/machine_profile.reference.chaheon.json

=============================================================================
[GC2 추가 모듈 — 2026-06 merge]
=============================================================================

  gc_work_job.py   … 핫스팟 끊김 시 prepare→excel→mail 단계별 재개
  gc_watchdog.py   … watch heartbeat stale 시 watch 자동 재시작

=============================================================================
[GC1 추가 모듈]
=============================================================================

  gc_error_handler.py … watch 오류·stale heartbeat → 재시작, (선택) Cursor SDK

"""

# 이 모듈은 문서 전용입니다. 실행할 함수가 없습니다.
