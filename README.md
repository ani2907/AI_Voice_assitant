# AI Voice Assistant for People with Disabilities
**CBSE Artificial Intelligence (Subject Code: 843) — Project 3 · Classes XI & XII**
Domain: Natural Language Processing (NLP) · Aligned with SDG 3 & SDG 10

Built exactly per the uploaded report template (`AI_Voice_Assistant_Project_Report_BusinessProfessional_2026-12-13.docx`), using **Google Gemini API** for text generation.

---

## 1. What the prototype must do (from the report, Sections 5.3 / 6 / 8)

| # | NLP Component | Library / Tool | Feature |
|---|---------------|----------------|---------|
| 1 | Speech Recognition | `speech_recognition` + PyAudio | Voice commands → text |
| 2 | Language Understanding | Python intent routing & keyword matching | Decides: website / WhatsApp / communication mode / question |
| 3 | Text Generation | **Google Gemini API** (`gemini-3.5-flash-lite`) | Concise spoken answers (2–4 sentences) |
| 4 | Text Manipulation | Python `re` | Extracts 10-digit phone number + message text |
| 5 | Text-to-Speech | `win32com.client` (Windows SAPI5) | Reads confirmations & answers aloud |

Refinements documented in Section 9.4 of the report, already coded:
- `pause_threshold = 1.2` seconds (slower speakers can pause naturally)
- System prompt keeps answers to 2–4 short sentences
- Clear spoken error prompts when a command is not heard

---

## 2. Phase Plan (30-hour cookbook schedule)

| Phase | Section in Report | Time | What happens | Where |
|-------|-------------------|------|--------------|-------|
| **P0 — System Setup** | — | ~1 hr | Install Python deps, mic check, Gemini key | **Commands below** |
| P1 | 1. Prepare for the Project | 1 hr | Read cookbook, choose Project 3 | Report §1 (already written) |
| P2 | 2. Form a Team | 1 hr | Assign 8 roles, 30-hr plan, meeting log | Report §2 — fill `[Student Name]`, `[Date]` |
| P3 | 3. Define the Problem | 4 hrs | AI fit, SDG 3 & 10, problem statement | Report §3 (already written) |
| P4 | 4. Understand Your Users | 4 hrs | 2–3 user interviews, empathy map | Report §4 — add real interview notes |
| P5 | 5. Brainstorm the Solution | 3 hrs | Ideation, priority grid, chosen solution | Report §5 (already written) |
| P6 | 6. Design Your Solution | 1 hr | UX flow: greet → listen → route → speak | Report §6 (already written) |
| P7 | 7. Identify and Collect Data | 3 hrs | Data types, privacy, bias, safe API use | Report §7 (already written) |
| **P8 — Build the Prototype** | 8. Build Your Prototype | 4 hrs | Run & understand `assistant.py` | **This repo** |
| **P9 — Test** | 9. Test Your Prototype | 2 hrs | Run test matrix, log in `test_log.md` | `test_log.md` → Report §9 |
| P10 | 10. Reflect as a Team | 0.5 hr | Team reflection | Report §10 (already written) |
| P11 | 11. Reflect Individually | 0.5 hr | Each member writes 2–3 lines | Report §11 — fill `[Member N Name]` |
| P12 | 12. Create a Video Pitch | 6 hrs | 3-min video (4 segments), upload, link | Report §12 — paste video URL |

---

## 3. Step-by-Step Setup Commands (Windows)

**New machine shortcut:** the project ships with `setup_and_run.ps1`. On any Windows PC that only has this folder in Downloads, open PowerShell and run:
```powershell
powershell -ExecutionPolicy Bypass -File "$HOME\Downloads\AI_Voice_Assistant\setup_and_run.ps1"
```
(Paste your Gemini key into line 20 of the script first — it finds/installs Python via winget, builds the venv, installs the libraries, saves the key permanently, tests the mic, and starts the assistant.)


### Step 1 — Copy the project to your working folder (CMD)
```bat
mkdir "%USERPROFILE%\Projects" 2>nul
xcopy "%USERPROFILE%\.zcode\workspace\default\AI_Voice_Assistant" "%USERPROFILE%\Projects\AI_Voice_Assistant\" /E /I /H
cd /d "%USERPROFILE%\Projects\AI_Voice_Assistant"
```

