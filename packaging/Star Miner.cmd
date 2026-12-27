@echo off
rem Starts Star Miner with the Python that lies next to it. Nothing is installed.
if not exist "%~dp0python\pythonw.exe" (
  chcp 65001 >nul
  echo Спочатку розпакуй архів: права кнопка миші, Extract All.
  echo First unpack the archive: right click, Extract All.
  pause
  exit /b 1
)
start "" /D "%~dp0." "%~dp0python\pythonw.exe" -s -E "%~dp0app\helper.py" %*
