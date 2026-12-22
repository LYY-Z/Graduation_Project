# Starts run_formal.py detached from the calling session (parent = WMI service), so closing the session does not stop it.
#   powershell -File start_formal.ps1 -Python <venv python.exe> -Weights <dir> -Logs <dir> -Stage healthy|all
# Progress: <Logs>\driver.log and <Logs>\progress.json. Stop: taskkill /T /F /PID <pid printed below>.
# Resume after any interruption: run the same command again.
param([Parameter(Mandatory)][string]$Python, [Parameter(Mandatory)][string]$Weights, [Parameter(Mandatory)][string]$Logs,
      [Parameter(Mandatory)][ValidateSet("healthy", "all")][string]$Stage, [int]$Workers = 24)
$driver = Join-Path $PSScriptRoot "run_formal.py"
$cmd = "`"$Python`" `"$driver`" --weights `"$Weights`" --logs `"$Logs`" --stage $Stage --workers $Workers"
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd; CurrentDirectory = $PSScriptRoot }
"return code $($r.ReturnValue), pid $($r.ProcessId)"
