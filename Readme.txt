DANDY COMPANION    /    1.3    /    Windows 11 x64
Hold Ctrl + F9 to transcribe the audio playing through a Windows output.

UPGRADING FROM 1.1 OR 1.2
Quit the old version via its tray menu. Extract the entire new ZIP to a permanent
folder and run Start Dandy Companion.cmd. Your locally installed Parakeet V3
model and saved output are reused. If you edited Terms.txt, use Dictionary > Load TXT
to import your old list, then Save rules. If startup was on, switch it off and back on in
Settings once to register the new location.

SETTINGS
Click the OK hand in the system tray to reopen Settings. Done or X closes only
the window. Right-click the hand for Quit or Copy last transcript.
- Desktop audio lists WASAPI playback devices. Changing the selection saves
  immediately. Refresh after plugging in hardware. You can keep Windows and
  Handy on their usual devices. Recordings use the selected playback endpoint.
- Test audio runs a live six-second meter. Play a video first. It does not
  transcribe, save audio or change your clipboard. Stop ends the test early.
- Start with Windows launches the tray only at sign-in. It is off by default.
- Paste automatically is on by default. Off keeps results on the clipboard until
  you paste with Ctrl + V or overwrite them. Both choices persist.
- The older Choose Audio.cmd is included for a console transcription preview.

FIRST RUN ON A NEW COMPUTER
Run Start Dandy Companion.cmd. This unsigned build downloads its own Python
runtime. No administrator access needed. If the model is missing, press Enter
to download Parakeet V3 (466 MiB). Allow 1.5 GB free. When Settings appears,
select a device. Try your speakers if that is where you play
your videos. Open Notepad, hold Ctrl + F9 and release after a sentence.
A red dot means recording, amber means busy. Handy keeps Ctrl + Space.

START WITH WINDOWS
Off by default. Checking this option registers the app for your Windows account
at sign-in under HKCU\Software\Microsoft\Windows\CurrentVersion\Run, value
Dandy Companion. Uncheck before moving or deleting the folder. If moved,
start from the new folder and enable again. This does not run a service.
To uninstall, uncheck startup, quit, then delete the extracted folder and
%LOCALAPPDATA%\DandyCompanion. Any original Playback Pen files remain separate.

CONTROLS
Default is Ctrl + F9. Select modifiers and a key, then Apply shortcut. Choose
something unused by your other apps. If Windows rejects a change, Dandy keeps
the old shortcut. Changes apply when the recorder next becomes idle.
Hold mode records until release. In toggle mode press once to start and again
to finish. Esc cancels. Both stop after 120 seconds. The optional floating
indicator appears near the bottom of the screen, shows playback levels and
elapsed time, then changes to Transcribing. It takes no keyboard input.
Dandy never presses Enter. Copy last transcript refers to the last successful
desktop capture in memory. Forget last transcript does not clear the clipboard
or history. The shortcut applies while running only.

DICTIONARY
Double-click a cell to edit or add a row. Test a phrase below the table. Click
Save rules before closing. Load TXT reads old Terms.txt lists with one rule per
line such as git hub => GitHub. It replaces the editor contents.
The list is saved to %LOCALAPPDATA%\DandyCompanion\Terms.txt. Remove rules
that change ordinary speech. Replacements ignore case, respect whole words and
run in row order, so one rule can affect the next. This does not train the model.

FILES
Choose a local WAV, FLAC, MP3, M4A, AAC, OGG, Opus, WMA, MP4 or WebM.
Only the first audio track is used. Protected or damaged files may fail.
Import loads a separate local model while processing. It works through short
segments and does not have the two-minute live capture limit. Longer recordings
can have imperfect joins. Cancel stops after the current segment. Edit the
result, then Copy text or Save TXT. A history entry keeps the original output,
not subsequent edits. Closing the window discards unsaved edits.

HISTORY
Off by default. Enabling this keeps up to 25 completed text transcripts on
this computer in an unencrypted SQLite database at
%LOCALAPPDATA%\DandyCompanion\history.sqlite3. Refresh to see new captures.
Turning history off stops new entries. Delete or Clear all removes existing
entries from the list. This does not remove exported files, clipboard contents,
backups or the separate last transcript held in memory.

