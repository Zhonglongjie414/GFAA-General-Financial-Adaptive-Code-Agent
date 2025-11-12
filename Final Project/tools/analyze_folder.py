import os
from pathlib import Path
from collections import defaultdict
import mimetypes

#文件名：analyze_folder.py
def analyze_folder(abs_path):
    """
    一键分析文件夹并打印完整报告
    输入: 文件夹绝对路径
    输出: 控制台打印报告
    """
    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"路径不存在: {abs_path}")
    if not os.path.isdir(abs_path):
        raise NotADirectoryError(f"指定路径不是目录: {abs_path}")

    # 统计容器
    total = 0
    ext_stat = defaultdict(lambda: {"count": 0, "files": []})
    mime_stat = defaultdict(lambda: {"count": 0, "files": []})

    # 遍历
    for root, _, files in os.walk(abs_path):
        for fname in files:
            fpath = os.path.join(root, fname)
            try:
                ext = Path(fname).suffix.lower()
                mime, _ = mimetypes.guess_type(fpath)
                mime = mime or "application/octet-stream"
                size = os.path.getsize(fpath)
                hidden = fname.startswith(".") or (os.name == "nt" and bool(os.stat(fpath).st_file_attributes & 2))

                total += 1
                ext_stat[ext]["count"] += 1
                ext_stat[ext]["files"].append(fname)
                mime_stat[mime]["count"] += 1
                mime_stat[mime]["files"].append(fname)

            except Exception as e:
                print(f"⚠️ 跳过不可访问文件: {fpath} ({e})")
                continue

    # 打印报告
    print("=" * 60)
    print("📁 目录文件分析报告")
    print("=" * 60)
    print(f"总文件数: {total}")
    if total == 0:
        print("目录为空或没有可访问的文件")
        return

    print("\n📋 文件类型统计:")
    print("-" * 40)
    for ext, info in sorted(ext_stat.items()):
        ext_disp = "[无扩展名]" if ext == "" else ext
        print(f"{ext_disp:15} | 数量: {info['count']:3} | 文件: {', '.join(info['files'][:3])}")
        if len(info["files"]) > 3:
            print(f"{'':15} | {'':9} | ... 还有 {len(info['files']) - 3} 个文件")

    print("\n🌐 MIME 类型统计:")
    print("-" * 40)
    for mime, info in sorted(mime_stat.items()):
        print(f"{mime:25} | 数量: {info['count']:3}")

    print("\n📄 所有文件详情:")
    print("-" * 60)
    for root, _, files in os.walk(abs_path):
        for fname in files:
            fpath = os.path.join(root, fname)
            try:
                ext = Path(fname).suffix.lower()
                mime, _ = mimetypes.guess_type(fpath)
                mime = mime or "application/octet-stream"
                size_kb = os.path.getsize(fpath) / 1024
                hidden = fname.startswith(".") or (os.name == "nt" and bool(os.stat(fpath).st_file_attributes & 2))
                print(f"名称: {fname}{' [隐藏]' if hidden else ''}")
                print(f"路径: {fpath}")
                print(f"类型: {ext or '[无扩展名]'} | MIME: {mime} | 大小: {size_kb:.2f} KB")
                print("-" * 30)
            except Exception as e:
                continue