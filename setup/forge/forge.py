from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Tuple

AUTHOR = "brynnnn12"
VERSION = "1.3"

BANNER = rf"""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║   BBBB   RRRR   Y   Y  N   N  N   N  N   N  N   N                          ║
║   B   B  R   R   Y Y   NN  N  NN  N  NN  N  NN  N                          ║
║   BBBB   RRRR     Y    N N N  N N N  N N N  N N N                          ║
║   B   B  R  R     Y    N  NN  N  NN  N  NN  N  NN                          ║
║   BBBB   R   R    Y    N   N  N   N  N   N  N   N                          ║
║                                                                            ║
║   Forge v{VERSION:<5}  Pentest engagement folder generator                 ║
║   {AUTHOR:<67}                                                             ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
"""

VULN_DIRS: List[Tuple[str, str]] = [
    ("A01-broken-access-control", "Broken Access Control"),
    ("A02-crypto-failures", "Cryptographic Failures"),
    ("A03-injection", "Injection (SQLi, XSS, Command)"),
    ("A04-insecure-design", "Insecure Design"),
    ("A05-security-misconfig", "Security Misconfiguration"),
    ("A06-vulnerable-components", "Vulnerable & Outdated Components"),
    ("A07-auth-failures", "Identification & Auth Failures"),
    ("A08-data-integrity-failures", "Software & Data Integrity Failures"),
    ("A09-logging-monitoring-failures", "Logging & Monitoring Failures"),
    ("A10-ssrf", "Server-Side Request Forgery"),
]

# NOTE: "03-testing" tidak didaftarkan di sini lagi karena folder dan isinya
# (subfolder A01-A10) sudah otomatis dibuat oleh loop VULN_DIRS di create_structure().
STRUCTURE: List[Tuple[str, str, str]] = [
    ("01-recon", "dir", ""),
    ("01-recon/subdomains.txt", "file", ""),
    ("01-recon/ports.txt", "file", ""),
    ("01-recon/tech-stack.txt", "file", ""),
    ("01-recon/wayback.txt", "file", ""),
    ("01-recon/cloud-assets.txt", "file", ""),
    ("01-recon/screenshots", "dir", ""),
    ("02-enumeration", "dir", ""),
    ("02-enumeration/endpoints.txt", "file", ""),
    ("02-enumeration/params.txt", "file", ""),
    ("02-enumeration/js-endpoints.txt", "file", ""),
    ("02-enumeration/api-docs", "dir", ""),
    ("02-enumeration/vhosts.txt", "file", ""),
    ("reports", "dir", ""),
]

# Daftar tugas per tahap: setiap item punya target ("apa yang dicari") dan
# tool yang dipakai untuk mengerjakannya. Dipakai untuk mengisi checklist.md
# supaya tiap baris langsung jelas: cari apa, pakai apa, output ke mana.
TASKS_BY_STAGE: List[Tuple[str, List[Tuple[str, str, str]]]] = [
    ("Subdomain Enumeration", [
        ("Kumpulkan subdomain dari sumber pasif (cert transparency, search engine, dataset publik)", "subfinder, amass, assetfinder, findomain, chaos", "01-recon/subdomains.txt"),
    ]),
    ("DNS Resolving / Probing", [
        ("Resolve subdomain jadi IP, buang yang tidak hidup / NXDOMAIN", "dnsx, puredns, massdns", "01-recon/subdomains.txt"),
    ]),
    ("Port Scanning", [
        ("Scan port terbuka pada host yang sudah resolve", "nmap, masscan, naabu", "01-recon/ports.txt"),
    ]),
    ("HTTP Probing & Screenshot", [
        ("Cek host mana yang punya layanan HTTP/HTTPS hidup", "httpx", "01-recon/subdomains.txt"),
        ("Screenshot tiap host hidup untuk overview visual cepat", "gowitness, aquatone", "01-recon/screenshots/"),
    ]),
    ("Tech Stack Fingerprinting", [
        ("Identifikasi framework, CMS, versi server, dan kemungkinan CVE publik", "whatweb, wappalyzer, webanalyze", "01-recon/tech-stack.txt"),
    ]),
    ("Historical URL / Wayback", [
        ("Kumpulkan URL lama yang mungkin masih aktif tapi terlupakan", "waybackurls, gau, gauplus", "01-recon/wayback.txt"),
    ]),
    ("Cloud Asset / Takeover Check", [
        ("Cari storage bucket terbuka (S3, GCS, Azure Blob) dan cek subdomain takeover", "cloud_enum, S3Scanner, subjack, nuclei (template takeover)", "01-recon/cloud-assets.txt"),
    ]),
    ("Endpoint Discovery / Crawling", [
        ("Crawl dan brute force untuk temukan path/endpoint tersembunyi", "katana, ffuf, dirsearch, feroxbuster, gospider", "02-enumeration/endpoints.txt"),
        ("Path yang balas 401/403 di-bruteforce lebih dalam, cari sub-path yang lupa dilindungi auth", "ffuf, feroxbuster", "02-enumeration/endpoints.txt"),
    ]),
    ("JS File Analysis", [
        ("Temukan file JS yang dimuat, lalu extract endpoint dan secret yang ter-hardcode", "subjs, linkfinder, secretfinder, getJS", "02-enumeration/js-endpoints.txt"),
    ]),
    ("Parameter Discovery", [
        ("Temukan parameter tersembunyi pada tiap endpoint (GET/POST/JSON)", "arjun, paramspider, x8", "02-enumeration/params.txt"),
    ]),
    ("Virtual Host Scanning", [
        ("Cek apakah ada aplikasi lain (staging/internal) nyangkut di IP yang sama", "ffuf (vhost mode), gobuster vhost", "02-enumeration/vhosts.txt"),
    ]),
    ("Vulnerability Scanning (umum)", [
        ("Jalankan scan otomatis berbasis template/signature sebagai langkah awal sebelum manual testing", "nuclei, nikto", "03-testing/"),
    ]),
]


