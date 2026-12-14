# -*- coding: utf-8 -*-
"""
gc_profiles.py — GC4(구 GC1) / GC2 / GC3 **장비 PC**별 출력 폴더·핫스팟·모드

=============================================================================
[PC 명칭 — 오해 금지]  docs/PC_NAMING.md
=============================================================================

  이 모듈은 **장비 PC에서만** gc_automation.py 가 사용합니다.
  은규 PC / 차헌 PC(데이터 PC)에서는 import 되지 않습니다.

  | 연구원 | 장비 PC (본 모듈)        | 데이터 PC (별도)     |
  |--------|--------------------------|----------------------|
  | 은규   | **GC4** 장비 PC (구 GC1) | 은규 PC              |
  | 차헌   | GC2/GC3 장비 PC          | 차헌 PC              |

  **이름만 변경:** Autochro 장비는 자리 이동으로 GC1→GC4. PC·파이프라인 동일.
  코드 토큰 ``gc1``/``gc4`` 동의어 — ``gc_identity.py``.

  **폴더 이름만으로 PC 종류를 구분합니다 (machine_profile 과 무관):**
    Desktop\\박은규\\  → GC4 **장비** (은규 PC 아님)  ※코드 id 레거시 gc1
    Desktop\\KCH\\     → GC2/GC3 **장비** (차헌 PC 아님)
    Desktop\\.cursor\\ → 은규 PC 또는 차헌 PC (촉매 반응 계산.py)

  같은 물리 PC에 박은규·KCH 폴더가 둘 다 있으면 **env 탐색 순서**에 따라
  gc4/gc2가 달라질 수 있으므로, 장비 PC에는 해당 인스턴스 env 하나만 두세요.

=============================================================================
[env 경로 요약]
=============================================================================

  | 장비 | env 경로                         | GC_INSTANCE | 핫스팟             |
  |------|----------------------------------|-------------|--------------------|
  | GC4  | Desktop\\박은규\\_GC자동화\\gc_automation.env | gc4 (또는 레거시 gc1) | iPhone |
  | GC2  | ChemStation\\1\\KCH\\gc_automation.env (2026-12~, 환경변수 EXCEL_OUTPUT_DIR) | gc2 | iptime / iptime 2 / iptime_5G |
  | GC3  | Desktop\\KCH\\gc_automation.env    | gc3         | iptime / iptime 2 / iptime_5G |

  GC4 → gc_autochro + gc_gc1 (PDF)  ※모듈 파일명 유지
  GC2 → gc_chemstation (8860 acam)
  GC3 → gc_chem32 (Report.txt)

=============================================================================
[resolve_profile() 탐색 순서]
=============================================================================

  1) 환경변수 GC_INSTANCE / EXCEL_OUTPUT_DIR (env 로드 후)
  2) Desktop\\박은규\\_GC자동화\\gc_automation.env (또는 루트 레거시) → GC4 장비
  3) Desktop\\KCH\\gc_automation.env 존재 → GC2 또는 GC3 (env의 GC_INSTANCE)
  3b) C:\\Users\\Public\\Documents\\ChemStation\\1\\KCH\\gc_automation.env (GC2, 2026-12~)
      — 정식은 1) 의 사용자 환경변수 EXCEL_OUTPUT_DIR. 이건 환경변수가 안 보이는 창 대비.
  4) PROFILE_DEFAULTS 기본값 (gc2 쪽)

  확인: python gc_automation.py --show-profile

  PC 식별 JSON (선택): Desktop\\박은규 또는 KCH\\machine_profile.json
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from typing import Iterable, List, Optional

from gc_config import DEFAULT_CHEMSTATION_DATA, DEFAULT_GC3_DATA, EXCEL_OUTPUT_DIR, REQUIRED_HOTSPOT_SSID
from gc_identity import (
    AUTOCHRO_CANONICAL_CODE,
    is_autochro_instance,
    is_autochro_mode,
)
from gc_wifi import format_required_ssids_label

DESKTOP = os.path.join(os.path.expanduser("~"), "Desktop")
# GC4 **장비** PC 기본 출력 (Autochro PDF·xlsx). 「은규 PC」= Desktop\.cursor 와 다름.
DEFAULT_GC1_OUTPUT = os.path.join(DESKTOP, "박은규")
# GC2/GC3 **장비** PC 기본 출력. 「차헌 PC」= Desktop\.cursor 와 다름.
DEFAULT_GC2_OUTPUT = EXCEL_OUTPUT_DIR
# GC2 장비 PC 는 2026-12 부터 KCH 를 ChemStation 폴더 옆으로 옮김
# (C:\Users\Public\Documents\ChemStation\1\KCH). 정식 경로는 사용자 환경변수
# EXCEL_OUTPUT_DIR 이고, 이 상수는 환경변수가 아직 안 보이는 프로세스용 예비 후보.
# 여기에 gc_automation.env 가 있을 때만 쓰므로 다른 PC(GC3·GC4·데이터 PC)에는 영향 없음.
GC2_CHEMSTATION_KCH = os.path.join(os.path.dirname(DEFAULT_CHEMSTATION_DATA), "KCH")

# GC4 장비 PC: 실험 데이터(xlsx·pdf)와 자동화 파일 분리 (폴더명 레거시 유지)
GC1_RUNTIME_SUBDIR_DEFAULT = "_GC자동화"

_AUTOCHRO_PROFILE = {
    "output_dir": DEFAULT_GC1_OUTPUT,
    "hotspot": "iPhone",
    "chemstation_mode": "gc1",  # 파이프라인 분기용 레거시 코드; env 는 gc4 권장
}

PROFILE_DEFAULTS = {
    # gc1 / gc4 — GC4 장비 PC (은규 Autochro). 구칭 GC1. 데이터 처리는 은규 PC.
    "gc1": dict(_AUTOCHRO_PROFILE),
    "gc4": dict(_AUTOCHRO_PROFILE),
    # gc2 — GC2 장비 PC (차헌). acam. 계산·Origin은 차헌 PC.
    "gc2": {
        "output_dir": DEFAULT_GC2_OUTPUT,
        "hotspot": REQUIRED_HOTSPOT_SSID,
        "chemstation_mode": "8860",
    },
    # gc3 — GC3 장비 PC (차헌). Chem32. env에서 GC_INSTANCE=gc3.
    "gc3": {
        "output_dir": DEFAULT_GC2_OUTPUT,
        "hotspot": REQUIRED_HOTSPOT_SSID,
        "chemstation_mode": "chem32",
    },
}


@dataclass(frozen=True)
class ResolvedProfile:
    gc_instance: str
    excel_output_dir: str
    required_ssid: str
    chemstation_mode: str
    env_file: Optional[str] = None


def script_dir() -> str:
    return os.path.dirname(os.path.abspath(__file__))


def _dedupe_paths(paths: Iterable[str]) -> List[str]:
    seen = set()
    out: List[str] = []
    for raw in paths:
        path = os.path.normpath(os.path.expanduser(raw))
        if path not in seen:
            seen.add(path)
            out.append(path)
    return out


def candidate_env_dirs(base_script_dir: str) -> List[str]:
    """gc_automation.env 탐색 순서 (첫 번째로 찾은 파일을 bootstrap_env 가 로드).

    박은규 → GC1 장비 PC, KCH → GC2/GC3 장비 PC.
    Desktop\\.cursor\\gc_automation.env 는 **데이터 PC(은규/차헌 PC)** 용이므로 여기서는 찾지 않음.
    """
    dirs: List[str] = []

    explicit = os.getenv("EXCEL_OUTPUT_DIR", "").strip()
    if explicit:
        dirs.append(explicit)

    for folder_name in ("박은규", "KCH"):
        path = os.path.join(DESKTOP, folder_name)
        search_bases = [path]
        if folder_name == "박은규":
            search_bases.insert(0, os.path.join(path, gc_runtime_subdir_name()))
        for base in search_bases:
            env_path = os.path.join(base, "gc_automation.env")
            if os.path.isfile(env_path):
                dirs.append(path)
                break

    # GC2: 바탕화면 KCH 가 없고 ChemStation 옆 KCH 에 env 가 있으면 그쪽 (환경변수 없는 프로세스 대비)
    if os.path.isfile(os.path.join(GC2_CHEMSTATION_KCH, "gc_automation.env")):
        dirs.append(GC2_CHEMSTATION_KCH)

    dirs.extend([DEFAULT_GC1_OUTPUT, DEFAULT_GC2_OUTPUT, base_script_dir])
    return _dedupe_paths(dirs)


def _load_env_file(path: str) -> bool:
    try:
        from dotenv import load_dotenv
    except ImportError:
        print("[오류] python-dotenv 미설치: pip install python-dotenv")
        return False
    load_dotenv(path, override=False)
    return True


def bootstrap_env(base_script_dir: str) -> tuple[str, Optional[str]]:
    """첫 번째 env 파일을 로드하고 출력 폴더 경로를 반환."""
    loaded_from: Optional[str] = None
    for data_root in candidate_env_dirs(base_script_dir):
        search_bases = [data_root]
        if os.path.basename(data_root) == "박은규":
            search_bases.insert(0, os.path.join(data_root, gc_runtime_subdir_name()))
        for base in search_bases:
            for name in (".env", "gc_automation.env"):
                path = os.path.join(base, name)
                if os.path.isfile(path):
                    _load_env_file(path)
                    loaded_from = path
                    break
            if loaded_from:
                break
        if loaded_from:
            break
    return resolve_excel_output_dir(base_script_dir, loaded_from), loaded_from


def resolve_excel_output_dir(base_script_dir: str, loaded_env_file: Optional[str] = None) -> str:
    explicit = os.getenv("EXCEL_OUTPUT_DIR", "").strip()
    if explicit:
        return os.path.normpath(os.path.expanduser(explicit))
    if loaded_env_file:
        return _excel_root_from_env_path(loaded_env_file)
    instance = os.getenv("GC_INSTANCE", "").strip().lower()
    if is_autochro_instance(instance):
        return DEFAULT_GC1_OUTPUT
    return DEFAULT_GC2_OUTPUT


def resolve_gc_instance() -> str:
    """GC_INSTANCE 미설정 시 출력 폴더 basename 으로 gc4/gc2 추정.

    basename 이 '박은규' 이면 GC4 **장비** PC (구 GC1). 'KCH' 이면 GC2/GC3.
    env ``gc1`` 도 유효(레거시). 신규는 ``gc4`` 권장.
  """
    instance = os.getenv("GC_INSTANCE", "").strip().lower()
    if instance in PROFILE_DEFAULTS:
        return instance
    output_dir = os.getenv("EXCEL_OUTPUT_DIR", "").strip()
    if output_dir.replace("\\", "/").endswith("/박은규") or output_dir.endswith("박은규"):
        return "gc4"
    if os.path.basename(resolve_excel_output_dir(script_dir())) == "박은규":
        return "gc4"
    return "gc2"


def gc_runtime_subdir_name() -> str:
    """GC4 자동화·watch·env 하위 폴더명 (env ``GC_RUNTIME_SUBDIR`` 로 변경 가능)."""
    raw = os.getenv("GC_RUNTIME_SUBDIR", GC1_RUNTIME_SUBDIR_DEFAULT).strip()
    return raw or GC1_RUNTIME_SUBDIR_DEFAULT


def _excel_root_from_env_path(env_path: str) -> str:
    """env 가 ``_GC자동화\\gc_automation.env`` 에 있어도 데이터 루트는 ``박은규``."""
    parent = os.path.normpath(os.path.dirname(os.path.abspath(env_path)))
    if os.path.basename(parent) == gc_runtime_subdir_name():
        return os.path.dirname(parent)
    return parent


def gc_runtime_dir(excel_output_dir: str, *, gc_instance: str | None = None) -> str:
    """
    GC4: ``Desktop\\박은규\\_GC자동화`` — watch·env·로그·Cursor 연동.
    GC2/GC3: ``excel_output_dir`` 그대로.
    """
    inst = (gc_instance or resolve_gc_instance()).strip().lower()
    if not is_autochro_instance(inst):
        return os.path.normpath(excel_output_dir)
    return os.path.normpath(os.path.join(excel_output_dir, gc_runtime_subdir_name()))


def migrate_gc1_runtime_layout(excel_output_dir: str) -> int:
    """GC4(구 GC1) 자동화 파일을 ``_GC자동화`` 로 이동 (xlsx·pdf 는 루트 유지)."""
    import glob
    import shutil

    if not is_autochro_instance(resolve_gc_instance()):
        return 0
    data_root = os.path.normpath(excel_output_dir)
    runtime = gc_runtime_dir(data_root, gc_instance=AUTOCHRO_CANONICAL_CODE)
    os.makedirs(runtime, exist_ok=True)
    moved = 0
    for name in (
        ".gc_send_state.json",
        ".gc_watch_status.json",
        ".gc_watch.pid",
        "GC_감시_상태.txt",
        "GC_오류_최근.txt",
        "gc_automation.env",
        "gc_run_log.txt",
        "machine_profile.json",
        ".gc_error_handler_run.log",
        ".gc_error_handler_state.json",
        ".gc_error_log.jsonl",
        ".gc_error_pending.json",
        ".gc_hotspot_agent_state.json",
        ".gc_hotspot_agent_pending.json",
        ".gc_hotspot_agent_run.log",
        ".gc_watch_activity.log",
        "gc_wifi_autoconnect.log",
    ):
        src = os.path.join(data_root, name)
        dst = os.path.join(runtime, name)
        if not os.path.isfile(src):
            continue
        if os.path.isfile(dst):
            try:
                os.remove(src)
                moved += 1
            except OSError:
                pass
            continue
        try:
            shutil.move(src, dst)
            moved += 1
        except OSError:
            pass
    for pattern in ("GC_대기_*.txt", "GC_중지_*.txt", "[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9].txt"):
        for src in glob.glob(os.path.join(data_root, pattern)):
            dst = os.path.join(runtime, os.path.basename(src))
            if os.path.isfile(dst):
                try:
                    os.remove(src)
                    moved += 1
                except OSError:
                    pass
            elif os.path.isfile(src):
                try:
                    shutil.move(src, dst)
                    moved += 1
                except OSError:
                    pass
    for name in os.listdir(data_root):
        if name.startswith("GC1_") and name.lower().endswith(".bat"):
            src = os.path.join(data_root, name)
            dst = os.path.join(runtime, name)
            if not os.path.isfile(src):
                continue
            if os.path.isfile(dst):
                try:
                    os.remove(src)
                    moved += 1
                except OSError:
                    pass
            else:
                try:
                    shutil.move(src, dst)
                    moved += 1
                except OSError:
                    pass
    sys_dir = os.path.join(data_root, "_system")
    if os.path.isdir(sys_dir) and not os.path.isdir(os.path.join(runtime, "_system")):
        try:
            shutil.move(sys_dir, os.path.join(runtime, "_system"))
            moved += 1
        except OSError:
            pass
    for extra_name in ("GC1_baseline_chemstation-gc-automation.zip", "GC2_핸드오프.md"):
        src = os.path.join(data_root, extra_name)
        dst = os.path.join(runtime, extra_name)
        if os.path.isfile(src):
            if os.path.isfile(dst):
                try:
                    os.remove(src)
                    moved += 1
                except OSError:
                    pass
            else:
                try:
                    shutil.move(src, dst)
                    moved += 1
                except OSError:
                    pass
    moved += _migrate_gc1_stray_desktop_kch(runtime)
    moved += _migrate_gc1_stray_desktop_cursor(runtime)
    return moved


def _desktop_kch_dir() -> str:
    return os.path.normpath(os.path.join(os.path.expanduser("~"), "Desktop", "KCH"))


def _desktop_cursor_dir() -> str:
    return os.path.normpath(os.path.join(os.path.expanduser("~"), "Desktop", ".cursor"))


def _merge_or_move_file(src: str, dst: str) -> bool:
    """GC1: 바탕화면 KCH 잔여 로그 등을 ``_GC자동화`` 로 합침."""
    import shutil

    if not os.path.isfile(src):
        return False
    if os.path.normcase(os.path.abspath(src)) == os.path.normcase(os.path.abspath(dst)):
        return False
    if os.path.isfile(dst):
        try:
            with open(dst, "a", encoding="utf-8", errors="replace") as out_f:
                out_f.write("\n")
                with open(src, encoding="utf-8", errors="replace") as in_f:
                    out_f.write(in_f.read())
            os.remove(src)
            return True
        except OSError:
            return False
    try:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.move(src, dst)
        return True
    except OSError:
        return False


def _migrate_gc1_stray_desktop_kch(runtime: str) -> int:
    """
  GC1 PC에만: ``Desktop\\KCH`` 는 GC2/GC3용이라 은규가 보면 혼란.
  env 미로드 등으로 생긴 로그·잔여 파일을 ``_GC자동화`` 로 옮기고 빈 폴더 삭제.
    """
    return _migrate_gc1_stray_desktop_folder(_desktop_kch_dir(), runtime)


def _migrate_gc1_stray_desktop_cursor(runtime: str) -> int:
    """
    GC1 PC: ``Desktop\\.cursor`` 는 데이터 PC(은규/차헌)용.
    실수로 복사된 env·촉매 반응 계산.py 등을 ``_GC자동화`` 로 옮기고 빈 폴더 삭제.
    """
    return _migrate_gc1_stray_desktop_folder(_desktop_cursor_dir(), runtime)


def _migrate_gc1_stray_desktop_folder(src_dir: str, runtime: str) -> int:
    """GC1: 바탕화면 잔여 폴더(KCH·.cursor) 내용을 ``_GC자동화`` 로 합침."""
    import shutil

    src = os.path.normpath(src_dir)
    runtime = os.path.normpath(runtime)
    if not os.path.isdir(src):
        return 0
    if os.path.normcase(os.path.abspath(src)) == os.path.normcase(os.path.abspath(runtime)):
        return 0
    moved = 0
    try:
        names = list(os.listdir(src))
    except OSError:
        return 0
    for name in names:
        src_path = os.path.join(src, name)
        dst_path = os.path.join(runtime, name)
        if os.path.isdir(src_path):
            if os.path.isdir(dst_path):
                for sub in os.listdir(src_path):
                    sub_src = os.path.join(src_path, sub)
                    sub_dst = os.path.join(dst_path, sub)
                    if os.path.isfile(sub_src) and _merge_or_move_file(sub_src, sub_dst):
                        moved += 1
                    elif os.path.isdir(sub_src) and not os.path.exists(sub_dst):
                        try:
                            shutil.move(sub_src, sub_dst)
                            moved += 1
                        except OSError:
                            pass
                try:
                    if not os.listdir(src_path):
                        os.rmdir(src_path)
                except OSError:
                    pass
            else:
                try:
                    shutil.move(src_path, dst_path)
                    moved += 1
                except OSError:
                    pass
            continue
        if os.path.isfile(src_path):
            if os.path.isfile(dst_path) and name == "gc_automation.env":
                alt = os.path.join(runtime, "gc_automation.env.desktop_cursor")
                if _merge_or_move_file(src_path, alt):
                    moved += 1
            elif os.path.isfile(dst_path) and name == "machine_profile.json":
                alt = os.path.join(runtime, "machine_profile.data_pc.json")
                if _merge_or_move_file(src_path, alt):
                    moved += 1
            elif _merge_or_move_file(src_path, dst_path):
                moved += 1
    try:
        if not os.listdir(src):
            os.rmdir(src)
            moved += 1
    except OSError:
        pass
    return moved


def resolve_runtime_status_paths() -> dict[str, str]:
    """Env 로드 후 watch/status 경로 (GC4는 ``_GC자동화``)."""
    base = script_dir()
    output_dir, _ = bootstrap_env(base)
    return paths_for_output_dir(output_dir)


def resolve_required_hotspot(default: str = REQUIRED_HOTSPOT_SSID) -> str:
    for key in ("REQUIRED_HOTSPOT", "REQUIRED_HOTSPOT_SSID"):
        value = os.getenv(key, "").strip()
        if value:
            return value
    instance = resolve_gc_instance()
    return PROFILE_DEFAULTS.get(instance, PROFILE_DEFAULTS["gc2"])["hotspot"]


def resolve_chemstation_mode(default: str = "auto") -> str:
    env_mode = os.getenv("CHEMSTATION_MODE", "").strip().lower()
    if env_mode in ("chem32", "8860", "auto") or is_autochro_mode(env_mode):
        return env_mode
    instance = resolve_gc_instance()
    if instance in PROFILE_DEFAULTS:
        return PROFILE_DEFAULTS[instance]["chemstation_mode"]
    return default


def resolve_data_path(default: str = DEFAULT_CHEMSTATION_DATA) -> str:
    """GC_INSTANCE / env / 모드에 맞는 ChemStation·Chem32 Data 루트."""
    explicit = os.getenv("CHEMSTATION_DATA_PATH", "").strip() or os.getenv("DATA_PATH", "").strip()
    if explicit:
        return os.path.normpath(os.path.expanduser(explicit))
    instance = resolve_gc_instance()
    mode = resolve_chemstation_mode()
    if instance == "gc3" or mode == "chem32":
        return DEFAULT_GC3_DATA
    return default


def resolve_profile(base_script_dir: Optional[str] = None) -> ResolvedProfile:
    base = base_script_dir or script_dir()
    output_dir, env_file = bootstrap_env(base)
    instance = resolve_gc_instance()
    return ResolvedProfile(
        gc_instance=instance,
        excel_output_dir=output_dir,
        required_ssid=resolve_required_hotspot(),
        chemstation_mode=resolve_chemstation_mode(),
        env_file=env_file,
    )


def paths_for_output_dir(output_dir: str, *, gc_instance: str | None = None) -> dict[str, str]:
    inst = gc_instance or resolve_gc_instance()
    runtime = gc_runtime_dir(output_dir, gc_instance=inst)
    os.makedirs(runtime, exist_ok=True)
    return {
        "data_root": os.path.normpath(output_dir),
        "runtime_dir": runtime,
        "send_state": os.path.join(runtime, ".gc_send_state.json"),
        "watch_status_json": os.path.join(runtime, ".gc_watch_status.json"),
        "watch_status_txt": os.path.join(runtime, "GC_감시_상태.txt"),
        "watch_pid": os.path.join(runtime, ".gc_watch.pid"),
    }


def print_output_dir_for_bat() -> None:
    profile = resolve_profile()
    sys.stdout.write(profile.excel_output_dir)


def print_profile_summary(profile: ResolvedProfile) -> None:
    from gc_identity import display_name_for_instance, is_autochro_instance

    runtime = gc_runtime_dir(profile.excel_output_dir, gc_instance=profile.gc_instance)
    display = display_name_for_instance(profile.gc_instance)
    print("[GC 프로필]")
    print(f"  인스턴스      : {profile.gc_instance}", end="")
    if is_autochro_instance(profile.gc_instance):
        print(f"  ({display} 장비 PC, 구 GC1)")
    else:
        print()
    print(f"  데이터 폴더    : {profile.excel_output_dir}")
    if runtime != profile.excel_output_dir:
        print(f"  자동화 폴더    : {runtime}")
    print(f"  env 파일       : {profile.env_file or '(없음)'}")
    print(f"  핫스팟 SSID    : {format_required_ssids_label(profile.required_ssid)}")
    print(f"  ChemStation 모드: {profile.chemstation_mode}")
    print(f"  Data 경로      : {resolve_data_path()}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--print-output-dir":
        print_output_dir_for_bat()
    elif len(sys.argv) > 1 and sys.argv[1] == "--show-profile":
        print_profile_summary(resolve_profile())
    else:
        print_output_dir_for_bat()
