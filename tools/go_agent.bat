@echo off
rem Go dich vu OGKAgent, tra DNS nhu cu.
rem Chuot phai file nay, chon "Run as administrator".
chcp 65001 >nul
net session >nul 2>&1
if errorlevel 1 (
  echo Can quyen quan tri: chuot phai file nay, chon Run as administrator.
  pause
  exit /b 1
)
rem pushd chay duoc ca khi file nam trong thu muc chia se
pushd "%~dp0.."
set PY=py -3
where py >nul 2>&1 || set PY=python
%PY% --version >nul 2>&1
if errorlevel 1 (
  echo Chua co Python. Cai Python 3.11 tro len tu python.org roi chay lai.
  popd
  pause
  exit /b 1
)
%PY% tools\cai_agent.py go %*
set MA=%errorlevel%
popd
pause
exit /b %MA%
