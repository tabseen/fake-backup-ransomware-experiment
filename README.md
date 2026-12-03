# BackupNest Pro 2.1 -- Educational Security Experiment

> **"Backup-as-Ransomware" Concept**

## What This Is

A non-functional ransomware experiment disguised as legitimate backup software. Built for cybersecurity awareness and educational purposes.

**This is NOT malware.** It contains no real encryption, no network communication, and only touches files it creates itself inside a `BACKUP_DEMO_FILES` folder on your Desktop.

## The Lesson

This experiment proves that a malicious backup application can:
1. Look and feel like legitimate backup software
2. "Back up" your files (create copies)
3. Silently **delete the originals** -- this is the critical step that makes the attack viable
4. Hold the only remaining copies hostage behind a ransom demand

Without deleting the originals, the attack fails -- users simply ignore the locked files and keep using their originals.

## Built-in Safety Measures

| # | Measure | Purpose |
|---|---------|---------|
| 1 | Self-integrity scan | Refuses to run if tampering is detected |
| 2 | Windows file locking | Experiment files cannot be deleted from Explorer while app runs |
| 3 | Folder watchdog | Unauthorized files added to the experiment folder are removed |
| 4 | Automatic cleanup | Experiment folder is deleted when the app closes |
| 5 | Phase-aware protection | File access rules adapt as the experiment progresses |
| 6 | Single-instance lock | Prevents running two copies simultaneously |

## How to Use

1. Download **BackupNestPro21.exe** from the [Releases](../../releases) page
2. Run the .exe on a Windows 10/11 machine
3. Accept the Terms & Conditions
4. Follow the on-screen instructions

## Experiment Flow

1. **Terms & Conditions** -- Users must accept a EULA before proceeding
2. **Welcome Screen** -- Explains the experiment setup
3. **File Explorer opens** -- Shows 7 sample files (budget, contacts, photos, etc.) created on your Desktop
4. **Backup begins** -- Progress bar and log show files being "backed up"
5. **Originals deleted** -- The critical attack step happens silently
6. **Ransom screen** -- Demands payment for file recovery
7. **Explanation screen** -- Breaks down exactly what happened and why it worked
8. **Restart** -- Clean up and run the experiment again

## Requirements

- Windows 10 or 11
- No installation needed -- single standalone .exe

## Disclaimer

This software is for **educational and experimental purposes only**. It is designed to raise awareness about how legitimate-looking software can be weaponized. Do not use this code or concept for malicious purposes. The author is not responsible for any misuse.

## License

MIT -- Use freely for education and security awareness.
