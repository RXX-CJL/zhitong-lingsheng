@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion
cd /d "%~dp0"

rem ============================================================================
rem  ZhiTong LingSheng - Dev Env Start   (rewritten 2026-10-06 by DSH)
rem ----------------------------------------------------------------------------
rem  Why rewritten - three real problems found by actually testing:
rem
rem  1) Double-start hit the port. The old script started the backend blindly;
rem     if 8001 was already listening, uvicorn threw
rem     [Errno 10048] address already in use and the window vanished -
rem     it looked like "the script is broken". Now we PROBE the port first:
rem     if something is already listening we skip it and say so, so an
rem     already-running backend is never disturbed.
rem
rem  2) --reload fought the model loading. The old backend ran with --reload,
rem     so every backend edit restarted the whole process, and
rem     realtime_detector / ultralytics / torch module-level loading is heavy -
rem     demos suffered long stalls and zombie processes. Default is now
rem     NO --reload, matching the instance that was already running:
rem       python.exe -m uvicorn app:app --host 0.0.0.0 --port 8001
rem     LAN is the default; use start-all.bat --localhost for local-only mode.
rem
rem  3) node was not on PATH. This machine has node at E:\node.exe
rem     (non-standard). We now probe E:\node.exe -> where node.
rem
rem  NOTE: this file must stay ASCII-only. cmd.exe parses the whole script
rem  BEFORE chcp takes effect, so UTF-8/GBK Chinese comments break the parser
rem  (verified the hard way: "not recognized as an internal command").
rem  Chinese docs live in _STARTUP_GUIDE.md instead.
rem ============================================================================

echo =========================================
echo   ZhiTong LingSheng - Dev Env Start
echo   Project Dir: %~dp0
echo =========================================
echo.

set "WITH_RELOAD=0"
if /i "%~1"=="--reload" set "WITH_RELOAD=1"
if /i "%~2"=="--reload" set "WITH_RELOAD=1"

rem ---- Bind address ------------------------------------------------------------
rem  LAN is the default so the phone demo works after the normal one-click start.
rem  The phone demo works with the normal start-all.bat command.
rem  Use --localhost only when LAN access is explicitly unwanted.
rem  Windows Firewall may still block inbound 8001; see docs/MOBILE_DEMO.md.
set "BIND=0.0.0.0"
if /i "%~1"=="--localhost" set "BIND=127.0.0.1"
if /i "%~2"=="--localhost" set "BIND=127.0.0.1"
if /i "%~1"=="--lan" set "BIND=0.0.0.0"
if /i "%~2"=="--lan" set "BIND=0.0.0.0"

rem ============================================================================
rem  Backend tuning - set HERE so start-all.bat and restart-backend.bat agree.
rem ----------------------------------------------------------------------------
rem  Why these values (measured 2026-10-06, not guesses - see _PERF_FPS_verdict.md):
rem
rem   Problem: "detection boxes cannot keep up with the cars".
rem   Finding: end-to-end throughput was only ~1.8 fps (one frame = 480-560 ms),
rem            while model inference itself needs just 139 ms. Between two
rem            detections the video advances 0.30 s (6 frames at 20 fps), so the
rem            boxes only moved twice a second.
rem
rem   YOLO_IMGSZ=1280       see the note above the assignment below (2026-11-28:
rem                        raised from 640 for the 4096x2160 road video; on the
rem                        same 4K frame, 640 found 2 vehicles, 1280 found 10,
rem                        inference only 6.1 -> 15.9 ms).
rem   FRAME_RATE=12        detection budget. Measured 2026-11-18 on RTX 4060
rem                        with the 960 setting: 6 -> 4.85 fps, 12 -> 7.04 fps,
rem                        15 -> 3.9 fps, 20 -> 4.29 fps. Over ~12 the detection
rem                        thread and the MJPEG encoders start fighting each
rem                        other and throughput DROPS. 12 is the peak.
rem   YOLO_MODEL_SEQUENCE  DROP license_plate: its .pt file does NOT exist, so it
rem                        silently fell back to the COCO yolov8s model and
rem                        returned 12 garbage boxes per frame (fire hydrant,
rem                        potted plant, sports ball) while costing ~30 ms.
rem                        helmet + lane are KEPT on purpose (features must not
rem                        be traded away for speed).
rem   BOX_PREDICTION=1     between detections, extrapolate each box using the
rem                        vehicle's recent displacement so the boxes slide with
rem                        the cars instead of jumping. Display-only: it never
rem                        writes back to the tracker, so violation decisions and
rem                        speed measurement are unaffected. Set to 0 to disable.
rem
rem  To go back to the old behaviour: comment out these four lines.
rem ============================================================================
rem  YOLO_IMGSZ=1280 (2026-11-28, raised from 640 for 4K sources).
rem                     Same 4096x2160 frame: 640 found 2 vehicles, 960 found 7,
rem                     1280 found 10; inference 6.1 / 10.2 / 15.9 ms. The old
rem                     640 note applied to 1200x1100 crosswalk clips; for 4K
rem                     road video 640 drops most mid/far vehicles, which reads
rem                     as "cars without boxes". If the source goes back to
rem                     1080p / 1200-wide, 640-960 is enough.
set "TUNE_IMGSZ=1280"
set "TUNE_FRAME_RATE=12"
set "TUNE_MODEL_SEQUENCE=vehicle,traffic_light,helmet,lane"
set "TUNE_BOX_PREDICTION=1"

