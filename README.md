# 2026 年 9 月銷售資料分析

本專案使用老師提供的兩份教學模擬資料，透過 MySQL 管理銷售快照、Python 驗證並彙整資料，最後輸出中文 RWD 互動網頁。幣別為新臺幣，未計稅、折扣及運費。

## 專案架構

- `index.html`：靜態分析儀表板（直接開啟即可預覽）
- `assets/`：網頁樣式及 JavaScript 互動圖表
- `data/sales_original_300.csv`、`data/sales_updated_300.csv`：老師提供的 CSV 原檔
- `data/original.js`、`data/updated.js`：Python 產生的資料快照，提供給瀏覽器
- `sql/01_schema.sql`：建立 MySQL 資料庫與資料表
- `sql/02_import_original.sql`：將 original CSV 的內容轉為 INSERT（相同主鍵則覆寫）
- `sql/03_update_snapshot.sql`：將 updated CSV 完整匯入暫存表，再依 sale_id 更新既有資料
- `sql/04_verify.sql`：驗證總計及每日、商品、分類銷售
- `analyze.py`：原始資料驗證、讀取 MySQL、分析與輸出
- `requirements.txt`：MySQL 連線套件
- `assignment.txt`：老師原始說明
- `GitHub_Pages_教學.md`：部署及繳交步驟

## 資料與計算方式

每筆代表指定日期、商品、通路的銷售彙總；日期為 2026/09/01 至 09/30，每天 10 筆。CSV 採 UTF-8 BOM。

| 欄位 | 說明 |
|---|---|
| sale_id | 主鍵 |
| sale_date | 銷售日期 |
| product_id / product_name | 商品編號及名稱 |
| category | 商品分類 |
| channel | 銷售通路 |
| unit_price | 單價 |
| quantity | 售出件數，含退貨 |
| returned_quantity | 退貨件數 |

淨銷售額 = 單價 ×（售出數量 − 退貨數量）。

## 驗收

| 指標 | 原始 | 更新後 | 變化 |
|---|---:|---:|---:|
| 資料筆數 | 300 | 300 | 0 |
| 售出數量 | 3,444 | 4,524 | +1,080 |
| 退貨數量 | 33 | 63 | +30 |
| 淨銷售額 | 3,217,100 | 3,970,100 | +753,000 |

依主鍵比對為 240 筆異動、60 筆不變。淨銷售額增加約 23.4%。前三種商品每筆增加 8 件，第 7 至 10 種每筆增加 3 件，藍牙耳機每筆退貨增加 1 件。

## 自動完成 MySQL 與 GitHub Pages（推薦）

不需要本機安裝 MySQL 或 Python。將本專案完整上傳至 GitHub，保留 .github/workflows/sales-pages.yml，並到 Settings → Pages → Source 選 GitHub Actions。從 Actions 執行 MySQL sales analysis and Pages 工作流程。它會啟動臨時 MySQL 8.0、建立表、匯入原始資料、執行 Python、更新資料、再次執行 Python、驗證並發布網站。

Actions 成功後，下載該次執行的 mysql-analysis-evidence artifact（含實際 SQL 與 Python 輸出）；部署頁面會提供實際 Pages 網址。此流程需在你自己的 GitHub 帳號執行，目前尚未運行。測試資料庫及其測試用密碼只在 CI 中使用，不是你的真實帳密。

若要在自己的電腦執行，下方仍保留完整手動流程。

## 一、快速預覽（無需 MySQL）

解壓縮後直接雙擊 index.html。頁面可切換更新前及更新後、比較折線圖、查看每日明細、將游標移到數據點及商品列查看資料。
初始網站使用已驗證的 CSV 匯出結果；來源標為 CSV 預覽，不代表已連線 MySQL。

如需重新產生預覽資料，在終端機進入專案資料夾後執行（Windows 可使用 py 替代 python）：

```bash
python analyze.py --source csv --snapshot both
```

## 二、正式作業：MySQL → Python → 靜態網頁

準備 Python 3.10+、MySQL Server 8.0+（選用 MySQL Workbench 作為 SQL 操作工具）。請確認 MySQL Server 已啟動，Workbench 連線至本機資料庫。

### 步驟 1：建立資料庫

