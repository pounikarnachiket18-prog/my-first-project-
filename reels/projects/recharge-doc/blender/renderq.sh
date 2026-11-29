#!/usr/bin/env bash
# Sequential render queue: append shot names (one per line) to queue.txt; each is rendered once.
cd "$(dirname "$0")"
PY=${BPY:-python}
touch queue.txt done.txt
while true; do
  next=$(grep -vxF -f done.txt queue.txt | head -1)
  if [ -z "$next" ]; then sleep 15; continue; fi
  echo "=== $next start $(date +%T)"
  $PY scenes.py $next 2>&1 | grep -E "Traceback|Error:|line [0-9]+" 
  echo "$next" >> done.txt
  echo "=== $next done $(date +%T)"
done
