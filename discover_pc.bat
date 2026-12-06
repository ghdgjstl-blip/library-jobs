@echo off
cd /d "%~dp0"
echo [%date% %time%] discover start >> discover_log.txt
if not exist repo git clone https://github.com/ghdgjstl-blip/library-jobs.git repo >> discover_log.txt 2>&1
cd repo
git rebase --abort >nul 2>&1
git fetch origin >> ..\discover_log.txt 2>&1
git reset --hard origin/main >> ..\discover_log.txt 2>&1
python -m pip install -q -r requirements.txt >> ..\discover_log.txt 2>&1
echo Searching university job boards. This takes 10-20 minutes. Do not close this window.
python discover.py >> ..\discover_log.txt 2>&1
python build_auto.py >> ..\discover_log.txt 2>&1
git add discovered.json sources_auto.json
git diff --staged --quiet && (echo no change >> ..\discover_log.txt & echo Nothing new found. & pause & exit /b 0)
git -c user.name=local-crawler -c user.email=local@users.noreply.github.com commit -m "discover (PC): university job board search result" >> ..\discover_log.txt 2>&1
git -c user.name=local-crawler -c user.email=local@users.noreply.github.com pull --rebase -X theirs >> ..\discover_log.txt 2>&1
git push >> ..\discover_log.txt 2>&1
echo [%date% %time%] discover done >> ..\discover_log.txt
echo Done. You can close this window.
pause
