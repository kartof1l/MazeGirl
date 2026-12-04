@echo off
cd /d "%~dp0"
py -3 get_model.py
py -3 make_sounds.py
py -3 build_exe.py
py -3 release.py 1.0
pause