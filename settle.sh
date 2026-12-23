#!/usr/bin/env bash
# Waits until the Mac has finished the simulator's start-up work: input is refused while it is overloaded.
# Usage: bash scripts/ios/settle.sh [max load] [max seconds]
MAX=${1:-60}; END=$((SECONDS + ${2:-600})); CALM=0
while [ $SECONDS -lt $END ]; do
  L=$(sysctl -n vm.loadavg | awk '{print int($2)}')
  if [ "$L" -le "$MAX" ]; then CALM=$((CALM + 1)); else CALM=0; fi
  [ $CALM -ge 2 ] && break
  sleep 15
done
echo "settled after ${SECONDS}s, load $(sysctl -n vm.loadavg)"