rem ---- Python interpreter (2026-11-07: Python312 is FIRST, by design) --------
rem  carla ships only as a cp312 wheel, so the backend must run on 3.12 for the
rem  CARLA routes to work at all. Measured 2026-11-07 on the same frame:
rem  ultralytics 8.4.35 (3.12) matches 8.4.103 (3.11) detection-for-detection,
rem  and opencv 4.10 (3.12) actually FIXES a crash that 5.0 (3.11) causes in
rem  LaneDetector (HoughLinesP changed shape). See restart-backend.bat for detail.
rem  Override with ZHITONG_PY=<full path to python.exe>.
set "PYEXE="
if defined ZHITONG_PY set "PYEXE=%ZHITONG_PY%"
if not defined PYEXE if exist "C:\Users\ROG\AppData\Local\Programs\Python\Python312\python.exe" set "PYEXE=C:\Users\ROG\AppData\Local\Programs\Python\Python312\python.exe"
if not defined PYEXE if exist "C:\miniconda\envs\zhitong-gpu\python.exe" set "PYEXE=C:\miniconda\envs\zhitong-gpu\python.exe"
if not defined PYEXE for /f "delims=" %%i in ('where python 2^>nul') do if not defined PYEXE set "PYEXE=%%i"
if not defined PYEXE set "PYEXE=py -3"

rem ---- Node (this machine: E:\node.exe) ----
set "NODEEXE="
if exist "E:\node.exe" set "NODEEXE=E:\node.exe"
if not defined NODEEXE for /f "delims=" %%i in ('where node 2^>nul') do if not defined NODEEXE set "NODEEXE=%%i"

echo   Python : %PYEXE%
if defined NODEEXE (echo   Node   : %NODEEXE%) else (echo   Node   : NOT FOUND - frontend cannot start)
if "%WITH_RELOAD%"=="1" (echo   Reload : ON) else (echo   Reload : OFF  [use restart-backend.bat after backend edits])
if "%BIND%"=="0.0.0.0" (echo   Bind   : 0.0.0.0  [LAN mode - phones can connect]) else (echo   Bind   : 127.0.0.1  [local only - add --lan for the phone demo])
echo   Tuning : imgsz=%TUNE_IMGSZ%  frame_rate=%TUNE_FRAME_RATE%  box_prediction=%TUNE_BOX_PREDICTION%
echo            models=%TUNE_MODEL_SEQUENCE%
echo.

