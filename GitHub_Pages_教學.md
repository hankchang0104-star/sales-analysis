# 全自動部署：不必自行安裝 MySQL 或 Python

此版使用 GitHub Actions 中的真實 MySQL 8.0 服務，將原始資料匯入後執行 Python，再依 sale_id 更新並重新執行 Python，自動測試、匯出、發布 GitHub Pages 並保留執行證據。

## 步驟 1：上傳
1. 解壓 ZIP，進入 sales-analysis-auto 資料夾。
2. 登入 https://github.com/ ，建立 Public repository，名稱建議 sales-analysis。
3. 在 Code 頁點 Add file → Upload files，把解壓縮資料夾內所有檔案、子資料夾上傳（根目錄要有 index.html，而不是再包一層資料夾）。
4. 點 Commit changes。
5. 確認 repository 有 .github/workflows/sales-pages.yml。如果網頁上傳沒有保留 .github（隱藏資料夾），請按 Add file → Create new file，在檔名欄輸入 .github/workflows/sales-pages.yml，將另附 sales-pages.yml 的全文貼上並 Commit changes。

## 步驟 2：啟用自動部署
1. Settings → Pages。
2. Build and deployment → Source 選 GitHub Actions（不要選 Deploy from a branch）。
3. 上方 Actions → MySQL sales analysis and Pages → Run workflow → Run workflow。
4. 等待工作流程全部變成綠色。

## 步驟 3：取得作業網址
回 Settings → Pages，按 Visit site 開啟實際網站。
檢查更新前、更新後皆顯示來源 MySQL，且金額分別為 NT$3,217,100 與 NT$3,970,100。
只繳網址時，複製該 Pages 網站網址。

## 作業執行證明
到 Actions → 點最新成功的執行 → Artifacts → 下載 mysql-analysis-evidence。
內含 original-mysql.txt、updated-mysql.txt、update-mysql.txt、original-python.txt、updated-python.txt，以及由 MySQL 匯出的兩份 JS。

注意：目前 CSV 預覽及程式本身已驗證，但 GitHub Actions 尚未在你的帳號實際執行。須看到綠色成功才代表 MySQL 與部署完成。
官方文件：https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
