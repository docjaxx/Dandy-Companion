# Dandy Companion 👌

Transcribe audio playing on a Windows 11 x64 PC. Dandy uses WASAPI loopback and NVIDIA Parakeet V3 for local speech recognition. It runs independently of microphone dictation apps.

## Install

1. [Download the ZIP](https://github.com/docjaxx/Dandy-Companion/archive/refs/heads/main.zip) and extract it to a permanent, writable folder.
2. Open **Start Dandy Companion.cmd**. The unsigned launcher uses Windows PowerShell to download a private Python runtime. It installs pinned Windows libraries in the app folder and checks SHA-256 hashes before extraction. Allow about 2 GB of free space.
3. Follow the separate prompt for the 466 MiB Parakeet V3 model. Setup requires internet access. Transcription works offline after setup.
4. Play a video. In **Audio**, choose the output you hear and click **Test audio**. If the meter stays flat, check the output used by the video player.
5. Click in a blank Notepad document, hold **Ctrl + F9** while speech plays and release to transcribe. **Esc** cancels a recording.

Click the hand in the system tray to reopen settings. Right-click it to quit. Start with Windows is optional and off by default.

## Features

- **Controls** changes the shortcut, hold or toggle mode, and floating waveform. Live clips stop after two minutes.
- **Dictionary** lets you preview and save phrase replacements.
- **Files** transcribes a local audio track, with editing, copying and TXT export. The live clip limit does not apply.
- **History** optionally saves the latest 25 transcripts. It starts off.

## Privacy

The selected output can include all apps, alerts and monitored microphone audio. Only transcribe material you have permission to use. Live results overwrite the clipboard and paste into the active app by default. Turn off automatic paste for clipboard-only use.

Preferences, personal dictionary, model and optional unencrypted transcript history stay under `%LOCALAPPDATA%\DandyCompanion`. Dandy can reuse an existing model in `%LOCALAPPDATA%\PlaybackPen\ParakeetV3`. Turning off history stops new entries. Use **Clear all** to remove saved entries. Manual exports and clipboard copies are separate.

## Development

After setup, run `runtime\python.exe test_selection.py` for device and startup tests. The runtime lock lists exact Windows wheel URLs and SHA-256 hashes. [Readme.txt](Readme.txt) covers settings, troubleshooting, upgrades and third-party credits. [NVIDIA’s model card](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) describes Parakeet V3.