echo [1/4] Backend API (port 8001)
netstat -ano | findstr /r /c:"TCP.*:8001 .*LISTENING" >nul 2>&1
if not errorlevel 1 (
  rem A listener may still be bound to loopback from an older start-all run.
  rem If LAN is requested, detect that case and safely relaunch via the guarded
  rem restart script instead of silently reusing a phone-inaccessible backend.
  if "%BIND%"=="0.0.0.0" (
    powershell -NoProfile -Command "$a = @(Get-NetTCPConnection -LocalPort 8001 -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty LocalAddress -Unique); if ($a -contains '127.0.0.1' -or $a -contains '::1') { exit 2 } else { exit 0 }" >nul 2>&1
    if errorlevel 2 (
      echo   [RESTART] existing backend is loopback-only; switching it to LAN mode ...
      call "%~dp0restart-backend.bat" --lan --quiet
      if errorlevel 1 echo   [FAIL] automatic LAN restart failed. Run restart-backend.bat --lan manually.
    ) else (
      echo   [SKIP] port 8001 already listening with LAN access - reusing backend.
    )
  ) else (
    echo   [SKIP] port 8001 already listening - reusing the running backend.
  )
) else (
  if "%WITH_RELOAD%"=="1" (
    start "ZhiTong Backend API" cmd /k cd /d %~dp0 ^&^& set "PYTHONPATH=%~dp0api;%~dp0" ^&^& set "YOLO_IMGSZ=%TUNE_IMGSZ%" ^&^& set "FRAME_RATE=%TUNE_FRAME_RATE%" ^&^& set "YOLO_MODEL_SEQUENCE=%TUNE_MODEL_SEQUENCE%" ^&^& set "BOX_PREDICTION=%TUNE_BOX_PREDICTION%" ^&^& set "PADDLE_PDX_CACHE_HOME=%PADDLE_PDX_CACHE_HOME%" ^&^& set "PADDLE_PDX_ENABLE_MKLDNN_BYDEFAULT=%PADDLE_PDX_ENABLE_MKLDNN_BYDEFAULT%" ^&^& set "PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=%PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK%" ^&^& "%PYEXE%" -m uvicorn app:app --host %BIND% --port 8001 --reload
  ) else (
    start "ZhiTong Backend API" cmd /k cd /d %~dp0 ^&^& set "PYTHONPATH=%~dp0api;%~dp0" ^&^& set "YOLO_IMGSZ=%TUNE_IMGSZ%" ^&^& set "FRAME_RATE=%TUNE_FRAME_RATE%" ^&^& set "YOLO_MODEL_SEQUENCE=%TUNE_MODEL_SEQUENCE%" ^&^& set "BOX_PREDICTION=%TUNE_BOX_PREDICTION%" ^&^& set "PADDLE_PDX_CACHE_HOME=%PADDLE_PDX_CACHE_HOME%" ^&^& set "PADDLE_PDX_ENABLE_MKLDNN_BYDEFAULT=%PADDLE_PDX_ENABLE_MKLDNN_BYDEFAULT%" ^&^& set "PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=%PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK%" ^&^& "%PYEXE%" -m uvicorn app:app --host %BIND% --port 8001
  )
  echo   started, waiting 5s ...
  ping -n 6 127.0.0.1 >nul
)
echo.

echo [2/4] Web Admin (port 5173)
netstat -ano | findstr /r /c:"TCP.*:5173 .*LISTENING" >nul 2>&1
if not errorlevel 1 (
  echo   [SKIP] port 5173 already listening - frontend is already running.
) else (
  if not defined NODEEXE (
    echo   [FAIL] node not found. Install Node.js or put node.exe in E:\
  ) else (
    start "ZhiTong Web Admin" cmd /k cd /d %~dp0web-admin ^&^& set "PATH=E:\;%%PATH%%" ^&^& npm run dev
    echo   started, waiting 6s ...
    ping -n 7 127.0.0.1 >nul
  )
)
echo.

echo [3/4] Official Site (port 5174)
netstat -ano | findstr /r /c:"TCP.*:5174 .*LISTENING" >nul 2>&1
if not errorlevel 1 (
  echo   [SKIP] port 5174 already listening - site is already running.
) else (
  if not defined NODEEXE (
    echo   [FAIL] node not found. Site cannot start.
  ) else (
    start "ZhiTong Site" cmd /k cd /d %~dp0site ^&^& set "PATH=E:\;%%PATH%%" ^&^& npm run dev
    echo   started, waiting 6s ...
    ping -n 7 127.0.0.1 >nul
  )
)
echo.

echo [4/4] Waiting for backend /health (model load can take ~60s) ...
powershell -NoProfile -Command "$deadline=(Get-Date).AddSeconds(90); while((Get-Date) -lt $deadline){ try{ $r=Invoke-RestMethod -Uri 'http://127.0.0.1:8001/health' -TimeoutSec 2; if($r.status -eq 'healthy'){ exit 0 } }catch{}; Start-Sleep -Seconds 2 }; exit 1"
if errorlevel 1 (
  echo   [WARN] backend /health not ready after 90s - check the backend window.
) else (
  echo   backend /health OK.
)
echo.
echo Opening browser...
echo =========================================
echo   Startup Complete
echo   - Official Site : http://localhost:5174
echo   - Web Admin     : http://localhost:5173
echo   - API Docs      : http://127.0.0.1:8001/docs
echo   - Health        : http://127.0.0.1:8001/health
echo =========================================
echo.
echo Tips:
echo   - backend code changed  -^> run restart-backend.bat
echo   - frontend/site changed -^> nothing to do, vite hot-reloads
echo   - stop services         -^> close the black windows
echo.
start http://localhost:5174
start http://localhost:5173
pause
