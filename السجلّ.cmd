@echo off
chcp 65001 >nul
rem مراقب سوريا: يفتح سجلّ الرفع (local\push.log) وسجلّ البحث الشهريّ (tools\discovery\monthly.log) في المفكّرة.
rem سجلّ جزء GitHub في تبويب Actions من المستودع: https://github.com/abomhmmod/syriawatch/actions
setlocal
set MISSING=0
if exist "%~dp0local\push.log" (start "" notepad.exe "%~dp0local\push.log") else (echo لا سجلّ رفعٍ بعد: local\push.log غير موجود. & set MISSING=1)
if exist "%~dp0tools\discovery\monthly.log" (start "" notepad.exe "%~dp0tools\discovery\monthly.log") else (echo لا سجلّ بحثٍ بعد: tools\discovery\monthly.log غير موجود. & set MISSING=1)
if %MISSING%==1 pause
