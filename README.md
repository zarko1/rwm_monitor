# BNB Monitoring
Scripts and html for BNB monitoring. 

# Installation

## Get code from git

Go to your workdir where your scripts will be running and clone git:
```bash
git clone git@github.com:zarko1/rwm_monitor.git
```

## Setup python

Create a venv
```bash
python -m venv venv
```
activate
```bash
source venv/bin/activate
```
and install scipy and acsys
```bash
pip install scipy acsys --extra-index-url https://www-bd.fnal.gov/pip3
```

## Setup web page

Copy ./web and its content to the web server.

## Setup cron

Install crontab (example in scripts/crontab):
```
05 * * * * PATH_TO_YOUR_WORK_DIR/scripts/cronRWMJob.sh >> PATH_TO_YOUR_WORKDIR/log/cron.log 2>&1
``` 
This setup assumes running under sbndpro on sbndgpvm01 which is already setup with kerberos principal and permissions to write into kerberized nfs. Do not run under private account if writing into nfs. 

## Modify paths
Update the $WORKDIR and $WEBDATA paths in the scripts/cronJob.sh script.

## Create directories
Default setup will need $WORKDIR/data, $WORKDIR/log and $WEBDATA



