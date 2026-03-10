@echo off
REM TikTok Text Generator - サーバー起動バッチファイル

REM 仮想環境の活性化
call .venv\Scripts\activate.bat

REM サーバーの起動
python app.py

pause
