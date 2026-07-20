#!/bin/bash

PROYECTO="/home/kali/zabbix_report"

cd "$PROYECTO" || exit 1

"$PROYECTO/venv/bin/python" main.py >> logs/reporte_cron.log 2>&1
