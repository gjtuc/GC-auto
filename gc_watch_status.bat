@echo off
chcp 949 >nul
cd /d "%~dp0"
REM heartbeat: GC2/GC3 = KCH 폴더(2026-12~), 예전/설정에 따라 바탕화면. 둘 다 본다.
set "GC_OUT="
for /f "delims=" %%d in ('python "%~dp0gc_profiles.py" --print-output-dir') do set "GC_OUT=%%d"
set "DESKTOP=%USERPROFILE%\Desktop"
set "FOUND="

REM MMDDHHmm.txt 는 숫자 8자리만 (KCH 의 GC_감시_상태.txt 와 구분) — gc_status 로 찾는다
for /f "delims=" %%p in ('python -c "import gc_status as s; print(s.find_latest_desktop_heartbeat_file() or str())"') do set "FOUND=%%p"
if not defined FOUND if defined GC_OUT for %%f in ("%GC_OUT%\GC_중지_*.txt") do set "FOUND=%%f"
if not defined FOUND for %%f in ("%DESKTOP%\????????.txt") do set "FOUND=%%f"
if not defined FOUND for %%f in ("%DESKTOP%\GC_중지_*.txt") do set "FOUND=%%f"

if not defined FOUND (
    echo.
    echo  [안내] KCH 폴더·바탕화면에 감시 표시 파일이 없습니다.
    echo.
    echo  정상이면 KCH 폴더^(GC2/GC3^)에 이런 이름의 메모장 파일이 생깁니다:
    echo    06151429.txt  ^(6월 15일 14시 29분^)
    echo.
    echo  파일 이름이 1분마다 바뀌면 감시가 잘 돌아가는 것입니다.
    echo  지금 시각과 파일 이름이 2분 이상 차이나면 감시가 멈춘 것입니다.
    echo.
    echo  먼저 gc_start_watch.bat 을 실행하세요.
    echo.
    pause
    exit /b 1
)

start "" notepad "%FOUND%"
