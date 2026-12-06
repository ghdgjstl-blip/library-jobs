@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [%date% %time%] discover start >> discover_log.txt
if not exist repo git clone https://github.com/ghdgjstl-blip/library-jobs.git repo >> discover_log.txt 2>&1
cd repo
git rebase --abort >nul 2>&1
git fetch origin >> ..\discover_log.txt 2>&1
git reset --hard origin/main >> ..\discover_log.txt 2>&1
python -m pip install -q -r requirements.txt >> ..\discover_log.txt 2>&1
echo 대학 채용 게시판을 찾는 중입니다. 10~20분 걸립니다. 창을 닫지 마세요.
python discover.py >> ..\discover_log.txt 2>&1
python build_auto.py >> ..\discover_log.txt 2>&1
git add discovered.json sources_auto.json
git diff --staged --quiet && (echo no change >> ..\discover_log.txt & echo 새로 찾은 곳이 없습니다. & pause & exit /b 0)
git -c user.name=local-crawler -c user.email=local@users.noreply.github.com commit -m "discover (PC): 대학 채용 게시판 탐색 결과" >> ..\discover_log.txt 2>&1
git -c user.name=local-crawler -c user.email=local@users.noreply.github.com pull --rebase -X theirs >> ..\discover_log.txt 2>&1
git push >> ..\discover_log.txt 2>&1
echo [%date% %time%] discover done >> ..\discover_log.txt
echo 끝났습니다. 이 창을 닫으셔도 됩니다.
pause