在 Workbench 連上本機 MySQL，選 File → Open SQL Script，開啟 sql/01_schema.sql，按閃電執行全部 SQL。
資料庫名稱 sales_analysis，表名 sales。

### 步驟 2：匯入 original

同樣開啟並執行 sql/02_import_original.sql。這份 SQL 是從原始 CSV 逐筆轉出的 SQL，無需設定 LOCAL INFILE 或手動匯入。再執行 sql/04_verify.sql 第一個 SELECT，應為 300、3444、33、3217100。

請使用專用空資料庫或本作業的既有資料表；若有別的資料，不要刪除它。Python 會拒絕不符合快照的表。

### 步驟 3：讀取 MySQL、產生更新前資料

在檔案總管開啟專案資料夾，在網址列輸入 cmd 並按 Enter，依序執行：

```bash
python -m pip install -r requirements.txt
python analyze.py --source mysql --snapshot original --user root
```

輸入自己的 MySQL 密碼（終端機不會顯示字元）。成功後 data/original.js 的 source 會由 csv 改為 mysql。畫面會列印驗證數字。非 root 帳號用 --user 指定；預設連線 127.0.0.1:3306，可用 --host、--port 調整。不要把密碼寫進程式或提交到 GitHub。

### 步驟 4：依主鍵更新資料

回 Workbench，開啟並執行整份 sql/03_update_snapshot.sql。暫存表存 300 筆更新資料，JOIN 對應 sale_id，只修改有異動的列。請查看 changed_before_update 與 changed_rows，首次正確更新均為 240；若再次執行，應為 0（已是更新版本）。

再執行 sql/04_verify.sql 第一個 SELECT，應為 300、4524、63、3970100。

### 步驟 5：重新執行 Python 並更新網頁

```bash
python analyze.py --source mysql --snapshot updated --user root
```

重新整理 index.html，兩個快照的來源應皆為 MySQL。Python 會逐筆比對資料庫查詢結果與指定 CSV，若有差異就中止，不會輸出錯誤快照。把重新產生的兩個 JS 檔與所有專案檔案上傳到 GitHub。

## 三、互動圖表

1. 每日淨銷售額折線圖：按日期彙總；可顯示另一版本，移動游標查看日期、金額。
2. 各商品淨銷售額長條圖：依金額排序。
3. 各分類淨銷售額環形圓餅圖：以分類淨額除以總淨額計算占比。
4. 通路比較長條圖：依通路彙總。
5. 售出數量與淨銷售額散佈圖：每一點為一筆紀錄，可查看明細。

網站不使用外部 CDN，也不存取資料庫或密碼；Python 生成的 JS 檔即可提供所有圖表。GitHub Pages 是靜態網站，MySQL 更新後要重新執行 Python 並提交新的 JS 檔。

## 四、部署與繳交

請參考 GitHub_Pages_教學.md。完成後可提交實際 Pages 網址，並保留 GitHub repository 網址與 SQL / Python 執行截圖，供老師檢查。

## 五、測試狀態

兩份 CSV 的筆數、主鍵、欄位、異動規則與驗收總計已由 Python 實際驗證通過，輸出的網站資料即為此次驗證結果。本交付環境未提供 MySQL Server / Connector，因此尚未實際執行 MySQL SQL 及連線；正式驗收請依上述步驟連線並完成兩次匯出。尚未代為發布到 GitHub。

## 六、分析重點

- 更新前銷售額第一名為藍牙耳機（NT$604,800）；更新後第一名為機械鍵盤（NT$698,400）。
- 影音設備更新前為最大分類（NT$1,500,600），更新後由電腦周邊（NT$1,718,400，約 43.3%）取代。
- 藍牙耳機的退貨增加 30 件，因而使該商品淨銷售額下降 NT$54,000。
- 以上為模擬快照差異，不能解讀為真實市場趨勢。

## 七、測試

```bash
python -m unittest discover -s tests -v
```

交付時已通過兩項 Python 測試、JavaScript 語法檢查及模擬 DOM/Canvas 的版本切換測試。執行環境的 Chromium 不完整，未能完成真實瀏覽器的桌面及手機視覺驗證；請部署後用瀏覽器開發者工具檢查手機版。
