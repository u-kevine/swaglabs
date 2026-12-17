@echo off
setlocal
REM Usage: run-test.bat ^<smoke^|baseline^|load150^|load300^|stress^|endurance^|throughput^> [local^|live]

set "PROFILE=%~1"
set "TARGET=%~2"
if "%PROFILE%"=="" set "PROFILE=smoke"
if "%TARGET%"=="" set "TARGET=local"

set "LOAD="
if /i "%PROFILE%"=="smoke"      set "LOAD=-Jlight.users=1 -Jlight.rampup=1 -Jlight.duration=60 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=0 -Jthroughput.users=0"
if /i "%PROFILE%"=="baseline"   set "LOAD=-Jlight.users=50 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=0 -Jthroughput.users=0"
if /i "%PROFILE%"=="load150"    set "LOAD=-Jlight.users=0 -Jmedium.users=150 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=0 -Jthroughput.users=0"
if /i "%PROFILE%"=="load300"    set "LOAD=-Jlight.users=0 -Jmedium.users=0 -Jpeak.users=300 -Jstress.users=0 -Jendurance.users=0 -Jthroughput.users=0"
if /i "%PROFILE%"=="stress"     set "LOAD=-Jlight.users=0 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=500 -Jendurance.users=0 -Jthroughput.users=0"
if /i "%PROFILE%"=="endurance"  set "LOAD=-Jlight.users=0 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=150 -Jthroughput.users=0"
if /i "%PROFILE%"=="throughput" set "LOAD=-Jlight.users=0 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=0 -Jthroughput.users=100 -Jthink.min=0 -Jthink.range=0"
if not defined LOAD (
  echo Unknown profile "%PROFILE%". Use: smoke, baseline, load150, load300, stress, endurance, throughput
  exit /b 1
)

set "SITE="
if /i "%TARGET%"=="local" (
  set "SITE=-Jprotocol=http -Jhost=127.0.0.1 -Jport=3000"
  set "URL=http://127.0.0.1:3000/"
)
if /i "%TARGET%"=="live" (
  set "SITE=-Jprotocol=https -Jhost=www.saucedemo.com -Jport=443"
  set "URL=https://www.saucedemo.com/"
)
if not defined SITE (
  echo Unknown target "%TARGET%". Use: local or live
  exit /b 1
)

if /i "%TARGET%"=="live" if /i not "%PROFILE%"=="smoke" (
  echo WARNING: "%PROFILE%" sends real load to www.saucedemo.com, a shared public demo.
  choice /c YN /m "Continue against the live site"
  if errorlevel 2 exit /b 1
)

powershell -NoProfile -Command "try { Invoke-WebRequest -UseBasicParsing -TimeoutSec 5 -Uri '%URL%' | Out-Null; exit 0 } catch { exit 1 }"
if errorlevel 1 (
  echo %URL% is not reachable. For "local", start Swag Labs first ^(see README^).
  exit /b 1
)

if defined JMETER_HOME (
  set "JMETER=%JMETER_HOME%\bin\jmeter.bat"
) else (
  set "JMETER=jmeter.bat"
)

for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd-HHmmss"') do set "TS=%%i"
set "HERE=%~dp0"
set "OUT=%HERE%results\%PROFILE%_%TARGET%_%TS%"
mkdir "%OUT%"

echo Running "%PROFILE%" against "%TARGET%". Results: %OUT%
call "%JMETER%" -n ^
  -t "%HERE%jmeter\SwagLabs_Performance.jmx" ^
  -q "%HERE%jmeter\swaglabs.properties" ^
  %LOAD% %SITE% ^
  "-Jjmeter.reportgenerator.report_title=Swag Labs - %PROFILE% (%TARGET%)" ^
  -l "%OUT%\results.jtl" ^
  -j "%OUT%\jmeter.log" ^
  -e -o "%OUT%\report"

if errorlevel 1 (
  echo JMeter finished with an error. Check %OUT%\jmeter.log
  exit /b 1
)
echo %OUT%> "%HERE%results\LAST_RUN"
echo Done. Report: %OUT%\report\index.html
endlocal