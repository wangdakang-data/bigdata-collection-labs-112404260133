# -*- coding: utf-8 -*-
"""实验三 · 现场演示脚本（独立可运行，不依赖 Notebook 里已有的变量）

四步一次跑完：
  ① 自动打开有头 Chromium 浏览器
  ② 手动登录（默认恢复登录态免扫码；加 --force-login 现场演示扫码）
  ③ 自动爬取邮件列表（发件人 / 邮箱 / 主题 / 时间）
  ④ 自动点开第一封邮件，爬取正文内容（穿透 Shadow DOM）

运行方式（课程 JupyterLab 里新建一个代码单元，复制下面一行执行）：
    !cd /home/pwuser/workspace/lab03 && python demo_live.py
现场演示「手动扫码登录」时用：
    !cd /home/pwuser/workspace/lab03 && python demo_live.py --force-login
可选 --keep：跑完保留浏览器窗口（默认自动关闭）。

产出（只写本地 private_data/，不上传 GitHub，不覆盖正式实验 CSV）：
    private_data/demo_list.csv     邮件列表
    private_data/demo_detail.csv   第一封邮件的正文（1 行）
"""
from __future__ import annotations

import argparse
import asyncio
import csv
import os
import re
import sys
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)                                   # 无论从哪个目录启动都对准 lab03
sys.path.insert(0, str(ROOT.parent / "L07_L08_visual"))
import course_visual                             # noqa: E402  课程可视化显示服务

PRIVATE = ROOT / "private_data"
PRIVATE.mkdir(exist_ok=True)
STATE_FILE = PRIVATE / "qqmail_state.json"       # 单元 2 保存的登录态快照

# 2026-12-02 在真实 QQ 邮箱页面上实测固化（教材里的旧 class 已改版）
ROW_CSS = "[data-mailid]"
SENDER_CSS = ".cmp-account-nick"
SUBJECT_CSS = ".mail-subject"
TIME_CSS = ".mail-time"
HOVER_CSS = ".cmp-account-wrap"
EMAIL_CSS = ".cmp-basic-email"                   # 不能用 [class*='email']，会误命中本人账号
BODY_CSS = ".mail-detail-content"                # 正文实际在子节点的 Shadow DOM 内
SCROLL_CSS = "div.ui-float-scroll-body:has([data-mailid])"
BACK_TEXTS = ["返回", "返回列表", "Back", "Back to list", "Inbox"]

LIST_FIELDS = ["邮件ID", "发件人", "邮箱", "主题", "时间"]
DETAIL_FIELDS = LIST_FIELDS + ["正文", "正文可见字符数"]


def save_csv(path, fields, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"  已写出 {path}  （{len(rows)} 行 × {len(fields)} 列）")


async def body_text(page, css):
    """读取正文，兼容 QQ 邮箱把邮件 HTML 放进 Shadow DOM 的情况。

    普通 inner_text() / innerText 只遍历 light DOM，遇到 shadowRoot 会返回空串；
    这里手动遍历节点树，遇到 shadowRoot 就递归进去，跳过样式/脚本/SVG。
    """
    return await page.evaluate(r"""(sel) => {
        const el = document.querySelector(sel);
        if (!el) return '';
        const parts = [];
        const walk = (n) => {
            if (n.nodeType === 3) { parts.push(n.nodeValue); return; }
            if (n.nodeType !== 1 && n.nodeType !== 11) return;
            if (n.nodeType === 1 && /^(STYLE|SCRIPT|NOSCRIPT|SVG)$/.test(n.tagName)) return;
            if (n.nodeType === 1 && n.shadowRoot) walk(n.shadowRoot);
            for (const c of n.childNodes) walk(c);
        };
        walk(el);
        return parts.join(' ').replace(/\s+/g, ' ').trim();
    }""", css)


