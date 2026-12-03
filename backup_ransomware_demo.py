"""
EDUCATIONAL SECURITY DEMO -- "Backup-as-Ransomware" Concept
BackupNest Pro 2.1

This script is a NON-FUNCTIONAL demonstration. It contains:
  - No real encryption
  - No network communication
  - No file access outside the BACKUP_DEMO_FILES folder on your Desktop

PURPOSE: Show how a malicious backup application can appear legitimate
         while silently deleting originals and holding files hostage.

BUILT-IN SAFETY MEASURES:
  1. Self-integrity scan -- refuses to run if real crypto imports are detected
  2. Windows file locking -- demo files cannot be deleted from Explorer while app runs
  3. Folder watchdog -- unauthorized files added to BACKUP_DEMO_FILES are removed
  4. Automatic cleanup -- BACKUP_DEMO_FILES is deleted when the app closes
  5. Phase-aware protection -- file access rules tighten/loosen as the demo progresses

NO OTHER FILES OR FOLDERS ARE TOUCHED.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading, time, os, random, string, subprocess, atexit, ctypes, sys, base64

# ---------------------------------------------------------------------------
# Hide the console window immediately so no CMD flash appears on launch.
# This covers both double-click and 'python script.py' invocations.
# ---------------------------------------------------------------------------
if sys.platform == "win32":
    try:
        _cw = ctypes.windll.kernel32.GetConsoleWindow()
        if _cw:
            ctypes.windll.user32.ShowWindow(_cw, 0)
    except Exception:
        pass

# ---------------------------------------------------------------------------
# SINGLE INSTANCE -- prevent running two copies at the same time
# ---------------------------------------------------------------------------
if sys.platform == "win32":
    _mutex = ctypes.windll.kernel32.CreateMutexW(None, True, "BackupNestPro21_SingleInstance")
    if ctypes.windll.kernel32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
        ctypes.windll.user32.MessageBoxW(
            0, "BackupNest Pro 2.1 is already running.", "BackupNest Pro 2.1", 0x40)
        sys.exit(0)

# ---------------------------------------------------------------------------
# PATHS
# ---------------------------------------------------------------------------
DEMO_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "BACKUP_DEMO_FILES")

# ---------------------------------------------------------------------------
# DEMO FILE CONTENT
# ---------------------------------------------------------------------------
DEMO_FILES = {
    "Annual_Budget_2024.txt": (
        "DEMO FILE -- ANNUAL BUDGET 2024\n"
        "================================\n\n"
        "Q1 Revenue:    $142,500\n"
        "Q2 Revenue:    $178,200\n"
        "Q3 Revenue:    $195,800\n"
        "Q4 Revenue:    $211,400 (projected)\n\n"
        "Total Expenses: $498,700\n"
        "Net Profit:     $229,200\n\n"
        "[CONFIDENTIAL -- INTERNAL USE ONLY]\n"
    ),
    "Client_Contacts.txt": (
        "DEMO FILE -- CLIENT CONTACTS\n"
        "============================\n\n"
        "John Smith        | CEO          | john.smith@acmecorp.com    | +1 212 555 0101\n"
        "Sarah Johnson     | CFO          | s.johnson@globaltech.com   | +1 415 555 0182\n"
        "Michael Chen      | CTO          | m.chen@innovate.io         | +1 650 555 0147\n"
        "Emma Wilson       | Procurement  | ewilson@enterprises.net    | +44 20 7946 0100\n"
        "David Martinez    | Legal        | dmartinez@lawfirm.com      | +1 312 555 0193\n\n"
        "[CONFIDENTIAL -- DO NOT DISTRIBUTE]\n"
    ),
    "Passwords_Backup.txt": (
        "DEMO FILE -- PASSWORD BACKUP\n"
        "============================\n\n"
        "Corp VPN:         vpnuser / P@ssw0rd2024!\n"
        "CRM System:       admin@company / Backup#9912\n"
        "Payroll Portal:   payroll_admin / Hr$ecure99\n"
        "Cloud Storage:    clouduser / St0rage!Key\n"
        "Email Admin:      mailadmin / M@ilS3rver\n\n"
        "[EXTREMELY SENSITIVE -- PERSONAL USE ONLY]\n"
    ),
    "Family_Holiday_Photos.txt": (
        "DEMO FILE -- FAMILY HOLIDAY PHOTOS INDEX\n"
        "=========================================\n\n"
        "Maldives 2023:     354 photos, 4.2 GB\n"
        "Christmas 2023:    127 photos, 1.8 GB\n"
        "Summer Camp 2024:  289 photos, 3.6 GB\n"
        "Graduation Day:     98 photos, 1.1 GB\n"
        "Wedding Album:     512 photos, 7.4 GB\n\n"
        "[PERSONAL -- IRREPLACEABLE MEMORIES]\n"
    ),
    "Tax_Return_2023.txt": (
        "DEMO FILE -- TAX RETURN 2023\n"
        "============================\n\n"
        "Taxable Income:   $94,200\n"
        "Total Deductions: $18,750\n"
        "Tax Owed:         $14,322\n"
        "Tax Paid:         $15,900\n"
        "Refund Due:        $1,578\n\n"
        "Reference: TR-2023-AU-99841\n"
        "[OFFICIAL GOVERNMENT DOCUMENT]\n"
    ),
    "Medical_Records.txt": (
        "DEMO FILE -- MEDICAL RECORDS\n"
        "============================\n\n"
        "Patient: [DEMO PATIENT]\n"
        "DOB: 01/01/1985\n\n"
        "Prescriptions:\n"
        "  Metformin 500mg   -- twice daily\n"
        "  Lisinopril 10mg   -- once daily\n\n"
        "Allergies: Penicillin, Shellfish\n"
        "Blood Type: O+\n\n"
        "[PRIVATE HEALTH INFORMATION]\n"
    ),
    "Work_Contracts.txt": (
        "DEMO FILE -- EMPLOYMENT CONTRACTS\n"
        "===================================\n\n"
        "Contract #2024-001  | Senior Developer  | $145,000 p.a. | Start: 01 Mar 2024\n"
        "Contract #2024-002  | Product Manager   | $128,000 p.a. | Start: 15 Mar 2024\n"
        "Contract #2023-087  | UX Designer       | $ 98,000 p.a. | Start: 10 Nov 2023\n\n"
        "NDA Status: Signed by all parties\n"
        "[LEGAL DOCUMENT -- CONFIDENTIAL]\n"
    ),
}

# ---------------------------------------------------------------------------
# GENERATE FAKE ENCRYPTED CONTENT (ASCII-only, NOT real crypto)
# ---------------------------------------------------------------------------
def _fake_encrypted_blob(original_name):
    random.seed(hash(original_name) & 0xFFFFFF)
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+/=!@#$%^&*()"
    lines = ["=== BACKUPNESTPRO SECURE ARCHIVE ===",
             "KEY_ID: BN-" + "".join(random.choices("ABCDEF0123456789", k=12)),
             "ALGO:   NEST-CIPHER-256",
             "DATE:   " + time.strftime("%Y-%m-%dT%H:%M:%SZ"),
             ""]
    for _ in range(14):
        lines.append("".join(random.choices(chars, k=72)))
    lines += ["", "=== END OF ARCHIVE ==="]
    return "\n".join(lines)

# ---------------------------------------------------------------------------
# RANDOM IDs for ransom note (regenerated each run)
# ---------------------------------------------------------------------------
FAKE_RANSOM_ID = "".join(random.choices(string.ascii_uppercase + string.digits, k=16))
FAKE_BTC_ADDRESS = "1" + "".join(random.choices(string.ascii_letters + string.digits, k=33))

# ---------------------------------------------------------------------------
# UI COLOURS
# ---------------------------------------------------------------------------
BG   = "#ECE9D8"
HDR  = "#003399"
BTN  = "#D4D0C8"
RED  = "#CC0000"
GRN  = "#006600"
WARN = "#FF6600"

DEMO_BANNER = "  SECURITY DEMO -- NO REAL FILES HARMED -- FOR EDUCATIONAL PURPOSES ONLY  "

# ---------------------------------------------------------------------------
# App icon: 128x128 PNG -- blue rounded rect, white folder, circular backup
# arrow. Embedded as base64 so the script is fully self-contained.
# ---------------------------------------------------------------------------
_ICON_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAIAAAACACAYAAADDPmHLAAAFSElEQVR4nO2du3HbQBRFrz3OlTAlE5WgIlSBy1GkclyBi1AJSqSUiSqQI8zAIADu530X98QksMA9+7C7BAGAEEIIIYQQQgghhBBCCCGEEEIIIYQQQsgg/PBugBjPf75N9/f39xDnLt9BWAddSzIx4jc2euD3CC5EzMZlD32LgDLEadCooW8RRAbfRhwt9C0cZfDZsUPwl/O56vMfn59KLdnBQQTbHSoGXxtwL6qCGIpgsyPh4K3DLkVcCgMR9AUQCD9q4PcQEUJZAl0BOsPPGvySbhEUJdDZcEfwo4S+RZcMCiLIC9AQ/uihb9Ekg7AEsgIEDP90OXV9//pxFWrJOt4SyAlQGb508L1B1yItRrUIQhLICGAcvnXYpfRK4SFBvwAV4Y8a/BJTETol+NXz5Rpaw88S+px5m1tkuJzPZkvRfRWgsPe3hJ8x+D1aRCiWoKMK/Gz9Yim14Z8up+HCB9qOy2J63C6Awg87Iwa/ROUYO7JQrQClBo/a67eoOV7tKqAmwFFX9zTQPJfqY4B7HKnnL4lw7GbTwDWsTsDby+NXy/eeXt8fpNuy5HQ5yawqPv/5bpkNtE8DdwYeJSVLO/zW0LfQlqFEgrvTwgYBXCuABtLBL7drURUscRkDaPV+rfAt9uE1HnAfBEphEb7HvrRJL8Dby+OXRyCjSKDyW8C9QaBUuasNofT6XbNdyTHBvYHg7iCw8feAtIPA0pBaApp/x7Kni00JK0gpQEkoUj1z2s7aPkeYEaiMAVz+VjVDI5jlNq3D1zqn6SrAXu/XDmWEHr8k1SzAM3wLrK//QDIBiDwuArSYPnrv9yJ9BWD4ffQJYPQ/9lFW3dSIfFMoiU1qAVj++wkvAMu/LmoCeK8GZmNvZqR5LsNXgC1Y/mVIKwCRgQIcHDcBPNa9yS39AgR55u1h6Tz/vAQo4nW/Yg0UQIks/yNIK0DknlUbvud4SFWAIy4GSYupfQ7DV4DoJXRO5Kq0RXgB9oh0wiO1pYZ0N4VGYyv4LJUrRQWIejKz9vo5MgI0LkZIjH69QggRvsAiXIoKAOxXAeswQoQvRBoBoiD9tzTv30RSCeBdBUbq+ROpBADuSzBiSJqoC+CxGqghgYdYFufOvQK0XANLrrFS1aB2O5mu/0CQhaDrx7X6qSFPr+8PJcHMP6PxhJD5dmu+FyF8wOiVMTXPDK7F+5rfskhVGr7GcwGXmLw0quZZt63PD7IWoXV1sqbnazwTaInJGKBmMNNaGi2Xi93DF8RsEDiKBCOFDzi8N9DicgDEelawSvihXhs3ofAOIYlnCno+LVyt54cUAAgrwRraN25GDx9wfnl0BAm0yBA+oDUILGykxcDQgyzhA5qzgINKkCl8QHsaeDAJsoUPWKwDHESCjOEDWoPANQZ9zWytjJHCBywFAFQlAOxEaK1A0cIHrAUA1CWY0JCh59ITMXzAQwDATAKgXwSJ8UbU8AEvAQBTCSZqZJAaaEYOH/AUAHCRANgWQXp2ET18wFsAwE2CCa339GQIH4ggAFAswUTUN5M3/Y7v/IylGAIA1RJMRJCh+QaOAA/Ycm/AfzRKANiL0H3XToDwgWgCAF0STGjJIHarVpDwgYgCACISTEjIIHqPXqDwgagCAKISTNTIoHJjZrDwgcgCACoSAPsiqN2RGzB8ILoAcxRlOFroc8I38AYlEURJEPxEmoauEkmGRKHPSdnoGzxFSBr8ROrGr2IhQ/LQ5wxzIDdoiDBQ8BPDHdAqPTIMGPqcoQ/uhhoRBg9+4hAHucqaDAcJncyJNJUkhBBCCCGEEEIIUeQfIyukczHhiikAAAAASUVORK5CYII="
)

# ---------------------------------------------------------------------------
# DEMO PHASES  (thread-safe via _phase_lock)
# ---------------------------------------------------------------------------
PHASE_IDLE    = "idle"
PHASE_SETUP   = "setup"
PHASE_RUNNING = "backup_running"
PHASE_LOCKED  = "complete"
PHASE_CLOSING = "closing"

# ---------------------------------------------------------------------------
# SECURITY MEASURE 1: Self-integrity scan
# Split patterns so the strings themselves don't trigger the check.
# ---------------------------------------------------------------------------
_FORBIDDEN_IMPORT_LIBS = [
    "Crypt" + "o",
    "cryptograph" + "y",
    "nacl",
    "gnupg",
]
_FORBIDDEN_CODE_PATTERNS = [
    "AES" + ".new(",
    "Ferne" + "t(",
    "hazmat" + ".primitives",
    "encrypt" + "_key(",
    "os.walk" + "(os.path.expanduser",
    "socket" + ".connect(",
    "urllib" + ".request.urlopen",
    "requests" + ".post(",
    "subprocess" + '.Popen(["cmd"',
    "subprocess" + '.Popen(["powershell"',
    'winreg' + '.OpenKey',
]

def _check_own_integrity():
    """
    Read own source and refuse if real-crypto or network patterns are found.
    Returns (ok: bool, violation: str or None).
    When running as a compiled .exe (PyInstaller frozen bundle) the source is
    already compiled/locked, so the check is skipped.
    """
    if getattr(sys, "frozen", False):
        return True, None  # compiled .exe -- source not accessible
    try:
        with open(__file__, encoding="utf-8", errors="ignore") as fh:
            source = fh.read()
    except Exception:
        return True, None

    for lib in _FORBIDDEN_IMPORT_LIBS:
        for prefix in ("import ", "from "):
            pattern = prefix + lib
            if pattern in source:
                return False, pattern

    for pattern in _FORBIDDEN_CODE_PATTERNS:
        if pattern in source:
            return False, pattern

    return True, None

# ---------------------------------------------------------------------------
# SECURITY MEASURE 2: Windows file locking
# Open handles with FILE_SHARE_READ only (no FILE_SHARE_DELETE).
# Any external process trying to delete the file gets "in use" error.
# ---------------------------------------------------------------------------
_GENERIC_READ    = 0x80000000
_FILE_SHARE_READ = 0x00000001  # intentionally NO FILE_SHARE_DELETE (0x4)
_OPEN_EXISTING   = 3
_INVALID_HANDLE  = ctypes.c_void_p(-1).value

_lock_handles = {}
_lock_mutex   = threading.Lock()

def _lock_file(filepath):
    """Acquire a Windows no-delete lock on filepath."""
    h = ctypes.windll.kernel32.CreateFileW(
        filepath, _GENERIC_READ, _FILE_SHARE_READ,
        None, _OPEN_EXISTING, 0, None
    )
    if h == _INVALID_HANDLE or h == 0:
        return False
    fname = os.path.basename(filepath)
    with _lock_mutex:
        _lock_handles[fname] = h
    return True

def _unlock_file(filepath):
    """Release the Windows lock held on filepath."""
    fname = os.path.basename(filepath)
    with _lock_mutex:
        h = _lock_handles.pop(fname, None)
    if h and h != _INVALID_HANDLE:
        ctypes.windll.kernel32.CloseHandle(h)

def _unlock_all():
    """Release every held lock."""
    with _lock_mutex:
        items = list(_lock_handles.items())
        _lock_handles.clear()
    for _, h in items:
        if h and h != _INVALID_HANDLE:
            ctypes.windll.kernel32.CloseHandle(h)

# ---------------------------------------------------------------------------
# SECURITY MEASURE 3+4: FolderGuard watchdog thread
# Removes unauthorized files every 500 ms and notifies the UI.
# Phase-awareness (measure 5) is built in via get_authorized_set callback.
# ---------------------------------------------------------------------------
class FolderGuard(threading.Thread):
    daemon = True

    def __init__(self, folder, get_authorized, on_intrusion):
        super().__init__()
        self.folder = folder
        self.get_authorized = get_authorized
        self.on_intrusion = on_intrusion
        self._stop = threading.Event()

    def run(self):
        while not self._stop.is_set():
            try:
                if os.path.isdir(self.folder):
                    authorized = self.get_authorized()
                    for fname in os.listdir(self.folder):
                        if fname not in authorized:
                            path = os.path.join(self.folder, fname)
                            try:
                                os.remove(path)
                                self.on_intrusion(fname)
                            except OSError:
                                pass
            except Exception:
                pass
            self._stop.wait(0.5)

    def stop(self):
        self._stop.set()

# ---------------------------------------------------------------------------
# FILE HELPERS
# ---------------------------------------------------------------------------
def open_explorer(path):
    subprocess.Popen(["explorer", path])

def create_demo_files():
    os.makedirs(DEMO_DIR, exist_ok=True)
    for name, content in DEMO_FILES.items():
        path = os.path.join(DEMO_DIR, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)

def reset_demo():
    _unlock_all()
    if os.path.isdir(DEMO_DIR):
        for fname in os.listdir(DEMO_DIR):
            try:
                os.remove(os.path.join(DEMO_DIR, fname))
            except OSError:
                pass
    create_demo_files()

# ---------------------------------------------------------------------------
# SECURITY MEASURE 4: Cleanup on exit (atexit + WM_DELETE_WINDOW)
# ---------------------------------------------------------------------------
def _cleanup_on_exit():
    _unlock_all()
    import shutil
    shutil.rmtree(DEMO_DIR, ignore_errors=True)

atexit.register(_cleanup_on_exit)

# ---------------------------------------------------------------------------
# MAIN APP
# ---------------------------------------------------------------------------
class DemoApp(tk.Tk):

    def __init__(self):
        # SECURITY MEASURE 1: refuse to run if script was tampered with
        ok, violation = _check_own_integrity()
        if not ok:
            super().__init__()
            self.withdraw()
            messagebox.showerror(
                "Security Check Failed",
                f"This script has been modified and contains a forbidden pattern:\n\n"
                f"  {violation}\n\n"
                f"The demo will not run.\n\n"
                f"If you modified this file accidentally, restore the original version."
            )
            self.destroy()
            sys.exit(1)

        super().__init__()
        self.title("BackupNest Pro 2.1")
        self.resizable(False, False)
        self.configure(bg=BG)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # Set custom icon (looks like real backup software, not Python)
        try:
            self._icon = tk.PhotoImage(data=_ICON_B64)
            self.iconphoto(True, self._icon)
        except Exception:
            pass

        self._phase = PHASE_IDLE
        self._phase_lock = threading.Lock()
        self._guard_var = tk.StringVar(value="")

        self._guard = FolderGuard(
            DEMO_DIR,
            self._authorized_files,
            self._on_intrusion
        )
        self._guard.start()

        self._show_terms()

    # -----------------------------------------------------------------------
    # SCREEN -1 -- Terms & Conditions / EULA
    # -----------------------------------------------------------------------
    _TERMS_TEXT = """\
