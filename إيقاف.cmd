@echo off
chcp 65001 >nul
rem مراقب سوريا: يوقف مهمّتي ويندوز «SyriaWatch Discovery» و«SyriaWatch Push» (يعطّلهما وينهي ما يعمل منهما). تشغيل.cmd يعيدهما.
rem لا يوقف جزء GitHub (اللوحة والنشرة) ولا جزء Apps Script (السؤال والجواب)؛ إيقافهما مشروح في README.md.
setlocal
title مراقب سوريا - إيقاف مهمّتي ويندوز
call :task "SyriaWatch Discovery"
call :task "SyriaWatch Push"
echo.
echo أُوقفت مهمّتا ويندوز. جزء GitHub (اللوحة والنشرة) وجزء Apps Script (السؤال والجواب) ما زالا يعملان؛
echo إيقافهما مشروح في README.md تحت «كيف أشغّله وأوقفه».
pause
exit /b 0

:task
schtasks /query /tn %1 >nul 2>&1 || (echo المهمّة %~1 غير مسجّلة أصلًا. & exit /b 0)
schtasks /end /tn %1 >nul 2>&1
schtasks /change /tn %1 /disable >nul && echo عُطّلت المهمّة %~1. || echo تعذّر تعطيل المهمّة %~1.
exit /b 0