def _format_tasks_checklist() -> str:
    """Format TASKS_BY_STAGE jadi checklist markdown: target + tool + output per baris."""
    lines = []
    for stage, tasks in TASKS_BY_STAGE:
        lines.append(f"\n**{stage}**")
        for target_desc, tools, output in tasks:
            lines.append(f"- [ ] {target_desc}")
            lines.append(f"      Tools: `{tools}`")
            lines.append(f"      Output: `{output}`")
    return "\n".join(lines)


def _format_tools_markdown() -> str:
    """Format ringkas tool per tahap, dipakai di notes.md sebagai referensi cepat.

    Tiap task bisa punya string tools gabungan ("ffuf, feroxbuster"), jadi
    di-split per koma dulu sebelum dedup supaya nama tool yang sama tidak
    muncul dobel ketika beberapa task di tahap yang sama berbagi tool.
    """
    lines = []
    for stage, tasks in TASKS_BY_STAGE:
        seen: List[str] = []
        for _, tools_str, _ in tasks:
            for tool in tools_str.split(", "):
                if tool not in seen:
                    seen.append(tool)
        lines.append(f"- **{stage}:** {', '.join(seen)}")
    return "\n".join(lines)


NOTES_TEMPLATE = """# {target} \u2014 Investigation Notes

**Target:** {target}
**Created:** {date}
**Author:** {author}

## Scope

## Tools yang Dipakai

{tools_block}

## Priority Targets

> Tulis endpoint/aset mana yang ditest lebih dulu dan kenapa
> (contoh: endpoint baru muncul, menangani data sensitif, tech stack ada CVE publik)

- 

## Attack Surface

## Findings

### [F-001] Title

**Severity:**
**Status:** Open
**Description:**
**Evidence:**
**Remediation:**

## Vulnerability Flow

```
[Entry Point] -> [Exploit] -> [Impact]
```

## Remediation Summary

"""

CHECKLIST_TEMPLATE = """# Checklist \u2014 {target}

> Format tiap item: target pencarian, tool yang dipakai, dan file output.
> Centang setelah selesai dikerjakan DAN hasilnya sudah disimpan ke file output.

## Recon & Enumeration
{tasks_checklist}

## Testing (OWASP Top 10)
- [ ] A01 Broken Access Control
- [ ] A02 Cryptographic Failures
- [ ] A03 Injection
- [ ] A04 Insecure Design
- [ ] A05 Security Misconfiguration
- [ ] A06 Vulnerable & Outdated Components
- [ ] A07 Identification & Auth Failures
- [ ] A08 Software & Data Integrity Failures
- [ ] A09 Logging & Monitoring Failures
- [ ] A10 SSRF

## Reporting
- [ ] Draft report ditulis di reports/
- [ ] Report disubmit ke program
- [ ] Follow-up status triage
"""

