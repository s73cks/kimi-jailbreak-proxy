# Start jbproxy with config.json (OpenRouter / Kimi K3.2 Flash)
$ErrorActionPreference = "Stop"
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$env:PYTHONIOENCODING = "utf-8"
$cfg = if ($env:JB_PROXY_CONFIG) { $env:JB_PROXY_CONFIG } else { Join-Path $dir "config.json" }
python (Join-Path $dir "jbproxy.py") --config $cfg @args
