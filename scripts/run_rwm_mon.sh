#!/bin/bash
export WORKDIR=/exp/sbnd/app/users/sbndpro/rwm_monitor
export WEBDATA=/web/sites/s/sbn-online.fnal.gov//htdocs/sbnd/beammon/data/

cd $WORKDIR

LOCKFILE="rwm.lock"

if [ -f "$LOCKFILE" ]; then
    echo Found lockfile
    PID=`cat $LOCKFILE`
    echo Check if $PID is running
    NPROC=`ps aux | grep -c $PID`
    echo NPROC=$NPROC
    if [ "$NPROC" -eq "1" ]; then
        echo Not running, start new process
	rm $LOCKFILE
        echo $$ > $LOCKFILE
    else
	echo Found running process
	exit
    fi
else
    echo $$ > $LOCKFILE
fi

source venv/bin/activate

while true; do
  python scripts/rwm.py >& log/rwm_$$.log
  echo "Process stopped. Restarting in 5 seconds..."
  sleep 5
done

rm $LOCKFILE