FINDINGS_TEMPLATE = """# [{vuln_title}] Judul Singkat Bug

**Target:** {target}
**Date Found:** {date}
**Author:** {author}

---

## 1. Summary

> Ringkas dalam 1-3 kalimat: apa bug-nya, di mana lokasinya, kenapa berbahaya.

## 2. Vulnerability Classification

| Field | Value |
|---|---|
| OWASP Category | {vuln_title} |
| CWE | (contoh: CWE-79) |
| CVSS 3.1 Score | (contoh: 7.5 - High) |
| CVSS Vector | (contoh: AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:N/A:N) |

## 3. Affected Component

- **URL/Endpoint:**
- **Parameter:**
- **HTTP Method:**
- **Affected Versions (jika ada):**

## 4. Severity & Status

**Severity:** Critical / High / Medium / Low / Info
**Status:** Open / Confirmed / Reported / Triaged / Fixed / Duplicate / N/A

## 5. Description

> Jelaskan root cause teknis: kenapa bug ini bisa terjadi (kurang validasi input, broken auth check, dst).

## 6. Steps to Reproduce

1.
2.
3.

## 7. Proof of Concept

### Request

```http

```

### Response

```http

```

### Payload yang dipakai

```

```

### Screenshot / Video

> (lampirkan path file atau link)

## 8. Impact

> Jelaskan dampak nyata jika dieksploitasi (data apa yang bocor, akses apa yang didapat, skala dampak ke user/bisnis). Hindari klaim teoretis tanpa bukti konkret.

## 9. Suggested Remediation

> Saran perbaikan teknis yang spesifik, bukan cuma "perbaiki validasi input".

## 10. Timeline

| Tanggal | Event |
|---|---|
| {date} | Bug ditemukan |
| | Report disubmit |
| | Triage oleh tim security |
| | Status diupdate / bounty diterima |

## 11. References

> Link CWE/CVE terkait, artikel teknik yang relevan, dsb.

"""

PATHS_PS1_TEMPLATE = """# Forge \u2014 path variables untuk target {target}
# Cara pakai: cd engagements/{target}; . .\\_paths.ps1

$TARGET = "{target}"

# 01-recon
$SUBDOMAINS = "01-recon/subdomains.txt"
$PORTS = "01-recon/ports.txt"
$TECHSTACK = "01-recon/tech-stack.txt"
$WAYBACK = "01-recon/wayback.txt"
$CLOUDASSETS = "01-recon/cloud-assets.txt"
$SCREENSHOTS = "01-recon/screenshots"

# 02-enumeration
$ENDPOINTS = "02-enumeration/endpoints.txt"
$PARAMS = "02-enumeration/params.txt"
$JSENDPOINTS = "02-enumeration/js-endpoints.txt"
$APIDOCS = "02-enumeration/api-docs"
$VHOSTS = "02-enumeration/vhosts.txt"

# 03-testing
$A01 = "03-testing/A01-broken-access-control"
$A02 = "03-testing/A02-crypto-failures"
$A03 = "03-testing/A03-injection"
$A04 = "03-testing/A04-insecure-design"
$A05 = "03-testing/A05-security-misconfig"
$A06 = "03-testing/A06-vulnerable-components"
$A07 = "03-testing/A07-auth-failures"
$A08 = "03-testing/A08-data-integrity-failures"
$A09 = "03-testing/A09-logging-monitoring-failures"
$A10 = "03-testing/A10-ssrf"

# reports
$REPORTS = "reports"

# root files
$NOTES = "notes.md"
$CHECKLIST = "checklist.md"
"""


