#!/usr/bin/env bash
# Durable MD campaign supervisor (paid Colab account, session lumen-md2).
# Ensures a T4 session with the micromamba MD env exists, runs the resume-safe
# campaign sweep, and re-establishes (re-allocate + re-upload + re-setup env) on a
# session drop. Exits when 24/24 runs are done. Run via nohup; a cron backstop
# relaunches this if the local process itself is reaped.
set -uo pipefail
cd /Users/choieuro/Developer/LUMEN
SESS="${1:-lumen-md2}"
OUT=results/md/2026-09-24-campaign
CX="src/generation/colabx.sh"
mkdir -p "$OUT"

done_count(){ grep -l "===MD_RESULT_END===" "$OUT"/*_1ns.log 2>/dev/null | wc -l | tr -d ' '; }
session_alive(){ timeout -k 20 70 bash "$CX" sessions 2>&1 | grep -q "\[$SESS\]"; }
env_ready(){
  # Grep an explicit success marker in the OUTPUT — the exec return code does not
  # reliably reflect a remote failure (e.g. a fresh VM missing /content/bin/micromamba).
  local out
  out=$(timeout -k 20 120 bash "$CX" exec -s "$SESS" --timeout 100 2>&1 <<'PY'
import os, subprocess
if not os.path.exists("/content/bin/micromamba"):
    print("ENV_MISSING"); raise SystemExit(0)
r=subprocess.run(["/content/bin/micromamba","run","-p","/content/mm/envs/md","python","-c","import openmm"],
                 capture_output=True, text=True)
print("ENVOK" if r.returncode == 0 else "ENV_BROKEN")
PY
)
  echo "$out" | grep -q "ENVOK"
}

echo "=== md_supervisor start $(date '+%F %T') sess=$SESS done=$(done_count)/24 ==="
while [ "$(done_count)" -lt 24 ]; do
  # 1) ensure a live session
  if ! session_alive; then
    echo "[sup] session down -> allocate $(date '+%T')"
    ok=0
    for a in $(seq 1 40); do
      out=$(timeout -k 20 260 bash "$CX" new -s "$SESS" --gpu T4 2>&1)
      # break on the READY banner OR if the named session is now actually present
      # (a prior attempt may have created it without us parsing the banner).
      if echo "$out" | grep -q "Session READY" || session_alive; then ok=1; break; fi
      echo "[sup] alloc attempt $a: $(echo "$out" | grep -oE 'Service Unavailable|not found|error' | head -1)"
      sleep 45
    done
    [ "$ok" = 1 ] || { echo "[sup] alloc gave up this cycle"; sleep 30; continue; }
  fi
  # 2) ensure env (re-upload + setup on a fresh VM)
  if ! env_ready; then
    echo "[sup] env not ready -> upload + setup $(date '+%T')"
    timeout -k 20 120 bash "$CX" upload src/md/colab_md.py /content/colab_md.py -s "$SESS" >/dev/null 2>&1
    timeout -k 20 1750 bash "$CX" exec -s "$SESS" -f src/md/colab_md_setup.py --timeout 1700 > "$OUT/setup_$(date +%s).log" 2>&1
    if ! grep -q "===SETUP_OK===" "$OUT"/setup_*.log 2>/dev/null; then
      echo "[sup] setup failed; retry next cycle"; sleep 30; continue
    fi
    echo "[sup] env ready"
  fi
  # 3) run the resume-safe sweep (returns when all done or when the session drops)
  echo "[sup] run sweep $(date '+%T') done=$(done_count)/24"
  bash scripts/run_md_campaign.sh "$SESS" >> "$OUT/campaign_sweep.log" 2>&1
  sleep 5
done
echo "===MD_ALL_DONE=== $(done_count)/24 $(date '+%F %T')"