WHAT GETS CAPTURED
Only playback on the selected WASAPI output, including other apps, alerts and any
mic audio already monitored through that output. It never opens a mic input.
It may miss the first fraction of a second as the device opens. Use headphones
or speakers with ordinary shared-mode playback. Protected audio may be silent.
Use only audio you are authorized to transcribe. Check workplace recording and
data rules before using customer calls. Avoid sensitive or payment information.

Dandy does not save audio. Live capture replaces your clipboard and requests
exclusion from Windows clipboard history. Manual copies use the normal clipboard. Other apps may
still read, sync or store clipboard content. If the active window changes, the
app tries to skip pasting. Changing fields inside the same window may go
undetected. Use clipboard-only mode if that matters. Keep focus in a normal
editable document, away from terminals. If paste fails, try Ctrl + V or Copy
last transcript. Review the result before sharing. Predictions and exact
replacements can change meaning. Remove unwanted rules in Dictionary.

TROUBLESHOOTING
No audio: check Settings > System > Sound > Volume mixer. Route the source
to the selected output. Check volume and try a regular browser video first.
No shortcut: check the tray and Fn lock. Close another app using Ctrl + F9.
Missing DLL: verify full extraction and use Microsoft's x64 Visual C++ runtime
if needed, https://aka.ms/vs/17/release/vc_redist.x64.exe
Download blocked: the archive can also be placed next to the launcher using
the original filename from Setup.py. A checksum mismatch stops installation.
SOURCE AND CREDITS
choose.py tests the selected device. preferences.py manages sign-in launch.
Setup.py downloads and verifies the model. pen.py handles the tray, shortcut,
WASAPI, clipboard and paste. engine.py handles speech and replacements.
check.py is an optional developer test using the model's 24 kHz English sample.
Run runtime\python.exe check.py MODEL_FOLDER PATH_TO_EN.WAV from this folder.
Code was syntax checked and the speech pipeline tested on Linux with the same
sherpa-onnx version. The Windows desktop integration needs a local smoke test.

NVIDIA Parakeet TDT 0.6B v3 (CC BY 4.0), ONNX int8 export by sherpa-onnx.
https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3
https://creativecommons.org/licenses/by/4.0/
https://github.com/k2-fsa/sherpa-onnx/releases/tag/asr-models
The weights are downloaded separately. No endorsement is implied.
Includes Python 3.12.10 embeddable for Windows, NumPy 2.2.6, PyAudioWPatch
0.2.12.9, Pillow 13.0.0, six 1.17.0, sherpa-onnx and core 1.12.39, ONNX
Runtime and pystray 0.19.5 (LGPL, unmodified source in runtime/Lib/site-packages,
https://github.com/moses-palmer/pystray). See runtime/LICENSE.txt, package
dist-info licenses and upstream notices. Library replacement is supported.

Tray artwork: OK hand (1F44C) by Twitter and other contributors, Twemoji.
https://github.com/twitter/twemoji/blob/master/assets/72x72/1f44c.png
CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
Displayed with optional recording and processing badges.

SETTINGS WINDOW
settings.py uses Qt 6.8.3, PySide6 Essentials and Shiboken 6.8.3, copyright
The Qt Company Ltd. and contributors, under LGPL v3. The required libraries
are dynamically loaded, unmodified and replaceable. You may modify and
reverse engineer for debugging modifications. See https://www.gnu.org/licenses/lgpl-3.0.html and https://www.gnu.org/licenses/gpl-3.0.html.
Source and build files for these versions are available from
https://download.qt.io/archive/qt/6.8/6.8.3/submodules/ (qtbase)
https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.8.3-src/
https://code.qt.io/cgit/pyside/pyside-setup.git/tree/?h=v6.8.3

MEDIA COMPONENTS
File import uses PyAV 16.1.0 (BSD-3-Clause) with its bundled Windows FFmpeg
libraries. See runtime/Lib/site-packages/av-16.1.0.dist-info/licenses. Libraries
are dynamically loaded and replaceable. FFmpeg build and source information
https://github.com/PyAV-Org/PyAV/tree/v16.1.0
https://github.com/PyAV-Org/pyav-ffmpeg
https://ffmpeg.org/download.html
See https://www.gnu.org/licenses/lgpl-3.0.html and https://www.gnu.org/licenses/gpl-3.0.html. The upstream libraries remain under their own
licenses and are distributed without warranty.
