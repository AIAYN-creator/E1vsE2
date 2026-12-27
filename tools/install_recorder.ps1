<#
.SYNOPSIS
    Deja tools/measure.py grabando por su cuenta en Windows, como tarea programada.

.DESCRIPTION
    Crea (o actualiza) la tarea "E1vsE2 grabador" del Programador de tareas, para el usuario
    actual y sin permisos de administrador. La tarea:

    - arranca el grabador al iniciar sesión, sin ventana (pythonw);
    - lo vuelve a lanzar cada 10 minutos si se ha parado; si ya está grabando, no abre otro;
    - sigue con el portátil desenchufado y no tiene límite de tiempo.

    Así no depende de tener abierta una terminal: sobrevive a reinicios, suspensiones y a que se
    cierre la aplicación desde la que se lanzó. Lo grabado va a data/mediciones/, como siempre.

.PARAMETER Quitar
    Para el grabador y borra la tarea.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File tools\install_recorder.ps1

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File tools\install_recorder.ps1 -Quitar
#>
param([switch]$Quitar)

$ErrorActionPreference = "Stop"
$name = "E1vsE2 grabador"
$repo = Split-Path -Parent $PSScriptRoot

if ($Quitar) {
    if (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue) {
        Stop-ScheduledTask -TaskName $name
        Unregister-ScheduledTask -TaskName $name -Confirm:$false
        Write-Output "Tarea `"$name`" borrada."
    } else {
        Write-Output "No hay ninguna tarea `"$name`"."
    }
    exit 0
}

$pythonw = Join-Path $repo ".venv\Scripts\pythonw.exe"
if (-not (Test-Path $pythonw)) {
    $found = Get-Command pythonw.exe -ErrorAction SilentlyContinue
    if (-not $found) { throw "No encuentro pythonw.exe: crea antes el entorno en .venv (ver docs/es/development.md)." }
    $pythonw = $found.Source
}

$action = New-ScheduledTaskAction -Execute $pythonw -Argument "tools\measure.py" -WorkingDirectory $repo
$atLogon = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$every10 = New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Minutes 10)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -StartWhenAvailable -DontStopOnIdleEnd
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

Register-ScheduledTask -TaskName $name -Force -Action $action -Trigger $atLogon, $every10 `
    -Settings $settings -Principal $principal `
    -Description "Graba los paneles de Empalme y las paradas cercanas (tools/measure.py en $repo)." | Out-Null
Start-ScheduledTask -TaskName $name
Write-Output "Tarea `"$name`" lista: graba en $repo\data\mediciones."
Write-Output "Para quitarla: powershell -ExecutionPolicy Bypass -File tools\install_recorder.ps1 -Quitar"
