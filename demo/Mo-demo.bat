@echo off
setlocal
title IT3190 - Nhom 20 - Demo Streamlit
pushd "%~dp0" || exit /b 1

set "DEMO_PYTHON=.venv\Scripts\python.exe"
if not exist "%DEMO_PYTHON%" set "DEMO_PYTHON=..\.venv\Scripts\python.exe"
if not exist "%DEMO_PYTHON%" set "DEMO_PYTHON=..\..\..\.venv\Scripts\python.exe"
if not exist "%DEMO_PYTHON%" (
    echo Khong tim thay moi truong Python .venv. Xem README.txt de cai dat.
    pause
    popd
    exit /b 1
)

"%DEMO_PYTHON%" -m streamlit run streamlit_app.py --server.headless=false
set "DEMO_EXIT_CODE=%ERRORLEVEL%"
if not "%DEMO_EXIT_CODE%"=="0" (
    echo Demo dung voi ma loi %DEMO_EXIT_CODE%. Xem thong bao phia tren va README.txt.
    pause
)

popd
exit /b %DEMO_EXIT_CODE%
