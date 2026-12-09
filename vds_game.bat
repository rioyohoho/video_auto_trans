@echo off
chcp 65001 > nul

SET "EXEC=py D:\dev\_browser\s0_process.py --input D:\vds\game\config.json"
ECHO Running: %EXEC%
call %EXEC%

pause