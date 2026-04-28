#!/bin/bash
cd /root/app/doit/backend
source ../venv/bin/activate
# 使用exec替换当前进程，保持前台运行
exec python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level info
