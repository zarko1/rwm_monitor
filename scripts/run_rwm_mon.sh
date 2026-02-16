#!/bin/bash
WORKDIR=/Users/zarko/work/sbnd/rwm_mon
WEBDATA=./data/

echo Check if $0 is running
if pgrep -f "$0" >/dev/null
then
  echo "$0 is already running" 2>&1
  exit 1
fi

cd $WORKDIR

while true; do
  python scripts/rwm.py >& log/rwm.log
  echo "Process stopped. Restarting in 5 seconds..."
  sleep 5
done
