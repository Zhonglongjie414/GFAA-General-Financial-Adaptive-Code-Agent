import os
import sqlite3
import pandas as pd
from pathlib import Path

#文件名：get_sqlitefile_description.py
def deep_analyze_file(file_path):
    """
    一键分析 .db / .sqlite / .sql 文件内部结构
    输入：绝对路径
    输出：打印详细信息
    """
    if not os.path.isfile(file_path):
        print("❌ 文件不存在")
        return

    ext = Path(file_path).suffix.lower()

    print("=" * 70)
    print(f"📄 分析文件: {os.path.basename(file_path)}")
    print("=" * 70)

    if ext == '.sql':
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            print("📝 类型: SQL 脚本")
            print("-" * 50)
            print("内容预览（前1500字符）:")
            print(content[:1500])
            if len(content) > 1500:
                print("...（省略）")
        except Exception as e:
            print("❌ 读取失败:", e)
        return

    if ext in ['.db', '.sqlite']:
        try:
            conn = sqlite3.connect(file_path)
            cursor = conn.cursor()

            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = [row[0] for row in cursor.fetchall()]

            if not tables:
                print("⚠️ 数据库中无表")
                return

            print(f"🧬 共发现 {len(tables)} 张表")
            for table in tables:
                print("\n" + "-" * 50)
                print(f"表名: {table}")

                # 列信息
                cursor.execute(f"PRAGMA table_info(`{table}`)")
                columns = cursor.fetchall()
                print("列结构:")
                for col in columns:
                    pk = " [主键]" if col[5] else ""
                    print(f"  - {col[1]} ({col[2]}){pk}")

                # 行数
                cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
                row_count = cursor.fetchone()[0]
                print(f"行数: {row_count}")

                # 前5行
                df = pd.read_sql_query(f"SELECT * FROM `{table}` LIMIT 5", conn)
                print("前5行预览:")
                for _, row in df.iterrows():
                    print(dict(row))

            conn.close()
        except Exception as e:
            print("❌ 数据库解析失败:", e)
        return

    print("⚠️ 不支持的文件类型（仅支持 .db / .sqlite / .sql）")