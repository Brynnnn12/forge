# Forge — path variables untuk target tesla.com
# Cara pakai: cd engagements/tesla.com; . .\_paths.ps1

$TARGET = "tesla.com"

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
