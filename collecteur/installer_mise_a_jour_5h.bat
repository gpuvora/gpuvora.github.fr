@echo off
schtasks /create /tn "GPUVORA prix" /tr "\"%~dp0lancer.bat\"" /sc daily /st 05:00 /f
pause
