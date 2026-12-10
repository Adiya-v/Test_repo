import os
import ipaddress

COMMENT = '#TEST - SRE-00000 - AWS WAF - IP Blocking - Test'
PATH = 'uat.tfvars'

# 1. Read the IPs sent by Fusion, validate them, remove repeats
ips = []
for raw in os.environ['IPS'].split(','):
    raw = raw.strip()
    if raw:
        ip = str(ipaddress.IPv4Address(raw))   # stops with an error if not a valid IPv4
        if ip not in ips:
            ips.append(ip)

# 2. Read the current file
text = open(PATH).read()
lines = text.rstrip('\n').split('\n')

# 3. Keep only the IPs that are not already in the file
new = [ip for ip in ips if f'"{ip}/32"' not in text]

# 4. Insert the new entries just before the closing ]
if new:
    end = max(i for i, line in enumerate(lines) if line.strip() == ']')
    block = []
    for ip in new:
        block += ['  {', f'    source_address = "{ip}/32" {COMMENT}', '  },']
    lines[end:end] = block
    open(PATH, 'w').write('\n'.join(lines) + '\n')
    print('Added:', new)
else:
    print('Nothing to add')
