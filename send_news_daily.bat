@echo off
cd /d "C:\Users\Manjot sharma\OneDrive\Desktop\ai agent 1"
python "news ai agent.py" --run-once --delivery email --source newsapi --category general >> "daily_news_log.txt" 2>&1