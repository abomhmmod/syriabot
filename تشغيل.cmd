@echo off
chcp 65001 >nul
rem مراقب سوريا: يمكّن مهمّتي ويندوز «SyriaWatch Discovery» (البحث الشهريّ) و«SyriaWatch Push» (الرفع إلى Drive).
rem إن كانت مهمّة غير مسجّلة سجّلها بسكربتها. ولا يمسّ جزء GitHub ولا جزء Apps Script. إيقاف.cmd يعطّلهما.
setlocal
title مراقب سوريا - تشغيل مهمّتي ويندوز
call :task "SyriaWatch Discovery" "%~dp0tools\discovery\monthly_task.ps1"
call :task "SyriaWatch Push" "%~dp0tools\push_task.ps1"
echo.
echo انتهى. جزء GitHub (اللوحة والنشرة) وجزء Apps Script (السؤال والجواب) يعملان وحدهما من غير هذا الحاسوب.
pause
exit /b 0

:task
schtasks /query /tn %1 >nul 2>&1
if errorlevel 1 (
  echo المهمّة %~1 غير مسجّلة؛ أسجّلها الآن ...
  powershell -NoProfile -ExecutionPolicy Bypass -File %2
) else (
  schtasks /change /tn %1 /enable >nul && echo مُكّنت المهمّة %~1. || echo تعذّر تمكين المهمّة %~1.
)
exit /b 0
