"""
生成 SQL 插入语句脚本
- 从 Spider_New/qimao_books.json（或 items.jsonl）读取爬取数据
- 输出到 Spider_New/generated_inserts.sql，按 `Seven_Cats_Novel_Data` 表的字段生成 INSERT 语句

用法（PowerShell / cmd / bash）：
python generate_sql_from_json.py --input qimao_books.json --output generated_inserts.sql

如果输入为 JSONL（每行一个 JSON），脚本也能解析。
"""
import json
import argparse
import os
from datetime import datetime

TABLE_COLUMNS = [
    'book_id','title','author','category1_name','category2_name','words_num','intro','image_link',
    'status','number','unit','rank_name','date_type','date_month','rank_date','score','read_count','popularity',
    'error','error_msg','gender_type'
]


def escape_sql(val):
    if val is None:
        return 'NULL'
    if isinstance(val, (int, float)):
        return str(val)
    s = str(val)
    s = s.replace("\\", "\\\\")
    s = s.replace("'", "''")
    return f"'{s}'"


def guess_rank_date(date_month):
    # date_month expected like '202312' or '2023-12'
    if not date_month:
        return None
    dm = str(date_month)
    if len(dm) == 6 and dm.isdigit():
        return f"{dm[:4]}-{dm[4:6]}-01"
    if len(dm) == 7 and dm[4] == '-':
        return f"{dm[:4]}-{dm[5:7]}-01"
    return None


def load_input(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read().strip()
        if not content:
            return []

        # 尝试使用 JSONDecoder.raw_decode 循环解析，支持：
        # - 单个 JSON 数组（[ ... ])
        # - JSONL（每行一个 JSON 对象）
        # - 多个 JSON 文档拼接（array/object 接着另一个 object）
        decoder = json.JSONDecoder()
        s = content
        idx = 0
        items = []
        try:
            # 循环解析直到结束
            while idx < len(s):
                # 跳过空白
                while idx < len(s) and s[idx].isspace():
                    idx += 1
                if idx >= len(s):
                    break
                obj, next_idx = decoder.raw_decode(s, idx)
                idx = next_idx
                if isinstance(obj, list):
                    items.extend(obj)
                else:
                    items.append(obj)
        except Exception:
            # 如果已经解析出部分 items，则保留这些结果；否则回退到逐行解析（容错）
            if items:
                return items
            items = []
            f.seek(0)
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    items.append(json.loads(line))
                except Exception:
                    continue

        return items


def generate_insert(item):
    vals = []
    # ensure mapping of keys used by spider -> DB columns
    for col in TABLE_COLUMNS:
        if col == 'rank_date':
            dm = item.get('date_month') or item.get('date_month')
            rd = guess_rank_date(dm)
            vals.append(escape_sql(rd))
            continue
        # spider may use 'gender' or 'gender_type'
        if col == 'gender_type':
            v = item.get('gender_type') or item.get('gender')
            vals.append(escape_sql(v))
            continue
        v = item.get(col)
        vals.append(escape_sql(v))
    cols = ', '.join(TABLE_COLUMNS)
    values = ', '.join(vals)
    return f"INSERT INTO Seven_Cats_Novel_Data ({cols}) VALUES ({values});"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', '-i', default='qimao_books.json', help='input json or jsonl file (relative to Spider_New)')
    parser.add_argument('--output', '-o', default='generated_inserts.sql', help='output sql file (relative to Spider_New)')
    args = parser.parse_args()

    base_dir = os.path.dirname(__file__)
    input_path = os.path.join(base_dir, args.input) if not os.path.isabs(args.input) else args.input
    output_path = os.path.join(base_dir, args.output) if not os.path.isabs(args.output) else args.output

    if not os.path.exists(input_path):
        print(f"输入文件不存在: {input_path}")
        return

    items = load_input(input_path)
    if not items:
        print("未读取到任何数据。")
        return

    with open(output_path, 'w', encoding='utf-8') as out:
        out.write("-- Auto-generated INSERT statements\n")
        out.write(f"-- Generated: {datetime.now().isoformat()}\n\n")
        for it in items:
            sql = generate_insert(it)
            out.write(sql + "\n")

    print(f"已生成 {len(items)} 条 INSERT 到: {output_path}")


if __name__ == '__main__':
    main()
