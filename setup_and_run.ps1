# =============================================================
#  AI Voice Assistant - One-Shot Setup & Run (PowerShell)
#  For a NEW Windows machine where only this project folder
#  exists inside Downloads.
#
#  HOW TO USE (either way):
#    A) Paste this whole file's contents into a PowerShell window
#    B) Run:  powershell -ExecutionPolicy Bypass -File setup_and_run.ps1
#
#  It will: find/install Python -> build the venv -> install the
#  libraries -> save your Gemini key -> test the mic -> start the
#  assistant. Internet is required (winget + pip + speech service).
# =============================================================

# ---- 0. YOUR GEMINI API KEY - paste it between the quotes ----
$GEMINI_KEY = "AQ.Ab8RN6IKS2DRT2m1CLZWys47E3xYAdOYmzwep6I-3CpdIkRQ3Q"
# ---------------------------------------------------------------

# --- 1. Go to the project folder -------------------------------
$proj = Join-Path $HOME "Downloads\AI_Voice_Assistant"
if (-not (Test-Path $proj)) {
    Write-Host "Project folder not found: $proj" -ForegroundColor Red
    return
}
Set-Location $proj
Write-Host "[1/6] Project folder: $proj" -ForegroundColor Cyan

# --- 2. Find (or install) Python --------------------------------
$pyExe = $null
if (Get-Command py -ErrorAction SilentlyContinue) {
    $pyExe = "py"
} elseif (Test-Path "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe") {
    $pyExe = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    # Guard against the Microsoft Store alias stub (which prints a hint, not a version)
    $v = (& python --version 2>$null)
    if ("$v" -match "Python 3") { $pyExe = "python" }
}

if (-not $pyExe) {
    Write-Host "[2/6] Python not found - installing Python 3.12 with winget..." -ForegroundColor Yellow
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        Write-Host "winget is unavailable on this machine." -ForegroundColor Red
        Write-Host "Install Python from https://www.python.org/downloads/ (tick 'Add python.exe to PATH'), then run this script again." -ForegroundColor Red
        return
    }
    winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
    $pyExe = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
    if (-not (Test-Path $pyExe)) {
        Write-Host "Python was installed but is not visible yet. Close this window, open a NEW PowerShell window, and run this script again." -ForegroundColor Red
        return
    }
} else {
    Write-Host "[2/6] Python found: $pyExe" -ForegroundColor Cyan
}

# --- 3. Create the virtual environment --------------------------
if (-not (Test-Path ".\venv\Scripts\python.exe")) {
    Write-Host "[3/6] Creating virtual environment..." -ForegroundColor Yellow
    & $pyExe -m venv venv
} else {
    Write-Host "[3/6] Virtual environment already exists" -ForegroundColor Cyan
}
$vpy = ".\venv\Scripts\python.exe"

# --- 4. Install the libraries ------------------------------------
Write-Host "[4/6] Installing libraries (SpeechRecognition, PyAudio, google-genai, pywin32)..." -ForegroundColor Yellow
& $vpy -m pip install --upgrade pip --quiet
& $vpy -m pip install -r requirements.txt

# --- 5. Save the Gemini API key ----------------------------------
if ($GEMINI_KEY -and $GEMINI_KEY -notlike "*PASTE_YOUR*") {
    [Environment]::SetEnvironmentVariable("GEMINI_API_KEY", $GEMINI_KEY, "User")  # permanent
    $env:GEMINI_API_KEY = $GEMINI_KEY                                             # this session
    Write-Host "[5/6] Gemini key saved permanently (user environment variable)" -ForegroundColor Green
} elseif ($env:GEMINI_API_KEY) {
    Write-Host "[5/6] Gemini key already set in environment" -ForegroundColor Cyan
} else {
    Write-Host "[5/6] NO KEY CONFIGURED - edit line 20 of this file and paste your key." -ForegroundColor Yellow
    Write-Host "       Voice commands will still work; question answering will be disabled." -ForegroundColor Yellow
}

# --- 6. Microphone test, then start the assistant ----------------
Write-Host "[6/6] Testing microphone (say: open Wikipedia)..." -ForegroundColor Yellow
& $vpy mic_check.py
Write-Host ""
Write-Host "Starting the AI Voice Assistant. Say 'exit' or 'stop' to quit; Ctrl+C also works." -ForegroundColor Green
& $vpy assistant.py
