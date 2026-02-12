$ErrorActionPreference = "Stop"
$root = $PSScriptRoot
$python = Join-Path $root ".venv\Scripts\python.exe"
$env:FFMPEG_PATH = "C:/Users/Gt_Soluções/AppData/Local/CapCut/Apps/5.3.0.1964/ffmpeg.exe"
$ffmpegDir = Split-Path $env:FFMPEG_PATH
$env:PATH = "$ffmpegDir;$env:PATH"
& $python -m uvicorn app.main:app --reload --port 8000
