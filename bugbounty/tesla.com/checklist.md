# Checklist — tesla.com

> Format tiap item: target pencarian, tool yang dipakai, dan file output.
> Centang setelah selesai dikerjakan DAN hasilnya sudah disimpan ke file output.

## Recon & Enumeration

**Subdomain Enumeration**
- [ ] Kumpulkan subdomain dari sumber pasif (cert transparency, search engine, dataset publik)
      Tools: `subfinder, amass, assetfinder, findomain, chaos`
      Output: `01-recon/subdomains.txt`

**DNS Resolving / Probing**
- [ ] Resolve subdomain jadi IP, buang yang tidak hidup / NXDOMAIN
      Tools: `dnsx, puredns, massdns`
      Output: `01-recon/subdomains.txt`

**Port Scanning**
- [ ] Scan port terbuka pada host yang sudah resolve
      Tools: `nmap, masscan, naabu`
      Output: `01-recon/ports.txt`

**HTTP Probing & Screenshot**
- [ ] Cek host mana yang punya layanan HTTP/HTTPS hidup
      Tools: `httpx`
      Output: `01-recon/subdomains.txt`
- [ ] Screenshot tiap host hidup untuk overview visual cepat
      Tools: `gowitness, aquatone`
      Output: `01-recon/screenshots/`

**Tech Stack Fingerprinting**
- [ ] Identifikasi framework, CMS, versi server, dan kemungkinan CVE publik
      Tools: `whatweb, wappalyzer, webanalyze`
      Output: `01-recon/tech-stack.txt`

**Historical URL / Wayback**
- [ ] Kumpulkan URL lama yang mungkin masih aktif tapi terlupakan
      Tools: `waybackurls, gau, gauplus`
      Output: `01-recon/wayback.txt`

**Cloud Asset / Takeover Check**
- [ ] Cari storage bucket terbuka (S3, GCS, Azure Blob) dan cek subdomain takeover
      Tools: `cloud_enum, S3Scanner, subjack, nuclei (template takeover)`
      Output: `01-recon/cloud-assets.txt`

**Endpoint Discovery / Crawling**
- [ ] Crawl dan brute force untuk temukan path/endpoint tersembunyi
      Tools: `katana, ffuf, dirsearch, feroxbuster, gospider`
      Output: `02-enumeration/endpoints.txt`
- [ ] Path yang balas 401/403 di-bruteforce lebih dalam, cari sub-path yang lupa dilindungi auth
      Tools: `ffuf, feroxbuster`
      Output: `02-enumeration/endpoints.txt`

**JS File Analysis**
- [ ] Temukan file JS yang dimuat, lalu extract endpoint dan secret yang ter-hardcode
      Tools: `subjs, linkfinder, secretfinder, getJS`
      Output: `02-enumeration/js-endpoints.txt`

**Parameter Discovery**
- [ ] Temukan parameter tersembunyi pada tiap endpoint (GET/POST/JSON)
      Tools: `arjun, paramspider, x8`
      Output: `02-enumeration/params.txt`

**Virtual Host Scanning**
- [ ] Cek apakah ada aplikasi lain (staging/internal) nyangkut di IP yang sama
      Tools: `ffuf (vhost mode), gobuster vhost`
      Output: `02-enumeration/vhosts.txt`

**Vulnerability Scanning (umum)**
- [ ] Jalankan scan otomatis berbasis template/signature sebagai langkah awal sebelum manual testing
      Tools: `nuclei, nikto`
      Output: `03-testing/`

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
