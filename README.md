# BackupNest Pro 2.1 -- Educational Security Demo

> **"Backup-as-Ransomware" Concept Demonstration**

## What This Is

A non-functional ransomware demonstration disguised as legitimate backup software. Built for cybersecurity awareness and LinkedIn educational content.

**This is NOT malware.** It contains no real encryption, no network communication, and only touches files it creates itself inside a `BACKUP_DEMO_FILES` folder on your Desktop.

## The Lesson

This demo proves that a malicious backup application can:
1. Look and feel like legitimate backup software
2. "Back up" your files (create copies)
3. Silently **delete the originals** -- this is the critical step that makes the attack viable
4. Hold the only remaining copies hostage behind a ransom demand

Without deleting the originals, the attack fails -- users simply ignore the locked files and keep using their originals.

## Built-in Safety Measures

| # | Measure | Purpose |
|---|---------|---------|
| 1 | Self-integrity scan | Refuses to run if real crypto libraries are detected in source |
| 2 | Windows file locking | Demo files cannot be deleted from Explorer while app runs |
| 3 | Folder watchdog | Unauthorized files added to the demo folder are removed |
| 4 | Automatic cleanup | Demo folder is deleted when the app closes |
| 5 | Phase-aware protection | File access rules adapt as the demo progresses |
| 6 | Single-instance lock | Prevents running two copies simultaneously |

## How to Run

### Option A: Run the Python script
```
pip install Pillow
python backup_ransomware_demo.py
```

### Option B: Compile to standalone .exe
```
pip install pyinstaller pillow
pyinstaller --onefile --noconsole --windowed --icon=appicon.ico --name=BackupNestPro21 backup_ransomware_demo.py
```
The .exe will be in the `dist/` folder.

## Demo Flow

1. **Terms & Conditions** -- Users must accept a EULA before proceeding
2. **Welcome Screen** -- Explains the demo setup
3. **File Explorer opens** -- Shows 7 sample files (budget, contacts, photos, etc.) created on the Desktop
4. **Backup begins** -- Progress bar and log show files being "backed up"
5. **Originals deleted** -- The log shows `[HIDDEN FROM USER]` deletion messages in red
6. **Ransom screen** -- Black screen with red text demanding Bitcoin payment
7. **Explanation screen** -- Breaks down exactly what happened and why it worked
8. **Restart** -- Clean up and run the demo again

## Requirements

- Windows 10/11
- Python 3.10+ (if running from source)
- Pillow (for icon generation, if running from source)

## Disclaimer

This software is for **educational and demonstration purposes only**. It is designed to raise awareness about how legitimate-looking software can be weaponized. Do not use this code or concept for malicious purposes. The author is not responsible for any misuse.

## License

MIT -- Use freely for education and security awareness.
