@echo off
chcp 65001 > nul

SET "EXEC=py D:\dev\_browser\s0_process.py --input D:\vds\cartoon\config.json -s6 0 -s5 1"
ECHO Running: %EXEC%
call %EXEC%

pause