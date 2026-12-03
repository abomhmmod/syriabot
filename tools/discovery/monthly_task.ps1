# يسجّل المهمّة المجدولة «SyriaWatch Discovery»: كلّ يومٍ 12:00 وبعد الدخول بربع ساعة، وتعمل حين يتاح الحاسوب إن فاتها موعدها.
# monthly.py نفسه لا يعمل إلّا مرّةً كلّ 30 يومًا، ويُكمل جولةً انقطعت. ويزيل الاسم القديم «SyriaBot Monthly» إن وُجد (حتّى 2026-12-04).
# التشغيل: انقر الملفّ بيمين الفأرة ← Run with PowerShell. (يبقى الملفّ UTF-8 مع BOM وإلّا كُسرت عربيّته في Windows PowerShell.)
$py = Join-Path $env:WINDIR 'pyw.exe'
$dir = 'D:\Work\Bots\SyriaWatch\tools\discovery'
$action = New-ScheduledTaskAction -Execute $py -Argument ('-3 "' + $dir + '\monthly.py"') -WorkingDirectory $dir
$daily = New-ScheduledTaskTrigger -Daily -At 12:00
$logon = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$logon.Delay = 'PT15M'
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Hours 10) -MultipleInstances IgnoreNew
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Unregister-ScheduledTask -TaskName 'SyriaBot Monthly' -Confirm:$false -ErrorAction SilentlyContinue
Register-ScheduledTask -TaskName 'SyriaWatch Discovery' -Action $action -Trigger $daily, $logon -Settings $settings -Principal $principal `
    -Description 'مراقب سوريا: البحث الشهريّ عن مصادر رسميّة جديدة داخل تيليغرام وفيسبوك (tools\discovery\monthly.py)' -Force | Out-Null
Get-ScheduledTask 'SyriaWatch Discovery' | Select-Object TaskName, State
