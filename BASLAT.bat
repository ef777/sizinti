@echo off
title SIZINTI
cd /d "%~dp0"
echo Model sunucusu (llama-server) 8001 portunda acik olmali.
start "" http://localhost:8090
python server.py %*