async def read_list_row(page, mail_id):
    """按 data-mailid 重新定位一行（不缓存元素，避免列表刷新后失效）。"""
    row = page.locator(f'{ROW_CSS}[data-mailid="{mail_id}"]')
    sender = (await row.locator(SENDER_CSS).inner_text()).strip()
    subject = (await row.locator(SUBJECT_CSS).inner_text()).strip()
    time_text = (await row.locator(TIME_CSS).inner_text()).strip()

    # 发件人邮箱只在悬停卡片里出现：先把鼠标移到时间上等旧卡片消失，
    # 再悬停发件人等新卡片出现，避免读到上一封的邮箱。
    await row.locator(TIME_CSS).hover()
    await page.locator(EMAIL_CSS).first.wait_for(state="hidden")
    await row.locator(HOVER_CSS).scroll_into_view_if_needed()
    await page.locator(".mail-list-page .ui-float-scroll-body-scrolling").wait_for(state="hidden")
    await row.locator(HOVER_CSS).hover()
    await page.locator(EMAIL_CSS).first.wait_for(state="visible")
    email = (await page.locator(EMAIL_CSS).first.inner_text()).strip()
    return {"邮件ID": mail_id, "发件人": sender, "邮箱": email,
            "主题": subject, "时间": time_text}


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force-login", action="store_true",
                    help="忽略登录态，现场演示手机 QQ 手动扫码登录")
    ap.add_argument("--keep", action="store_true", help="跑完不关闭浏览器窗口")
    args = ap.parse_args()

    # ① 自动打开浏览器
    print("=" * 60)
    print("步骤 1/4：启动可视化显示服务 + 打开有头 Chromium 浏览器")
    course_visual.prepare()                      # 设置 DISPLAY / XAUTHORITY
    p = await async_playwright().start()
    browser = await course_visual.launch(p, args=["--disable-dev-shm-usage"])
    ctx_kw = {"viewport": {"width": 1000, "height": 620}, "accept_downloads": True}
    if STATE_FILE.exists() and not args.force_login:
        ctx_kw["storage_state"] = str(STATE_FILE)
        print("  已恢复 private_data/qqmail_state.json 登录态（通常免扫码）")
    context = await browser.new_context(**ctx_kw)
    page = await context.new_page()
    page.set_default_timeout(20000)
    print("  浏览器已打开，画面在 http://127.0.0.1:16080/ 右侧窗口")

    try:
        # ② 手动登录（人工扫码，程序只负责等待「收件箱」出现）
        print("步骤 2/4：登录 QQ 邮箱")
        await page.goto("https://mail.qq.com/", wait_until="domcontentloaded")
        inbox = (page.get_by_text("收件箱", exact=True)
                 .or_(page.get_by_text("Inbox", exact=True)).first)
        print("  若出现二维码：请在 16080 桌面用手机 QQ 扫码并确认；二维码失效点一下刷新")
        print("  （界面可能是英文 Inbox，代码已兼容；最多等 10 分钟）", flush=True)
        await inbox.wait_for(state="visible", timeout=600000)
        # 打印前把 URL 里的 QQ 会话 ID 打码，避免运行输出被存进 Notebook 后上传到公开仓库
        print("  登录成功 |", re.sub(r"sid=[^&#\s]+", "sid=***", page.url))
        await context.storage_state(path=str(STATE_FILE))
        await inbox.click()
        await page.locator(ROW_CSS).first.wait_for()

        # ③ 自动爬取邮件列表
        print("步骤 3/4：自动爬取邮件列表")
        ids = await page.locator(ROW_CSS).evaluate_all(
            "rows => rows.map(r => r.getAttribute('data-mailid'))")
        print(f"  页面共识别到 {len(ids)} 封邮件（按实际条数采集）")
        rows = []
        for mid in ids:
            try:
                rec = await read_list_row(page, mid)
            except Exception as e:
                print(f"  跳过 {mid}：{type(e).__name__}")
                continue
            rows.append(rec)
            print(f"  [{len(rows):2d}] {rec['发件人'][:12]:12s} | "
                  f"{rec['主题'][:26]:26s} | {rec['时间']} | {rec['邮箱']}")
        save_csv(PRIVATE / "demo_list.csv", LIST_FIELDS, rows)

        # ④ 自动爬取一封邮件正文
        print("步骤 4/4：点开第一封邮件，自动爬取正文内容")
        first_id = rows[0]["邮件ID"]
        await page.locator(f'{ROW_CSS}[data-mailid="{first_id}"]').locator(SUBJECT_CSS).click()
        await page.locator(BODY_CSS).first.wait_for(state="visible")
        body = await body_text(page, BODY_CSS)
        print(f"  正文可见字符数：{len(body)}")
        print(f"  正文开头：{body[:80]}")
        detail = {**rows[0], "正文": body, "正文可见字符数": len(body)}
        save_csv(PRIVATE / "demo_detail.csv", DETAIL_FIELDS, [detail])

        # 返回列表（界面语言不同时用浏览器后退兜底）
        for t in BACK_TEXTS:
            loc = page.get_by_text(t, exact=True)
            if await loc.count():
                try:
                    await loc.first.click(timeout=5000)
                    break
                except Exception:
                    pass
        else:
            await page.go_back()
        await page.locator(SCROLL_CSS).first.wait_for()
        print("  已返回收件箱列表")

        print("=" * 60)
        print("演示完成：列表 %d 行 + 正文 1 封，结果见 private_data/demo_*.csv" % len(rows))
        print("对应正式成果：private_data/mail_details.csv（阶段4 原始）、"
              "data/mail_details_public.csv（脱敏公开版）")
    finally:
        if not args.keep:
            await browser.close()
            await p.stop()
            print("  浏览器已关闭")
        else:
            print("  --keep：浏览器窗口保留，请手动关闭")


if __name__ == "__main__":
    asyncio.run(main())
