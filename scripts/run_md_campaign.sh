#!/usr/bin/env bash
# Resume-safe MD campaign runner (local orchestrator for the lumen-md Colab session).
# Loops members x seeds; each completed run's log is saved locally immediately, so a
# session drop only costs the in-progress run. Re-run this script to resume (it skips
# any run whose log already holds ===MD_RESULT_END===).
set -uo pipefail
cd /Users/choieuro/Developer/LUMEN
SESS="${1:-lumen-md}"
OUT=results/md/2026-09-24-campaign
PY=/usr/local/Caskroom/miniforge/base/envs/lumen/bin/python; [ -x "$PY" ] || PY=python3
SEEDS=(42 101 202)
mkdir -p "$OUT"

# members: "name<TAB>smiles" (bash 3.2-compatible: temp file + while read)
MEMBERS_FILE="$OUT/.members.tsv"
"$PY" - > "$MEMBERS_FILE" <<'PYEOF'
import pandas as pd
d=pd.read_csv('results/design/2026-09-24-dual-rank/md_campaign_members.csv')
for r in d.itertuples(): print(f"{r.name}\t{r.smiles}")
PYEOF

while IFS=$'\t' read -r name smi; do
  [ -z "$name" ] && continue
  for seed in "${SEEDS[@]}"; do
    log="$OUT/${name}_seed${seed}_1ns.log"
    if grep -q "===MD_RESULT_END===" "$log" 2>/dev/null; then
      echo "SKIP $name seed=$seed (done)"; continue
    fi
    echo "RUN  $name seed=$seed  $(date '+%H:%M:%S')"
    res="/content/mdres/${name}_seed${seed}.txt"
    timeout -k 30 1800 bash src/generation/colabx.sh exec -s "$SESS" --timeout 1500 <<PYEOF > "$log" 2>&1
import subprocess, time
t0=time.time()
r=subprocess.run(["/content/bin/micromamba","run","-p","/content/mm/envs/md","python",
  "/content/colab_md.py","$smi","1.0","$seed","--run-kind","pilot","--result-file","$res"],text=True,capture_output=True)
print(r.stdout)
if r.stderr: print("[stderr]", r.stderr[-1200:])
print(f"WALLCLOCK_SECONDS={time.time()-t0:.0f} rc={r.returncode}")
PYEOF
    # Recover the result even if the exec stdout stream timed out: pull the file.
    if ! grep -q "===MD_RESULT_END===" "$log" 2>/dev/null; then
      timeout 90 bash src/generation/colabx.sh download "$res" "$log.result" -s "$SESS" >/dev/null 2>&1 \
        && grep -q "===MD_RESULT_END===" "$log.result" 2>/dev/null \
        && { echo "[recovered result via download]" >> "$log"; cat "$log.result" >> "$log"; }
    fi
    if grep -q "===MD_RESULT_END===" "$log" 2>/dev/null; then
      rmsd=$(sed -n 's/.*ligand_RMSD_to_docked_A mean=\([0-9.]*\) max=\([0-9.]*\).*/mean=\1 max=\2/p' "$log" | tail -1)
      echo "DONE $name seed=$seed  $rmsd"
    else
      echo "FAIL $name seed=$seed (no MD_RESULT — session/transient?); will resume on re-run"
    fi
  done
done < "$MEMBERS_FILE"
echo "===CAMPAIGN_SWEEP_DONE==="
