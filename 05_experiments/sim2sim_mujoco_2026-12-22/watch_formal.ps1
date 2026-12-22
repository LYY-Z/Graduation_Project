# Watchdog of the formal run. Start it detached:
#   powershell -File watch_formal.ps1 -Python <venv python.exe> -Weights <dir> -Logs <dir> -Detach
# If <Logs>\driver.log gets no new line for -StallMinutes (hung pool, crashed driver, reboot), the process tree is ended
# and the same command is started again (start_formal.ps1 resumes), at most -MaxRestarts times.
# Writes <Logs>\watchdog.log; <Logs>\DONE when the driver has finished, <Logs>\STOPPED when it gave up.
# Safe stop of everything: create the file <Logs>\STOP.
param([Parameter(Mandatory)][string]$Python, [Parameter(Mandatory)][string]$Weights, [Parameter(Mandatory)][string]$Logs,
      [int]$Workers = 17, [int]$StallMinutes = 30, [int]$MaxRestarts = 5, [switch]$Detach)
if ($Detach) {
    $cmd = "powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$PSCommandPath`" -Python `"$Python`" " +
           "-Weights `"$Weights`" -Logs `"$Logs`" -Workers $Workers -StallMinutes $StallMinutes -MaxRestarts $MaxRestarts"
    $r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd; CurrentDirectory = $PSScriptRoot }
    "watchdog return code $($r.ReturnValue), pid $($r.ProcessId)"
    return
}
$log = Join-Path $Logs "driver.log"
function Write-Watch([string]$s) { Add-Content -Path (Join-Path $Logs "watchdog.log") -Value ((Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz ") + $s) -Encoding utf8 }
function Get-Driver { Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
    Where-Object { $_.CommandLine -like "*run_formal.py*" -and $_.CommandLine -like "*$Logs*" } }
function Stop-Driver { foreach ($p in @(Get-Driver)) { & taskkill.exe /T /F /PID $p.ProcessId 2>$null | Out-Null } }
$restarts = 0
$since = Get-Date                                   # stall clock also restarts after each relaunch
Write-Watch "watching, pid $PID, stall $StallMinutes min, at most $MaxRestarts restarts"
while ($true) {
    if (Test-Path (Join-Path $Logs "STOP")) { Stop-Driver; Write-Watch "STOP file found: processes ended"; break }
    $alive = @(Get-Driver).Count -gt 0
    $last = [string](Get-Content -Path $log -Tail 1 -Encoding utf8)
    if (-not $alive) {
        if ($last -match "driver finished") {
            Set-Content -Path (Join-Path $Logs "DONE") -Value @((Get-Date -Format "yyyy-MM-dd HH:mm:ss zzz"), $last) -Encoding utf8
            Write-Watch "driver finished: DONE written"; break
        }
        if ($last -match "stopped: check the interface|stopped after two failures") {
            Set-Content -Path (Join-Path $Logs "STOPPED") -Value $last -Encoding utf8
            Write-Watch "driver stopped by itself (gate or repeated failure): not restarting"; break
        }
    }
    $idle = ((Get-Date) - (@((Get-Item $log).LastWriteTime, $since) | Sort-Object | Select-Object -Last 1)).TotalMinutes
    if ($idle -gt $StallMinutes) {
        if ($restarts -ge $MaxRestarts) {
            Stop-Driver
            Set-Content -Path (Join-Path $Logs "STOPPED") -Value "restart limit reached" -Encoding utf8
            Write-Watch "no new line for $StallMinutes min and restart limit reached: processes ended"; break
        }
        $restarts++
        Write-Watch "no new line for $([int]$idle) min (driver alive: $alive): restart $restarts of $MaxRestarts"
        Stop-Driver
        Start-Sleep -Seconds 10
        $out = & (Join-Path $PSScriptRoot "start_formal.ps1") -Python $Python -Weights $Weights -Logs $Logs -Stage all -Workers $Workers
        Write-Watch "restarted: $out"
        $since = Get-Date
    }
    Start-Sleep -Seconds 60
}