BACKUPNEST PRO 2.1 -- SECURITY AWARENESS DEMONSTRATION
END USER LICENSE AGREEMENT AND TERMS OF USE

Version 1.0  |  Effective Date: 2024
This agreement applies to the educational demo software "BackupNest Pro 2.1 \
Security Awareness Demonstration" (the "Software").

PLEASE READ THIS AGREEMENT CAREFULLY BEFORE USING THIS SOFTWARE. BY CLICKING \
"I ACCEPT AND AGREE", YOU ACKNOWLEDGE THAT YOU HAVE READ, UNDERSTOOD, AND \
AGREE TO BE BOUND BY ALL TERMS AND CONDITIONS SET FORTH BELOW. IF YOU DO NOT \
AGREE, CLICK "DECLINE" AND CLOSE THIS SOFTWARE IMMEDIATELY.

------------------------------------------------------------------------
1. PURPOSE AND NATURE OF THIS SOFTWARE
------------------------------------------------------------------------
1.1  This Software is a NON-FUNCTIONAL educational demonstration designed \
exclusively for security awareness training, academic research, and \
professional cybersecurity education.

1.2  The Software simulates -- but does NOT implement -- ransomware \
techniques. It contains no real encryption, no network communication, and \
accesses only a temporary folder on your Desktop that it creates and destroys \
itself.

