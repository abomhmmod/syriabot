# يسجّل المهمّة المجدولة «SyriaWatch Push»: كلّ ساعة (وبعد الدخول بخمس دقائق) يرفع tools\push_private.py ما تغيّر من أرشيف
# المنشورات ودليل الحيّ إلى مجلّد البوت في Google Drive. الأداة نفسها لا ترفع أكثر من مرّةٍ في الساعة، وسجلّها local\push.log.
# التشغيل: انقر الملفّ بيمين الفأرة ← Run with PowerShell. (يبقى الملفّ UTF-8 مع BOM وإلّا كُسرت عربيّته في Windows PowerShell.)
$py = Join-Path $env:WINDIR 'pyw.exe'
$dir = 'D:\Work\Bots\SyriaWatch\tools'
$action = New-ScheduledTaskAction -Execute $py -Argument ('-3 "' + $dir + '\push_private.py"') -WorkingDirectory $dir
$hourly = New-ScheduledTaskTrigger -Once -At (Get-Date).Date.AddMinutes(20) -RepetitionInterval (New-TimeSpan -Hours 1)
$logon = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$logon.Delay = 'PT5M'
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 20) -MultipleInstances IgnoreNew
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName 'SyriaWatch Push' -Action $action -Trigger $hourly, $logon -Settings $settings -Principal $principal `
    -Description 'مراقب سوريا: رفع أرشيف المنشورات ودليل الحيّ إلى Drive كلّ ساعة (tools\push_private.py)' -Force | Out-Null
Get-ScheduledTask 'SyriaWatch Push' | Select-Object TaskName, State
