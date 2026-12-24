@echo off
rem Khoi phuc DNS ve tu dong khi agent OGK lam mat mang.
rem Chuot phai file nay, chon "Run as administrator".
net session >nul 2>&1
if errorlevel 1 (
  echo Can quyen quan tri: chuot phai file nay, chon Run as administrator.
  pause
  exit /b 1
)
echo [1/4] Dung dich vu OGKAgent neu co...
sc stop OGKAgent >nul 2>&1
timeout /t 3 /nobreak >nul
echo [2/4] Xoa luat tuong lua OGK-*...
powershell -NoProfile -Command "Get-NetFirewallRule -DisplayName 'OGK-*' -ErrorAction SilentlyContinue | Remove-NetFirewallRule"
echo [3/4] Dua DNS cua moi card mang ve tu dong...
powershell -NoProfile -Command "Get-NetAdapter | Set-DnsClientServerAddress -ResetServerAddresses"
ipconfig /flushdns >nul
echo [4/4] Kiem tra...
nslookup example.com
echo.
echo Neu thay dia chi IP cua example.com o tren la da co mang lai.
pause