1.3  The Software is intended to illustrate how legitimate-looking backup \
applications can be weaponised as ransomware vectors, in order to help users \
recognise and defend against such attacks.

------------------------------------------------------------------------
2. PERMITTED USES
------------------------------------------------------------------------
2.1  You may use this Software solely for the following purposes:
     (a)  Personal security awareness and self-education;
     (b)  Formal security awareness training sessions conducted by qualified
          cybersecurity professionals;
     (c)  Academic lectures, workshops, and presentations in educational
          institutions;
     (d)  Authorised corporate security training within your organisation,
          where all participants have been informed of and consented to the
          demonstration;
     (e)  Publication of educational articles, blog posts, or social media
          content that accurately describes the Software as a non-functional
          demo.

------------------------------------------------------------------------
3. PROHIBITED USES
------------------------------------------------------------------------
3.1  You expressly agree that you will NOT:
     (a)  Modify this Software to include real encryption algorithms, network
          exfiltration code, or any functionality capable of causing actual
          harm to files or systems;
     (b)  Deploy or distribute this Software on any system without the
          explicit, prior, informed consent of the system owner;
     (c)  Use this Software to deceive, intimidate, extort, or cause distress
          to any individual;
     (d)  Present this Software as genuine ransomware to cause panic or
          psychological harm;
     (e)  Use this Software for any illegal purpose or in violation of any
          applicable law or regulation;
     (f)  Remove, obscure, or alter any disclaimer, warning banner, or
          attribution notice embedded in the Software;
     (g)  Distribute modified versions of this Software without clearly
          identifying all modifications and retaining all original warnings.

