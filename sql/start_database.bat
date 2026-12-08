@echo off
REM Starts the project's PostgreSQL instance (port 5433) that Power BI reads from.
REM Run this once after restarting the computer, before opening the Power BI dashboard or running Step 7 of the notebook.
"C:\Program Files\PostgreSQL\17\bin\pg_ctl.exe" -D "C:\Users\nweke\pgdata_bi" -l "C:\Users\nweke\pgdata_bi\server.log" status >nul 2>&1
if %errorlevel%==0 (echo Database is already running on port 5433.) else ("C:\Program Files\PostgreSQL\17\bin\pg_ctl.exe" -D "C:\Users\nweke\pgdata_bi" -l "C:\Users\nweke\pgdata_bi\server.log" start)
pause
