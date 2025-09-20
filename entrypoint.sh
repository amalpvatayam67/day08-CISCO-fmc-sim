#!/bin/sh
set -e
RAND="$(head -c 12 /dev/urandom | base64 | tr -dc 'A-Z0-9' | head -c 10)"
FLAG="FLAG{FMC_SIM_${RAND}}"
echo "$FLAG" > /opt/flag.txt
chown root:root /opt/flag.txt
chmod 644 /opt/flag.txt
exec python3 /app/server.py