def create_structure(base: Path, targets: List[str], no_notes: bool = False,
                     no_checklist: bool = False) -> dict:
    created: dict = {"dirs": [], "files": []}
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    tools_block = _format_tools_markdown()
    tasks_checklist = _format_tasks_checklist()

    for target in targets:
        target_dir = base / target

        for rel_path, kind, _ in STRUCTURE:
            path = target_dir / rel_path
            try:
                if kind == "dir":
                    path.mkdir(parents=True, exist_ok=True)
                    created["dirs"].append(str(path))
                else:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    if not path.exists():
                        path.write_text("", encoding="utf-8")
                        created["files"].append(str(path))
            except (OSError, PermissionError) as exc:
                logging.warning("Failed to create %s: %s", path, exc)

        for dir_name, vuln_title in VULN_DIRS:
            vuln_dir = target_dir / "03-testing" / dir_name
            try:
                vuln_dir.mkdir(parents=True, exist_ok=True)
                created["dirs"].append(str(vuln_dir))
                findings = vuln_dir / "findings.md"
                if not findings.exists():
                    findings.write_text(
                        FINDINGS_TEMPLATE.format(
                            target=target, date=now, author=AUTHOR,
                            vuln_title=vuln_title,
                        ),
                        encoding="utf-8",
                    )
                    created["files"].append(str(findings))
            except (OSError, PermissionError) as exc:
                logging.warning("Failed to create %s: %s", vuln_dir, exc)

        if not no_notes:
            notes = target_dir / "notes.md"
            try:
                if not notes.exists():
                    notes.write_text(
                        NOTES_TEMPLATE.format(
                            target=target, date=now, author=AUTHOR,
                            tools_block=tools_block,
                        ),
                        encoding="utf-8",
                    )
                    created["files"].append(str(notes))
            except (OSError, PermissionError) as exc:
                logging.warning("Failed to write %s: %s", notes, exc)

        if not no_checklist:
            checklist = target_dir / "checklist.md"
            try:
                if not checklist.exists():
                    checklist.write_text(
                        CHECKLIST_TEMPLATE.format(
                            target=target, date=now, author=AUTHOR,
                            tasks_checklist=tasks_checklist,
                        ),
                        encoding="utf-8",
                    )
                    created["files"].append(str(checklist))
            except (OSError, PermissionError) as exc:
                logging.warning("Failed to write %s: %s", checklist, exc)

        paths_ps1 = target_dir / "_paths.ps1"
        try:
            if not paths_ps1.exists():
                paths_ps1.write_text(
                    PATHS_PS1_TEMPLATE.format(target=target),
                    encoding="utf-8",
                )
                created["files"].append(str(paths_ps1))
        except (OSError, PermissionError) as exc:
            logging.warning("Failed to write %s: %s", paths_ps1, exc)

    return created


def print_tree(base: Path, targets: List[str]) -> None:
    for i, target in enumerate(targets):
        prefix = "\u2514\u2500\u2500 " if i == len(targets) - 1 else "\u251c\u2500\u2500 "
        print(f"{prefix}{target}/")
        _print_tree_rec(base / target, prefix="    " if i == len(targets) - 1 else "\u2502   ")


def _print_tree_rec(path: Path, prefix: str = "") -> None:
    if not path.is_dir():
        return
    items = sorted(path.iterdir(), key=lambda x: (not x.is_dir(), x.name))
    for j, item in enumerate(items):
        is_last = j == len(items) - 1
        item_prefix = "\u2514\u2500\u2500 " if is_last else "\u251c\u2500\u2500 "
        if item.is_dir():
            print(f"{prefix}{item_prefix}{item.name}/")
            ext = "    " if is_last else "\u2502   "
            _print_tree_rec(item, prefix + ext)
        else:
            size = item.stat().st_size
            label = f"  ({size} bytes)" if size > 0 else ""
            print(f"{prefix}{item_prefix}{item.name}{label}")


def main() -> int:
    try:
        parser = argparse.ArgumentParser(
            prog="forge.py",
            description="Generate pentest engagement folder structure",
            epilog=(
                "Examples:\n"
                "  python forge.py -t example.com\n"
                "  python forge.py -t target1 target2\n"
                "  python forge.py -t example.com -o ~/projects\n"
                "  python forge.py -t example.com --no-notes\n\n"
                "Author: brynnnn12  |  https://github.com/brynnnn12"
            ),
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )
        parser.add_argument(
            "-t", "--targets", nargs="+", required=True, metavar="TARGET",
            help="Target name(s) (e.g. example.com)",
        )
        parser.add_argument(
            "-o", "--output", default="engagements",
            help="Output directory (default: engagements)",
        )
        parser.add_argument("--no-notes", action="store_true", help="Skip notes.md creation")
        parser.add_argument("--no-checklist", action="store_true", help="Skip checklist.md creation")
        parser.add_argument(
            "--version", action="version",
            version=f"Forge v{VERSION} \u2014 {AUTHOR}",
        )

        args = parser.parse_args()
        targets = args.targets
        base = Path(args.output).resolve()
        base.mkdir(parents=True, exist_ok=True)

        print(BANNER)
        print(f"  Output: {base}")
        print(f"  Targets: {', '.join(targets)}\n")

        result = create_structure(
            base, targets,
            no_notes=args.no_notes,
            no_checklist=args.no_checklist,
        )
        print(f"  Created {len(result['dirs'])} directories, {len(result['files'])} files\n")
        print_tree(base, targets)
        print()
        print("  \u2500\u2500 Structure created \u2500\u2500")
        return 0

    except (KeyboardInterrupt, EOFError):
        print("\n  [!] Interrupted")
        return 130
    except Exception as exc:
        logging.exception("Forge failed")
        print(f"\n  Error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())