@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Waguri Proposals
echo.
python gerar_proposta.py %*
if %errorlevel% neq 0 (
    echo.
    echo ERRO ao executar o script.
    echo Verifique se o Python esta instalado e rode no cmd:
    echo     pip install python-docx
)
pause
