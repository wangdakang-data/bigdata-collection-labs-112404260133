# -*- coding: utf-8 -*-
"""把 private_data/ 的三份原始 CSV 脱敏后写入 data/。

用法（在 lab03 目录）：python make_public.py
可选：python make_public.py --mask-subject   把主题整列换成占位文本
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRIVATE = ROOT / "private_data"
PUBLIC = ROOT / "data"
PUBLIC.mkdir(exist_ok=True)
MAP_FILE = PRIVATE / "id_map.json"       # 映射表只留本地，绝不要上传
MASK_SUBJECT = "--mask-subject" in sys.argv

PAIRS = [
    ("mail_basic.csv",   "mail_basic_public.csv"),
    ("mail_pages.csv",   "mail_pages_public.csv"),
    ("mail_details.csv", "mail_details_public.csv"),
]

id_map = json.loads(MAP_FILE.read_text(encoding="utf-8")) if MAP_FILE.exists() else {}
sender_map = {}


def mask_id(mid):
    if mid not in id_map:
        id_map[mid] = f"M{len(id_map) + 1:03d}"
    return id_map[mid]


def mask_sender(addr):
    """同一发件人在三份 CSV 里始终得到同一个代号。"""
    key = addr.strip().lower()
    if key not in sender_map:
        sender_map[key] = f"发件人{len(sender_map) + 1:02d}"
    return sender_map[key]


def mask_email(addr, code):
    # 域名也替换，避免泄露真实邮箱后缀
    return f"user{code[-2:]}@example.com"


def mask_subject(text):
    if MASK_SUBJECT:
        return "[主题已脱敏]"
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[邮箱]", text)
    text = re.sub(r"https?://\S+", "[链接]", text)
    text = re.sub(r"1[3-9]\d{9}", "[手机号]", text)
    text = re.sub(r"\d{6,}", "[编号]", text)
    return text


def mask_body(text):
    return f"[正文已脱敏，可见字符数={len(text)}]"


for src_name, dst_name in PAIRS:
    src, dst = PRIVATE / src_name, PUBLIC / dst_name
    if not src.exists():
        print(f"跳过 {src_name}：文件不存在（该阶段尚未运行）")
        continue
    with src.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    out = []
    for r in rows:
        code = mask_sender(r.get("邮箱", ""))
        item = dict(r)
        if "邮件ID" in item:
            item["邮件ID"] = mask_id(item["邮件ID"])
        if "发件人" in item:
            item["发件人"] = code
        if "邮箱" in item:
            item["邮箱"] = mask_email(item["邮箱"], code)
        if "主题" in item:
            item["主题"] = mask_subject(item["主题"])
        if "正文" in item:
            item["正文"] = mask_body(item["正文"])
        if "附件文件" in item:
            item["附件文件"] = "[附件名已脱敏]" if item["附件文件"] else ""
        out.append(item)
    with dst.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out)
    print(f"生成 {dst.name}: {len(out)} 行 / {len(fields)} 列  {list(fields)}")

MAP_FILE.write_text(json.dumps(id_map, ensure_ascii=False, indent=2), encoding="utf-8")
print("ID 映射表（仅本地）:", MAP_FILE)
print("提示：上传前确认 private_data/ 已被 .gitignore 忽略。")
