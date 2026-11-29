@echo off
REM 丢弃本地构建对 data\*.csv 的修改。
REM
REM 背景：data\teci_history.csv 和 data\teci_snapshot.csv 由 CI 每天生成并提交，
REM 本地跑 run.cmd 也会改写它们。若把本地版本提交，就会和 CI 的提交冲突。
REM
REM 用法：本地构建完、提交前，双击运行一次；之后 Desktop 里只会剩下你真正的改动。

cd /d "%~dp0.."
git --version >nul 2>&1
if errorlevel 1 (
  echo 找不到 git 命令。请用 GitHub Desktop 的 "Discard changes" 丢弃这两个文件的修改：
  echo   data\teci_history.csv
  echo   data\teci_snapshot.csv
  pause
  exit /b 1
)

git checkout -- data/teci_history.csv data/teci_snapshot.csv
if errorlevel 1 (
  echo 恢复失败。你可以在 GitHub Desktop 里右键这两个文件，选择 Discard changes。
  pause
  exit /b 1
)

echo 已丢弃 data\teci_history.csv 与 data\teci_snapshot.csv 的本地修改。
echo 现在可以正常提交并推送了。
timeout /t 3 >nul
