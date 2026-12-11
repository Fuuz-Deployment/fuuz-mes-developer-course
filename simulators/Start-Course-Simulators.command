#!/usr/bin/env bash
# Double-click (macOS) or run with `bash Start-Course-Simulators.command` (Linux) to start every simulator the course uses:
#   1. the Fuuz ControlLogix simulator (Machine 3) and the shared Fuuz gateway, through the Fuuz simulators installer
#      (it installs Docker first if this computer has none, and opens the gateway's Connect to Fuuz page);
#   2. the course's Line 1 simulators (Machines 1, 2 and 4) and their MQTT broker, from the course repository.
# Safe to run again: it updates what is there and starts what is stopped.
set -uo pipefail
REPO_ZIP="${FUUZ_COURSE_ZIP:-https://codeload.github.com/Fuuz-Deployment/fuuz-mes-developer-course/zip/refs/heads/main}"
HOME_DIR="$HOME/fuuz-mes-course"

failed() {
  printf '\n  Something went wrong above. Make sure Docker is running, then start this file again.\n'
  printf '  If it still fails, send your instructor a screenshot of this window.\n\n'
  read -r -p '  Press Return to close. ' _ </dev/tty || true
  exit 1
}

printf '\n  Step 1 of 2: the ControlLogix simulator and the Fuuz gateway\n'
curl -fsSL https://github.com/Fuuz-Deployment/fuuz-simulators/releases/latest/download/install.sh | bash -s -- enip-logix || failed

printf '\n  Step 2 of 2: the Line 1 simulators\n'
tmp="$(mktemp -d)"
curl -fsSL "$REPO_ZIP" -o "$tmp/course.zip" && unzip -q "$tmp/course.zip" -d "$tmp" || failed
mkdir -p "$HOME_DIR" && rm -rf "$HOME_DIR/simulators" "$HOME_DIR/mock-erp" && cp -R "$tmp"/*/simulators "$tmp"/*/mock-erp "$HOME_DIR/" || failed
rm -rf "$tmp"
cd "$HOME_DIR/simulators" || failed
# Some other Fuuz simulators (the MQTT factory, the AMR fleet) start the same shared broker, mqtt-broker at 172.30.0.51.
# If one is already up, use it and start only the Line 1 machines.
if docker ps -a --filter network=plant-floor --format '{{.Names}} {{.Label "com.docker.compose.project"}}' \
    | grep -i 'mqtt-broker' | grep -vq 'fuuz-course-line1'; then
  printf '  Using the shared MQTT broker another simulator already runs.\n'
  docker compose up -d --build line-sim checkweigher-sim mock-erp erp-tunnel || failed
else
  docker compose up -d --build || failed
fi

printf '\n  Done. Running now:\n'
docker ps --format '    {{.Names}}  ({{.Status}})'
sleep 5
erp="$(docker compose logs erp-tunnel 2>/dev/null | grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' | grep -v '//api\.' | tail -1)"
[ -n "$erp" ] && printf '\n  Your mock ERP for Lab 9: %s\n' "$erp"
printf '\n  Next: finish pairing the gateway on the Connect to Fuuz page the installer opened, then go on with\n'
printf '  step 5 of GETTING-STARTED ("Check that everything is talking"). Start this file again any time to restart them.\n\n'
read -r -p '  Press Return to close. ' _ </dev/tty || true