### Step 2 — Create a virtual environment and install libraries
```bat
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
(PowerShell users: `venv\Scripts\Activate.ps1` — if blocked, first run
`Set-ExecutionPolicy -Scope Process Bypass`.)

### Step 3 — Get your Gemini API key
1. Open **https://aistudio.google.com/apikey** and sign in with a Google account.
2. Click **Create API key** → copy the key (starts with `AIza...`).

### Step 4 — Store the key as an environment variable (safe API use, Report §7.2)
```bat
setx GEMINI_API_KEY "PASTE_YOUR_KEY_HERE"
```
`setx` only applies to **new** terminals → close this window and open a fresh CMD.

### Step 5 — Verify the microphone
```bat
cd /d "%USERPROFILE%\Projects\AI_Voice_Assistant"
venv\Scripts\activate
python mic_check.py
```
Say “open Wikipedia” — it should print what you said.

### Step 6 — Run the assistant
```bat
python assistant.py
```
Stop it any time by saying **“exit”** or **“stop”** (or Ctrl+C).

---

## 4. Demo command cheatsheet (for testing & the pitch video)

| Say this | What happens |
|----------|--------------|
| *(nothing — it greets)* | “Hello, I am your Assistive AI Voice Assistant. How can I help you today?” |
| “Open YouTube” / “Open Google” / “Open Wikipedia” | Browser opens that site |
| “Search for black holes on Wikipedia” | Opens Wikipedia search for the topic |
| “Send WhatsApp message to Anisha saying I will be late today” | `Anisha` must be saved in `CONTACTS` (see below). Opens the WhatsApp chat with the message typed and reads the message back → confirm in WhatsApp to send |
| “Send WhatsApp message to nine eight seven six five four three two one zero saying I will be late today” | Same, using a spoken 10-digit number |
| “Open WhatsApp” | Browser opens WhatsApp Web |
| “What is the capital of Australia?” | Gemini answers in 2–4 sentences, read aloud |
| “Communication mode” | Type a number (1–7 quick phrases) or your own text → spoken aloud; type `exit` to return |
| “Exit” / “Stop” | Assistant says goodbye and closes |

### Sending WhatsApp messages

1. **Save a contact** in `assistant.py` (list `CONTACTS`, near the top):
   ```python
   CONTACTS = {
       "anisha": "9876543210",
       "mom": "9123456780",
   }
   ```
   If the speech recogniser keeps hearing a name differently, add that spelling as a second line with the same number (for example `"maam"`).
2. **Be logged in to WhatsApp on the PC**: open WhatsApp Desktop once, or log in at web.whatsapp.com by scanning the QR code with your phone.
3. **Say**: “Send WhatsApp message to Anisha saying I will be late today.”
4. The browser opens the chat with the message typed, and the assistant **reads the message back**. Press Enter (or click Send) in WhatsApp to send it.

A spoken number works too: “Send WhatsApp message to nine eight seven six five four three two one zero saying I will be late today.” Digits may come back from the recogniser joined (`9876543210`), spaced (`9 8 7 …`) or as words (`nine eight seven …`); all three are handled.

- Saved names are matched exactly. A near spelling is accepted only for names of 5 or more letters, so “David” is never taken for “dad”.
- A message may contain words like *bye* or *stop*; it is still sent and the assistant stays open.

---

## 5. Troubleshooting

| Problem | Fix |
|---------|-----|
| `pip install PyAudio` fails | `pip install pipwin` then `pipwin install pyaudio`; or update Python (3.12+ has ready wheels) |
| Mic not detected | Windows Settings → Privacy & security → Microphone → allow **desktop apps** |
| “Speech service error” | `recognize_google` needs internet |
| Gemini error 401/invalid key | Re-check `setx` value; open a **new** terminal after `setx` |
| Gemini 429 quota | Free-tier limit reached — wait a minute, or create a second key |
| WhatsApp page opens but nothing is sent | By design: the chat opens with the message typed; press **Enter** (or click Send) in WhatsApp to send it. WhatsApp Desktop or WhatsApp Web must be logged in on this PC |
| Assistant says it needs a contact or number | The name is not in `CONTACTS`, or no 10-digit number was heard. Save the name in `CONTACTS`; if the recogniser hears it differently, add that spelling too |

---

## 6. Before submitting the report DOCX

**Fill every `[placeholder]`:** school name, class/section, session, team & roll numbers, teacher, principal, dates in the 30-hour plan & meeting log, student names in §11, video URL & password in §12.2.

**Gemini wording swaps** (the template says “OpenAI”; you used Gemini):
- §5.3 Chosen Solution: “OpenAI API” → “Google Gemini API”
- §7.1 Conversational Text Data: “OpenAI ChatGPT language model” → “Google Gemini language model”
- §8.1 table row Text Generation: “OpenAI API” → “Google Gemini API (gemini-3.5-flash-lite)”
- §8.2: “the OpenAI client” → “the Google Gemini client”

**Submission (§12.2):** upload the 3-minute pitch video to YouTube/Vimeo, paste the URL, and submit via https://flaunch.io (1M1B India AI Youth Awards) / contact@flaunch.io.
