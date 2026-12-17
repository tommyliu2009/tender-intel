#!/usr/bin/env bash
# 標案競爭情報儀表板 每日更新：從標案王已決標資料重算 → 檢查 → commit → push（GitHub Pages 自動上線）
# 用法：/workspace/tender-intel/update.sh        建議排在標案王 deploy.sh 完成之後
# 結束碼：0 成功（含資料無變動）；1 失敗；3 已部署但資料過舊（標案王超過 4 天沒有新決標資料，需要檢查）
set -euo pipefail
cd "$(dirname "$0")"
exec 9>/tmp/tender-intel.lock; flock -n 9 || { echo "另一個更新正在執行，放棄" >&2; exit 1; }
# 標案王更新（deploy.sh 持有獨占鎖）時等它做完，避免讀到寫一半的資料
exec 8>/tmp/tender-king.lock; flock -s -w 7200 8 || { echo "等待標案王更新逾時" >&2; exit 1; }
python3 build.py
exec 8>&-
python3 /workspace/shared-data/ga_inject.py --check docs >/dev/null || { echo "⛔ GA 檢查失敗（缺碼或混用），停止部署" >&2; exit 1; }
if grep -rqiE 'pdf|劉靜渡' docs --include=*.html --include=*.txt --include=*.xml; then echo "⛔ 頁面出現禁用字（pdf／個人姓名），停止部署" >&2; exit 1; fi
TO=$(python3 -c 'import json;print(json.load(open("docs/data/meta.json"))["to"])')
LAG=$(( ( $(date +%s) - $(date -d "$TO" +%s) ) / 86400 ))
git pull -q --rebase --autostash origin main
git add -A
if git diff --cached --quiet; then echo "資料無變動（最新決標公告 $TO）"; else
  git -c user.name=tommyliu2009 -c user.email=tommyliu2009@users.noreply.github.com commit -qm "資料更新 $(TZ=Asia/Taipei date '+%Y-%m-%d %H:%M')（決標公告至 $TO）"
  git push -q origin main
  echo "已推送：$(git log -1 --format='%h %s')"
fi
if [ "$LAG" -gt 4 ]; then echo "⚠️ 最新決標公告是 $TO，已落後 $LAG 天，請檢查標案王每日更新" >&2; exit 3; fi
