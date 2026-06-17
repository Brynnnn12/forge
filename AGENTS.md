# Forge — Pentest Engagement Folder Generator

Generates standardized pentest engagement folder structures. By [brynnnn12](https://github.com/brynnnn12).

## Quick start

```bash
python setup/forge/forge.py -t example.com
python setup/forge/forge.py -t example.com -o ~/projects
python setup/forge/forge.py -t target1 target2
```

## Output structure

```
engagements/
└── target.com/
    ├── notes.md                   # Scope, hipotesis, catatan umum
    ├── checklist.md               # Progress checklist per tahap
    ├── 01-recon/
    │   ├── subdomains.txt
    │   ├── ports.txt
    │   ├── tech-stack.txt
    │   ├── wayback.txt
    │   ├── cloud-assets.txt
    │   └── screenshots/
    ├── 02-enumeration/
    │   ├── endpoints.txt
    │   ├── params.txt
    │   ├── js-endpoints.txt
    │   ├── api-docs/
    │   └── vhosts.txt
    ├── 03-testing/
    │   ├── A01-broken-access-control/
    │   │   └── findings.md
    │   ├── A02-crypto-failures/
    │   │   └── findings.md
    │   ├── A03-injection/
    │   │   └── findings.md
    │   ├── A04-insecure-design/
    │   │   └── findings.md
    │   ├── A05-security-misconfig/
    │   │   └── findings.md
    │   ├── A06-vulnerable-components/
    │   │   └── findings.md
    │   ├── A07-auth-failures/
    │   │   └── findings.md
    │   ├── A08-data-integrity-failures/
    │   │   └── findings.md
    │   ├── A09-logging-monitoring-failures/
    │   │   └── findings.md
    │   └── A10-ssrf/
    │       └── findings.md
    └── reports/
```

## Important constraints

- Python 3.10+ required.
- `.venv/`, `__pycache__/`, `output/`, `reports/`, `workspace/` are gitignored.
- Author: [brynnnn12](https://github.com/brynnnn12)