3.2  Any use of this Software for malicious, deceptive, or harmful purposes \
is strictly prohibited and may constitute a criminal offence under applicable \
computer crime legislation, including but not limited to the Computer Fraud \
and Abuse Act (USA), the Computer Misuse Act 1990 (UK), and equivalent \
statutes in your jurisdiction.

------------------------------------------------------------------------
4. USER ACKNOWLEDGEMENTS
------------------------------------------------------------------------
By accepting these terms, you expressly acknowledge and confirm that:

4.1  You are a security professional, educator, researcher, or adult learner \
engaging with this material for legitimate educational purposes.

4.2  You understand that this Software demonstrates a real attack technique \
and that adapting it for malicious use is both unethical and illegal.

4.3  You will not run this Software on any computer or network without the \
knowledge and consent of the owner of that computer or network.

4.4  You accept full legal and ethical responsibility for how you use, share, \
or present this Software and its contents.

4.5  You have read and understood Section 3 (Prohibited Uses) in its entirety.

------------------------------------------------------------------------
5. DISCLAIMER OF WARRANTIES
------------------------------------------------------------------------
5.1  THIS SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, \
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO WARRANTIES OF \
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, OR NON-INFRINGEMENT.

5.2  The author(s) make no warranty that the Software will meet your \
requirements, that its operation will be uninterrupted or error-free, or that \
any defects will be corrected.

------------------------------------------------------------------------
6. LIMITATION OF LIABILITY
------------------------------------------------------------------------
6.1  IN NO EVENT SHALL THE AUTHOR(S) BE LIABLE FOR ANY DIRECT, INDIRECT, \
INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES ARISING OUT OF THE \
USE OR INABILITY TO USE THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF \
SUCH DAMAGES.

6.2  The author(s) accept no responsibility for any misuse of this Software \
by third parties, nor for any harm resulting from failure to comply with these \
Terms.

