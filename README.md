# 標案競爭情報儀表板

網址：https://web6.subsidyking.tw/

用標案王彙整的政府電子採購網決標公告，分析機關、採購類別、關鍵字與廠商的歷年得標情形：得標廠商排行、決標金額、平均投標家數、單一廠商投標比例、HHI 集中度、前三大占比、決標價比、同一案連續得標。

## 結構
- `build.py`：讀 /workspace/tender-king/site/data/d（只讀），重算統計，輸出到 `docs/`（GitHub Pages 從 main 的 /docs 發佈）
- `web/`：頁面樣板、前端程式與樣式
- `update.sh`：每日更新（重算 → GA／禁用字檢查 → commit → push）
- `shot.py`：無頭 Chrome 截圖驗證

## 每日更新
```
/workspace/tender-intel/update.sh
```
排在標案王 deploy.sh 之後執行。結束碼 0 成功、1 失敗、3 資料落後超過 4 天。

維護：仁禾管理顧問
