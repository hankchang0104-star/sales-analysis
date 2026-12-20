"""驗證兩份快照，從 CSV 或 MySQL 讀取資料並產生靜態網頁資料。"""
import argparse
import csv
import json
import os
from collections import defaultdict
from datetime import date
from getpass import getpass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FIELDS = ["sale_id", "sale_date", "product_id", "product_name", "category",
          "channel", "unit_price", "quantity", "returned_quantity"]
INTS = {"sale_id", "product_id", "unit_price", "quantity", "returned_quantity"}
EXPECTED = {
    "original": {"records": 300, "quantity": 3444, "returns": 33, "netRevenue": 3217100},
    "updated": {"records": 300, "quantity": 4524, "returns": 63, "netRevenue": 3970100},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalize(row):
    return {k: int(row[k]) if k in INTS else str(row[k]) for k in FIELDS}


def read_csv(snapshot):
    with (DATA / f"sales_{snapshot}_300.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames == FIELDS, "CSV 欄位不符")
        return [normalize(r) for r in reader]


def keyed(rows):
    result = {r["sale_id"]: r for r in rows}
    require(len(result) == len(rows) == 300, "資料筆數錯誤或主鍵重複")
    require(set(result) == set(range(1, 301)), "sale_id 不符")
    daily = defaultdict(set)
    for r in rows:
        require(r["unit_price"] >= 0 and 0 <= r["returned_quantity"] <= r["quantity"], "價格或數量不合法")
        require(all(r[k] for k in ("product_name", "category", "channel")), "文字欄位空白")
        daily[r["sale_date"]].add(r["product_id"])
    require(set(daily) == {date(2026, 9, d).isoformat() for d in range(1, 31)}, "日期不符")
    require(all(ids == set(range(1, 11)) for ids in daily.values()), "每日商品不符")
    return result


def net(r):
    return r["unit_price"] * (r["quantity"] - r["returned_quantity"])


def metrics(rows):
    return {"records": len(rows), "quantity": sum(r["quantity"] for r in rows),
            "returns": sum(r["returned_quantity"] for r in rows),
            "netRevenue": sum(map(net, rows))}


def validate_pair(original, updated):
    a, b = keyed(original), keyed(updated)
    require(metrics(original) == EXPECTED["original"], "原始統計與驗收不符")
    require(metrics(updated) == EXPECTED["updated"], "更新統計與驗收不符")
    for i, r in a.items():
        u = b[i]
        for k in FIELDS[:-2]:
            require(r[k] == u[k], f"sale_id={i} 非預期欄位變更")
        q = 8 if r["product_id"] <= 3 else 3 if r["product_id"] >= 7 else 0
        ret = int(r["product_name"] == "藍牙耳機")
        require(u["quantity"] - r["quantity"] == q and
                u["returned_quantity"] - r["returned_quantity"] == ret, f"sale_id={i} 更新規則不符")
    changed = sum(a[i] != b[i] for i in a)
    require(changed == 240, "異動筆數不符")
    return {"changed": changed, "unchanged": 300 - changed}


def aggregate(rows, field, descending=False):
    groups = defaultdict(int)
    for r in rows:
        groups[r[field]] += net(r)
    items = sorted(groups.items(), key=lambda x: (-x[1], x[0]) if descending else x[0])
    return [{"label": label, "value": value} for label, value in items]


def export(rows, snapshot, source, changes):
    output = {"snapshot": snapshot, "source": source, "metrics": metrics(rows),
              "validation": changes,
              "daily": aggregate(rows, "sale_date"),
              "products": aggregate(rows, "product_name", True),
              "categories": aggregate(rows, "category", True),
              "channels": aggregate(rows, "channel", True),
              "scatter": [{"label": r["product_name"], "date": r["sale_date"],
                           "quantity": r["quantity"], "netRevenue": net(r)} for r in rows]}
    target = DATA / f"{snapshot}.js"
    target.write_text("window.SALES = window.SALES || {};\nwindow.SALES." + snapshot + " = " +
                      json.dumps(output, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
    print(snapshot, json.dumps(output["metrics"], ensure_ascii=False), "來源:", source)
    return output


def mysql_rows(args):
    try:
        import mysql.connector
    except ImportError:
        raise SystemExit("請先執行 python -m pip install -r requirements.txt")
    password = os.environ.get("MYSQL_PASSWORD")
    if password is None:
        password = getpass("MySQL 密碼（輸入時不顯示）: ")
    conn = mysql.connector.connect(host=args.host, port=args.port, user=args.user,
                                   password=password, database="sales_analysis", charset="utf8mb4")
    try:
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute("SELECT " + ", ".join(FIELDS) + " FROM sales ORDER BY sale_id")
            return [normalize(r) for r in cur.fetchall()]
        finally:
            cur.close()
    finally:
        conn.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", choices=["csv", "mysql"], default="csv")
    p.add_argument("--snapshot", choices=["original", "updated", "both"], default="both")
    p.add_argument("--host", default=os.environ.get("MYSQL_HOST", "127.0.0.1"))
    p.add_argument("--port", type=int, default=int(os.environ.get("MYSQL_PORT", "3306")))
    p.add_argument("--user", default=os.environ.get("MYSQL_USER", "root"))
    args = p.parse_args()
    original, updated = read_csv("original"), read_csv("updated")
    changes = validate_pair(original, updated)
    snapshots = {"original": original, "updated": updated}
    if args.source == "mysql":
        require(args.snapshot != "both", "MySQL 一次只存一個版本，請指定 original 或 updated")
        rows = mysql_rows(args)
        require(keyed(rows) == keyed(snapshots[args.snapshot]), "MySQL 資料與所選 CSV 快照不同；未輸出")
        export(rows, args.snapshot, "mysql", changes)
    else:
        for s in snapshots if args.snapshot == "both" else [args.snapshot]:
            export(snapshots[s], s, "csv", changes)
    print("驗證通過：240 筆異動，60 筆不變；更新前後各 300 筆。")


if __name__ == "__main__":
    main()
