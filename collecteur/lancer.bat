@echo off
cd /d "%~dp0"
python collecteur.py --once >> journal.txt 2>&1