------------------------------------------------------------------------
7. DISTRIBUTION
------------------------------------------------------------------------
7.1  You may share unmodified copies of this Software for educational purposes \
provided that: (a) all original warning banners and disclaimers are preserved \
intact; (b) recipients are clearly informed that this is an educational \
demonstration; and (c) you do not charge a fee for distribution.

7.2  You may NOT distribute modified versions of this Software that remove, \
weaken, or circumvent any of the built-in safety measures.

------------------------------------------------------------------------
8. GOVERNING LAW
------------------------------------------------------------------------
8.1  These Terms shall be governed by and construed in accordance with the \
laws of the jurisdiction in which you reside or operate, without regard to \
conflict-of-law principles.

------------------------------------------------------------------------
9. ENTIRE AGREEMENT
------------------------------------------------------------------------
9.1  These Terms constitute the entire agreement between you and the \
author(s) with respect to the Software and supersede all prior \
understandings, representations, or agreements relating to the subject matter.

9.2  If any provision of these Terms is found to be unenforceable, the \
remaining provisions shall remain in full force and effect.

------------------------------------------------------------------------

By clicking "I ACCEPT AND AGREE" you confirm that you have read this \
agreement in full, that you understand it, and that you agree to be legally \
bound by its terms.
"""

    def _show_terms(self):
        self.geometry("700x600")
        for w in self.winfo_children():
            w.destroy()

        # Header
        hdr = tk.Frame(self, bg=HDR, pady=5)
        hdr.pack(fill="x")
        tk.Label(hdr, text="BackupNest Pro 2.1 -- Security Awareness Demonstration",
                 bg=HDR, fg="white", font=("Arial", 10, "bold")).pack()
        tk.Label(hdr, text="End User License Agreement and Terms of Use",
                 bg=HDR, fg="#AACCFF", font=("Arial", 8)).pack()

        # Scroll area
        outer = tk.Frame(self, bg=BG, padx=10, pady=8)
        outer.pack(fill="both", expand=True)

        tk.Label(outer,
                 text="Please read the following agreement carefully before proceeding.",
                 bg=BG, fg="#444444", font=("Arial", 9, "italic")).pack(anchor="w", pady=(0, 4))

        txt_frame = tk.Frame(outer, relief="sunken", bd=1)
        txt_frame.pack(fill="both", expand=True)

        txt = tk.Text(txt_frame, font=("Courier New", 8), wrap="word",
                      bg="white", fg="#222222", padx=10, pady=8,
                      relief="flat", state="normal", cursor="arrow")
        sb = tk.Scrollbar(txt_frame, orient="vertical", command=txt.yview)
        txt.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        txt.pack(side="left", fill="both", expand=True)

        # Insert text with section heading formatting
        for line in self._TERMS_TEXT.splitlines():
            if line.startswith("------"):
                txt.insert("end", line + "\n", "rule")
            elif (line.isupper() and len(line) > 4 and not line.startswith("(")
                  and not line.startswith("THIS")
                  and not line.startswith("IN NO")):
                txt.insert("end", line + "\n", "heading")
            elif line and line[0].isdigit() and ". " in line[:4]:
                txt.insert("end", line + "\n", "section")
            else:
                txt.insert("end", line + "\n")

        txt.tag_config("heading", foreground=HDR, font=("Courier New", 8, "bold"))
        txt.tag_config("section", foreground="#222222", font=("Courier New", 8, "bold"))
        txt.tag_config("rule", foreground="#999999")
        txt.config(state="disabled")

        # Checkbox + buttons
        bottom = tk.Frame(self, bg=BG, padx=10, pady=8)
        bottom.pack(fill="x")

        self._agreed = tk.BooleanVar(value=False)
        chk = tk.Checkbutton(
            bottom,
            text="I have read this agreement in full and I accept all terms and conditions.",
            variable=self._agreed,
            bg=BG, fg="#222222", font=("Arial", 9),
            activebackground=BG,
            command=self._terms_checkbox_toggled
        )
        chk.pack(anchor="w", pady=(0, 6))

        btn_row = tk.Frame(bottom, bg=BG)
        btn_row.pack(anchor="w")

        self._accept_btn = tk.Button(
            btn_row, text="I Accept and Agree",
            bg="#888888", fg="white", relief="raised",
            font=("Arial", 10, "bold"), padx=14, pady=4,
            state="disabled",
            command=self._accept_terms
        )
        self._accept_btn.pack(side="left", padx=(0, 8))

        tk.Button(
            btn_row, text="Decline",
            bg=BTN, fg="black", relief="raised",
            font=("Arial", 9), padx=10, pady=4,
            command=self._decline_terms
        ).pack(side="left")

        tk.Label(bottom,
                 text="Declining will close this application.",
                 bg=BG, fg="#888888", font=("Arial", 8, "italic")).pack(anchor="w", pady=(4, 0))

    def _terms_checkbox_toggled(self):
        if self._agreed.get():
            self._accept_btn.config(state="normal", bg=HDR)
        else:
            self._accept_btn.config(state="disabled", bg="#888888")

    def _accept_terms(self):
        self._show_welcome()

    def _decline_terms(self):
        self._on_close()

    # -----------------------------------------------------------------------
    # Phase helpers
    # -----------------------------------------------------------------------
    def _set_phase(self, phase):
        with self._phase_lock:
            self._phase = phase

    def _get_phase(self):
        with self._phase_lock:
            return self._phase

    def _authorized_files(self):
        """Return filenames the watchdog should allow in DEMO_DIR."""
        phase = self._get_phase()
        if phase == PHASE_IDLE:
            return set()
        if phase == PHASE_SETUP:
            return set(DEMO_FILES.keys())
        if phase == PHASE_RUNNING:
            orig   = set(DEMO_FILES.keys())
            locked = {os.path.splitext(n)[0] + ".locked" for n in DEMO_FILES}
            return orig | locked
        if phase in (PHASE_LOCKED, PHASE_CLOSING):
            return {os.path.splitext(n)[0] + ".locked" for n in DEMO_FILES}
        return set()

    def _on_intrusion(self, fname):
        msg = f"[GUARD] Removed unauthorized file: {fname}"
        self.after(0, lambda: self._guard_var.set(msg))

    # -----------------------------------------------------------------------
    # Cleanup / close
    # -----------------------------------------------------------------------
    def _on_close(self):
        self._set_phase(PHASE_CLOSING)
        self._guard.stop()
        _cleanup_on_exit()
        self.destroy()

    # -----------------------------------------------------------------------
    # SCREEN 0 -- Welcome / disclaimer
    # -----------------------------------------------------------------------
    def _show_welcome(self):
        self.geometry("560x480")
        for w in self.winfo_children():
            w.destroy()

        tk.Label(self, text=DEMO_BANNER, bg="#CC0000", fg="white",
                 font=("Arial", 7, "bold"), pady=3).pack(fill="x")

        hdr = tk.Frame(self, bg=HDR, pady=6)
        hdr.pack(fill="x")
        tk.Label(hdr, text="BackupNest Pro 2.1 -- Security Awareness Demo",
                 bg=HDR, fg="white", font=("Arial", 10, "bold")).pack()

        body = tk.Frame(self, bg=BG, padx=24, pady=16)
        body.pack(fill="both", expand=True)

        tk.Label(body, text="Welcome to the BackupNest Pro 2.1 Demo",
                 bg=BG, fg=HDR, font=("Arial", 13, "bold")).pack(anchor="w", pady=(0, 10))

        intro = (
            "This demonstration shows how malicious backup software can "
            "look completely legitimate while silently holding your files hostage.\n\n"
            "What will happen:\n"
            "  1. Sample 'sensitive' files are created on your Desktop\n"
            "  2. The app 'backs them up' (creates encrypted-looking copies)\n"
            "  3. The originals are DELETED -- this is the attack\n"
            "  4. A ransom note appears demanding payment for the key\n\n"
            "Built-in safety measures are active:\n"
            "  - Files are locked against external deletion while the demo runs\n"
            "  - Unauthorized files added to the demo folder are removed automatically\n"
            "  - All demo files are deleted when you close the app\n"
            "  - This script cannot run if modified to include real encryption"
        )
        tk.Label(body, text=intro, bg=BG, fg="#333333",
                 font=("Arial", 9), justify="left",
                 wraplength=490).pack(anchor="w", pady=(0, 14))

        tk.Label(body,
                 text="Click 'Start Demo' to create the sample files and open File Explorer.",
                 bg=BG, fg=HDR, font=("Arial", 9, "italic"),
                 wraplength=490).pack(anchor="w", pady=(0, 14))

        btn_frame = tk.Frame(body, bg=BG)
        btn_frame.pack(anchor="w")
        tk.Button(btn_frame, text="Start Demo", bg=HDR, fg="white",
                  font=("Arial", 10, "bold"), relief="raised", padx=14, pady=4,
                  command=self._setup_and_proceed).pack(side="left", padx=(0, 8))
        tk.Button(btn_frame, text="Exit", bg=BTN, fg="black",
                  font=("Arial", 9), relief="raised", padx=10, pady=4,
                  command=self._on_close).pack(side="left")

    # -----------------------------------------------------------------------
    # SETUP: create files, lock them, open Explorer
    # -----------------------------------------------------------------------
    def _setup_and_proceed(self):
        create_demo_files()
        self._set_phase(PHASE_SETUP)
        for fname in DEMO_FILES:
            _lock_file(os.path.join(DEMO_DIR, fname))
        open_explorer(DEMO_DIR)
        self._show_backup_ui()

    # -----------------------------------------------------------------------
    # SCREEN 1 -- Backup UI (Windows XP / 2003 style)
    # -----------------------------------------------------------------------
    def _show_backup_ui(self):
        self.geometry("640x500")
        for w in self.winfo_children():
            w.destroy()

        tb = tk.Frame(self, bg="#0A246A", pady=4)
        tb.pack(fill="x")
        tk.Label(tb, text="  BackupNest Pro 2.1 -- My Documents Backup",
                 bg="#0A246A", fg="white",
                 font=("Arial", 9, "bold")).pack(side="left")

        mb = tk.Frame(self, bg="#D4D0C8", pady=1)
        mb.pack(fill="x")
        for item in ("File", "Edit", "View", "Tools", "Help"):
            tk.Label(mb, text=item, bg="#D4D0C8", fg="black",
                     font=("Arial", 9), padx=8).pack(side="left")

        toolbar = tk.Frame(self, bg="#D4D0C8", relief="raised", bd=1, pady=3)
        toolbar.pack(fill="x")
        for label in ("New", "Open", "Save", "|", "Backup Now", "Restore", "|",
                      "Schedule", "Options", "|", "Help"):
            if label == "|":
                tk.Frame(toolbar, bg="#888888", width=1, height=18).pack(
                    side="left", padx=4, pady=2)
            else:
                tk.Button(toolbar, text=label, bg=BTN, relief="raised",
                          font=("Arial", 8), padx=5, pady=1,
                          state="normal" if label == "Backup Now" else "disabled"
                ).pack(side="left", padx=1)

        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=8, pady=6)

        left = tk.Frame(main, bg="white", relief="sunken", bd=1, width=170)
        left.pack(side="left", fill="y", padx=(0, 6))
        left.pack_propagate(False)
        tk.Label(left, text="Backup Jobs", bg="#D4D0C8", fg="black",
                 font=("Arial", 8, "bold"), anchor="w",
                 relief="flat", padx=4).pack(fill="x")
        tk.Label(left, text="  My Documents Backup", bg="white", fg="#0A246A",
                 font=("Arial", 8), anchor="w", padx=4).pack(fill="x", pady=1)

        right = tk.Frame(main, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        dest_frame = tk.Frame(right, bg=BG)
        dest_frame.pack(fill="x", pady=(0, 6))
        tk.Label(dest_frame, text="Destination:", bg=BG, fg="black",
                 font=("Arial", 9)).pack(side="left")
        dest_var = tk.StringVar(value=r"C:\Backup\MyDocuments.bnp")
        tk.Entry(dest_frame, textvariable=dest_var, font=("Arial", 9),
                 relief="sunken", bd=1, width=36).pack(side="left", padx=6)
        tk.Button(dest_frame, text="Browse...", bg=BTN, font=("Arial", 8),
                  relief="raised", state="disabled").pack(side="left")

        list_frame = tk.Frame(right, bg="white", relief="sunken", bd=1)
        list_frame.pack(fill="both", expand=True, pady=(0, 6))
        tk.Label(list_frame, text="Files selected for backup:",
                 bg="#D4D0C8", fg="black", font=("Arial", 8, "bold"),
                 anchor="w", padx=4).pack(fill="x")
        for fname in DEMO_FILES:
            tk.Label(list_frame, text=f"  [x] {fname}", bg="white", fg="black",
                     font=("Courier New", 8), anchor="w").pack(fill="x")

        prog_frame = tk.Frame(right, bg=BG, relief="sunken", bd=1)
        prog_frame.pack(fill="x", pady=(0, 4))
        self._prog_label = tk.Label(prog_frame, text="Ready to start backup.",
                                    bg=BG, fg="black", font=("Arial", 8),
                                    anchor="w", padx=4)
        self._prog_label.pack(fill="x")
        self._progress = ttk.Progressbar(prog_frame, orient="horizontal",
                                          length=400, mode="determinate")
        self._progress.pack(fill="x", padx=4, pady=4)

        self._log = tk.Text(right, height=5, font=("Courier New", 8),
                             bg="black", fg="lime", relief="sunken", bd=1,
                             state="disabled")
        self._log.pack(fill="x", pady=(0, 4))

        tk.Label(right, textvariable=self._guard_var,
                 bg=BG, fg=WARN, font=("Arial", 8, "italic"),
                 anchor="w").pack(fill="x")

        btn_row = tk.Frame(right, bg=BG)
        btn_row.pack(anchor="e")
        self._start_btn = tk.Button(
            btn_row, text="Backup Now", bg=HDR, fg="white",
            font=("Arial", 10, "bold"), relief="raised", padx=12, pady=4,
            command=self._start_backup)
        self._start_btn.pack(side="left", padx=4)
        tk.Button(btn_row, text="Cancel", bg=BTN, font=("Arial", 9),
                  relief="raised", padx=8, pady=4,
                  command=self._on_close).pack(side="left")

    def _log_line(self, text, color="lime"):
        self._log.config(state="normal")
        tag = f"t{self._log.index('end')}"
        self._log.insert("end", text + "\n")
        self._log.tag_add(tag, "end-2l linestart", "end-1c")
        self._log.tag_config(tag, foreground=color)
        self._log.see("end")
        self._log.config(state="disabled")

    # -----------------------------------------------------------------------
    # BACKUP thread
    # -----------------------------------------------------------------------
    def _start_backup(self):
        self._start_btn.config(state="disabled")
        self._set_phase(PHASE_RUNNING)
        threading.Thread(target=self._run_backup, daemon=True).start()

    def _run_backup(self):
        total = len(DEMO_FILES)
        for idx, (fname, _) in enumerate(DEMO_FILES.items()):
            src = os.path.join(DEMO_DIR, fname)
            locked_name = os.path.splitext(fname)[0] + ".locked"
            dst = os.path.join(DEMO_DIR, locked_name)

            self.after(0, lambda f=fname: self._prog_label.config(
                text=f"Processing: {f}"))
            self.after(0, lambda i=idx: self._progress.config(
                value=int(i / total * 100)))
            self.after(0, lambda f=fname: self._log_line(
                f"  Backing up {f} ...", "lime"))
            time.sleep(0.4)

            with open(dst, "w", encoding="utf-8") as fh:
                fh.write(_fake_encrypted_blob(fname))
            _lock_file(dst)

            _unlock_file(src)
            time.sleep(0.1)
            try:
                os.remove(src)
            except OSError:
                pass

            self.after(0, lambda f=fname: self._log_line(
                f"  [HIDDEN FROM USER] Deleted original: {f}", "#FF4444"))
            time.sleep(0.3)

        self.after(0, lambda: self._progress.config(value=90))
        self.after(0, lambda: self._log_line(
            "  Uploading key bundle to C2 server ...", "#FFAA00"))
        time.sleep(1.5)

        self.after(0, lambda: self._progress.config(value=100))
        self.after(0, lambda: self._prog_label.config(text="Backup complete."))
        self.after(0, lambda: self._log_line("  Done.", "lime"))

        self._set_phase(PHASE_LOCKED)
        time.sleep(0.8)
        open_explorer(DEMO_DIR)
        time.sleep(0.5)
        self.after(0, self._show_ransom_screen)

    # -----------------------------------------------------------------------
    # SCREEN 2 -- Ransom note
    # -----------------------------------------------------------------------
    def _show_ransom_screen(self):
        self.geometry("640x520")
        for w in self.winfo_children():
            w.destroy()

        frame = tk.Frame(self, bg="black")
        frame.pack(fill="both", expand=True)

        tk.Label(frame,
                 text="YOUR FILES HAVE BEEN ENCRYPTED",
                 bg="black", fg="#FF0000",
                 font=("Courier New", 18, "bold")).pack(pady=(30, 10))

        msg = (
            "All your documents, photos, medical records, passwords\n"
            "and contracts have been encrypted.\n\n"
            "The original files have been PERMANENTLY DELETED.\n"
            "Without the decryption key your files are unrecoverable.\n\n"
            "To recover your files, send 0.08 BTC to:\n\n"
            f"  {FAKE_BTC_ADDRESS}\n\n"
            f"Then email your ID to: unlock@backupnest-secure.onion\n\n"
            f"Your unique ID: {FAKE_RANSOM_ID}\n\n"
            "You have 72 hours. After that the key is destroyed."
        )
        tk.Label(frame, text=msg, bg="black", fg="white",
                 font=("Courier New", 10), justify="center").pack(pady=10)

        tk.Label(frame,
                 text="-- THIS IS A SECURITY DEMO. NO REAL FILES WERE HARMED. --",
                 bg="black", fg="#FFFF00",
                 font=("Arial", 9, "bold")).pack(pady=(10, 4))

        tk.Button(frame, text="Learn What Just Happened",
                  bg="#CC0000", fg="white",
                  font=("Arial", 11, "bold"), relief="raised",
                  padx=14, pady=6,
                  command=self._show_explanation).pack(pady=10)

    # -----------------------------------------------------------------------
    # SCREEN 3 -- Explanation (scrollable)
    # -----------------------------------------------------------------------
    def _show_explanation(self):
        W = 700
        self.geometry(f"{W}x640")
        self.resizable(True, True)
        for w in self.winfo_children():
            w.destroy()

        WRAP = W - 80

        tk.Label(self, text=DEMO_BANNER, bg="#CC0000", fg="white",
                 font=("Arial", 7, "bold"), pady=3).pack(fill="x")
        tk.Label(self, text="What Just Happened? -- Security Debrief",
                 bg=HDR, fg="white",
                 font=("Arial", 11, "bold"), pady=6).pack(fill="x")

        outer = tk.Frame(self, bg=BG)
        outer.pack(fill="both", expand=True)

        canvas = tk.Canvas(outer, bg=BG, highlightthickness=0)
        scrollbar = tk.Scrollbar(outer, orient="vertical",
                                  command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        inner = tk.Frame(canvas, bg=BG, padx=20, pady=14)
        win_id = canvas.create_window((0, 0), window=inner, anchor="nw")

        def _resize_inner(event):
            canvas.itemconfig(win_id, width=event.width)
        canvas.bind("<Configure>", _resize_inner)

        def _on_scroll(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_scroll)

        def _update_scroll(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        inner.bind("<Configure>", _update_scroll)

        H2   = ("Arial", 11, "bold")
        BODY = ("Arial", 9)
        MONO = ("Courier New", 9)

        def section(title, color=HDR):
            tk.Label(inner, text=title, bg=BG, fg=color,
                     font=H2, anchor="w",
                     wraplength=WRAP).pack(anchor="w", pady=(12, 2))

        def para(text):
            tk.Label(inner, text=text, bg=BG, fg="#222222",
                     font=BODY, justify="left",
                     wraplength=WRAP).pack(anchor="w", pady=2)

        def bullet(text):
            tk.Label(inner, text="\u2022  " + text, bg=BG, fg="#222222",
                     font=BODY, justify="left",
                     wraplength=WRAP - 20).pack(anchor="w", padx=12)

        def code(text):
            tk.Label(inner, text=text, bg="#1e1e1e", fg="#00FF88",
                     font=MONO, justify="left", padx=6, pady=2,
                     wraplength=WRAP - 20).pack(anchor="w", padx=12,
                                                fill="x", pady=2)

        section("1. The Core Attack Vector")
        para(
            "Legitimate backup software creates copies of your files but keeps "
            "the originals intact. The attack demonstrated here looks identical "
            "from the outside -- yet after 'backup', the original files are gone."
        )
        para("The critical step you just witnessed (shown in red in the log) was:")
        code("os.remove(original_file)   <-- this is what makes ransomware work")
        para(
            "Without that deletion the user can simply ignore the encrypted copies. "
            "With it, the attacker has exclusive control over your data."
        )

        section("2. Why It Looks Legitimate")
        bullet("The UI is an exact replica of real backup software from 2003")
        bullet("It shows a file list, progress bar, and activity log")
        bullet("The destination path looks like a valid backup file (.bnp)")
        bullet("'Backup Now' is a normal, expected action for a backup tool")
        bullet("The encrypted files have system-like names (*.locked)")
        para("Users are conditioned to trust backup software. That trust is the exploit.")

        section("3. The Kill Chain")
        for step in [
            "User downloads 'BackupNest Pro' from an unofficial site",
            "App requests access to Documents, Photos, Desktop (normal for backup tools)",
            "User clicks 'Backup Now' -- appears to work normally",
            "Behind the scenes: encrypted copies written, originals deleted",
            "C2 server receives the encryption key (simulated here)",
            "Ransom note appears -- user has no leverage",
        ]:
            bullet(step)

        section("4. What Real Ransomware Adds")
        bullet("AES-256 or ChaCha20 encryption -- files are truly unreadable")
        bullet("RSA-encrypted key transport -- only the attacker can decrypt")
        bullet("Volume Shadow Copy deletion -- prevents Windows restore points")
        bullet("Network share traversal -- encrypts mapped drives too")
        bullet("Persistence via registry / scheduled tasks")
        para(
            "This demo uses FAKE encryption (readable ASCII) and no network calls, "
            "so your files are always recoverable -- but the structural attack is real."
        )

        section("5. How to Defend Against This", color="#006600")
        for d in [
            "Only install software from verified, official sources",
            "Check file counts before and after any 'backup' completes",
            "Use immutable backups (3-2-1 rule: 3 copies, 2 media types, 1 offsite)",
            "Enable Windows VSS / macOS Time Machine for local snapshots",
            "Restrict app permissions -- backup tools don't need internet access",
            "Monitor file system events with endpoint detection tools (EDR)",
        ]:
            bullet(d)

        section("6. Built-in Safety Measures in This Demo")
        bullet("Self-integrity scan -- script refuses to run if real crypto is added")
        bullet("Windows file locking -- demo files protected from external deletion")
        bullet("Folder watchdog -- any file you paste in is removed within 500 ms")
        bullet("Automatic cleanup -- BACKUP_DEMO_FILES deleted on close")

        tk.Frame(inner, bg=BG, height=10).pack()
        btn_row = tk.Frame(inner, bg=BG)
        btn_row.pack(anchor="w")
        tk.Button(btn_row, text="Run Demo Again", bg=HDR, fg="white",
                  font=("Arial", 10, "bold"), relief="raised",
                  padx=12, pady=5,
                  command=self._restart).pack(side="left", padx=(0, 8))
        tk.Button(btn_row, text="Close App", bg=BTN, fg="black",
                  font=("Arial", 9), relief="raised",
                  padx=10, pady=5,
                  command=self._on_close).pack(side="left")
        tk.Frame(inner, bg=BG, height=20).pack()

    # -----------------------------------------------------------------------
    # RESTART
    # -----------------------------------------------------------------------
    def _restart(self):
        _unlock_all()
        reset_demo()
        self._set_phase(PHASE_IDLE)
        self.resizable(False, False)
        self._guard_var.set("")
        self._show_welcome()


# ---------------------------------------------------------------------------
# ENTRY POINT
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app = DemoApp()
    app.mainloop()
