# lab03：QQ 邮箱采集（Playwright 版）

本目录按 `开始阅读.md` 要求，放在课程 `workspace/` 下，与 `L07_L08_visual/` 同级。

## 运行顺序

| 步骤 | 操作 |
|---|---|
| 0 | 安装已完成。每次上课：启动 Docker Desktop → 双击课程根目录下增量包里的 `start-course-visual.bat`，打开 JupyterLab 与浏览器画面 |
| 1 | JupyterLab 打开本目录的 `qqmail_lab03_playwright.ipynb`，**从单元1 开始顺序执行** |
| 2 | 单元2 提示扫码时，在浏览器画面用手机 QQ 扫码并确认（最长等 10 分钟） |
| 3 | 单元3 会自动打印节点清单并校准选择器；若某项「未命中」，按打印结果改 `CANDIDATES` 后**只重跑单元3** |
| 4 | 单元7 自动定位滚动容器；单元10 自动定位正文容器和「返回」文字 |
| 5 | 单元13 是选做附件，未选做**跳过，不要运行** |
| 6 | 采集完运行 `python make_public.py` 生成 `data/` 下三份脱敏 CSV |
| 7 | 下课：保存 Notebook → 新单元执行 `await browser.close()`、`await p.stop()` → `stop-course-visual.bat` |

> 内核重启后，要从单元1 重新按顺序执行（前面的变量和函数都保存在内存里）。

## 文件说明

| 文件 | 说明 |
|---|---|
| `qqmail_lab03_playwright.ipynb` | 四阶段 13 单元，所有 `____` 已补全 |
| `实验报告-Playwright版.md` | 已填好定位方式、代码解释与思考题；标 `【待填写】` 的必须抄真实运行输出 |
| `实验指导书-Playwright版.md` / `可视化环境安装说明.md` | 教师原始材料 |
| `make_public.py` | 生成三份脱敏公开 CSV |
| `.gitignore` | 忽略 `private_data/`、附件、登录态文件 |
| `private_data/` | **仅本地**：`qqmail_state.json`（登录 Cookie）、试采与演示副产物 |
| `data/` | 提交数据：`mail_basic.csv` / `mail_pages.csv` / `mail_details.csv` 为阶段 2/3/4 的**原始未脱敏结果**；`id_map.json` 是 M001–M008 与原始邮件 ID 的对应；`*_public.csv` 为脱敏参考版 |
| `images/` | 提交用证据截图 |

> 本次提交按「不做脱敏」要求附上原始 CSV（含真实发件邮箱、主题、正文与邮件 ID），`*_public.csv` 保留便于对照报告里的 M001–M008 代号。
> 唯一未上传的是 `private_data/qqmail_state.json`：它是 QQ 邮箱的有效登录 Cookie，属于账号凭据而非实验数据，公开后他人可免扫码登录该邮箱。

## 提交前检查

- [ ] Notebook 输出里没有账号、邮箱地址、正文原文；必要时 Clear All Outputs 后只保留必要输出
- [ ] `data/` 三份公开 CSV 已由 `make_public.py` 生成，`private_data/` 没有出现在 `git status`
- [ ] 截图已遮挡账号、邮箱、正文、可视化连接地址
- [ ] 报告里所有 `【待填写】` 都已换成真实数字或写明未完成原因
- [ ] 四阶段结束后，把整个 `lab03/` 一次上传到原 GitHub 仓库，学习通只交仓库链接

## 当前环境状态（2026-11-20 已安装并自检通过）

- **实际运行的课程根目录**：`C://Users//a2337//Desktop//大数据采集与处理-学生实验环境//`（容器 `workspace` 挂载源与 compose working_dir 都指向这里）。**D 盘还有一份同名课程副本，不是当前运行的那份，不要在那里双击 bat。**
- 增量包 `L07_L08_Playwright_Visual_Addon` 已放在上述根目录（与 `start-course.bat` 并列），版本 `2026.11.02.1`，离线镜像 SHA256 校验通过；`install-visual.bat` 执行成功，方式为 `offline-import`。
- 已启动图形服务并通过 `check-visual.bat` 等价自检：「检查通过：原工作区及新增显示服务正常」。显示页面 `http://127.0.0.1:16080/` 返回 HTTP 200；JupyterLab 在 `http://127.0.0.1:8888/lab`。
- 容器内实测 `course_visual.prepare()` → `{'display_ready': True}`，`DISPLAY=pwvisual-e3fd565aeac2:99`；环境已核实 Playwright 1.62.0 + 完整 Chromium。
- `workspace/L07_L08_visual/` 与 `workspace/lab03/` **同级**，正是 Notebook 单元 1 的 `sys.path` 指向，代码不用改。
- 容器内版本：Python 3.12.3、Playwright 1.62.0、pandas 3.0.5、ipykernel 7.4.0、JupyterLab 4.6.3。
- 以后每次上课：启动 Docker Desktop → 双击 `start-course-visual.bat`；下课双击 `stop-course-visual.bat`。出问题时双击 `check-visual.bat`，把 `logs/` 交教师，不要删除容器、数据卷或重装 Docker。
- `workspace/.pwvisual-private-*` 含显示认证信息，不要分享、不要上传。
- **界面语言注意（2026-11-20 实测）**：Chromium 以 `--lang=en-US` 启动，QQ 邮箱登录后可能显示**英文界面**（`Inbox` / `Sent` / `Compose`）。单元 2 已改成 `get_by_text("收件箱").or_(get_by_text("Inbox"))` 兼容中英文；单元 10 的返回控件候选加了 `Back` / `Back to list` 等英文文字，并在找不到时用 `page.go_back()` 兜底；单元 13 下载按钮文字兼容「下载 / Download」。若已登录，单元 2 会跳过重新导航、直接判定成功（实测 `or_count=1, or_visible=true`）。
- 单元 1 每重跑一次就会多开一个 Chrome 窗口（曾出现 `about:blank` 空白窗口遮挡登录页）。**已登录后不要重跑单元 1**，只重跑单元 2 即可。
- **选择器已按真实页面固化（2026-11-20 单元3 实测）**：`ROW_CSS=[data-mailid]`、`SUBJECT_CSS=.mail-subject`、`TIME_CSS=.mail-time`、`HOVER_CSS=.cmp-account-wrap`、`EMAIL_CSS=.cmp-basic-email`。原自动选中的 `[class*='email']` 会误命中右上角本人账号 `.user-email`（常驻 DOM），使 `wait_for(state="hidden")` 卡死，已移除该候选。
- 本账号收件箱**实际只有 8 封邮件**（页面显示 `8 mails`），单元 5 会如实采集 8 条并打印提示；指导书写「10 封」，若老师要求严格达标，自行补发练习邮件后重跑单元 5 即可。
- **⚠ 千万别在扫码后重跑单元 1**（2026-11-20 实测踩坑）：旧版单元 1 每次都 `p.chromium.launch()` + `browser.new_context()`，会开一个全新的空白浏览器、丢掉扫码得到的 cookie，随后单元 3 所有选择器都显示 `:0`、单元 5 在 `page.locator(ROW_CSS).first.wait_for()` 报 `TimeoutError: Timeout 20000ms exceeded`。现已修复：单元 1 改成**幂等**（检测到 `page` 已在 `home/index` 就复用），单元 2 登录成功会把 `context.storage_state()` 存到 `private_data/qqmail_state.json`（37 个 cookie，已被 `.gitignore` 排除），以后即使重建浏览器也能免扫码恢复；单元 3 在页面没有邮件行时直接报「请先重跑单元 2」，单元 4 的 `get_ids()` 超时也会给同样的中文提示。
- 本次恢复方式（无需重新扫码）：在 Jupyter 内核里从 `gc.get_objects()` 找回仍 connected 的已登录 `Page` 对象，重新绑定全局 `page / context / browser`，导出登录态，并关掉两个多余的 `about:blank` 窗口。
- 单元 7 实测的列表容器为 `.mail-list-page .ui-float-scroll-body`（唯一命中、含 8 行、512/512）；自动选择逻辑优先挑含 `[data-mailid]` 且最内层的容器，同名容器多个时用 `:has([data-mailid])` 精化，避免误选左侧菜单或页面根节点。
- **单元 7 的滚动容器已适配"邮件不足一屏"**（2026-11-20 预演发现）：本账号只有 8 封邮件，列表容器 `.ui-float-scroll-body` 的 `scrollHeight/clientHeight` 都是 512，原函数只找「内容超出」的元素会返回空列表并抛 `RuntimeError: 没找到可滚动容器`。现改为先认出 `overflow-y: auto/scroll` 的列表容器，再判断是否真需要滚动；无需滚动时打印提示，`collect_batches()` 会在「已到列表末尾」提前结束（只跑 1 批，采 8 条），报告中如实说明即可。

## 2026-12-02 四阶段实跑结果（已全部完成）

- 环境：Docker Desktop 重启后三个容器自动恢复；内核需 `os.chdir("/home/pwuser/workspace/lab03")` 并 `course_visual.prepare()` 才能拿到 DISPLAY。
- 登录态快照 12 天后失效（跳转 `cancel_login=true&from=get_ticket_fail`），重新扫码后单元 2 会覆盖保存新的 `private_data/qqmail_state.json`。
- 真实结果：8 封邮件（收件箱实际只有 8 封）→ `mail_basic.csv` 8×4 → `mail_pages.csv` 8×5（第 1 批 8 条、唯一 8、重复 0，提前到列表末尾结束）→ `mail_details.csv` 8×7（正文 8/8 有可见文字）。
- **正文在 Shadow DOM**：`.mail-detail-content` 内 `.xmail-html-render-shadow-wrap` 挂 shadowRoot，`inner_text()` 恒为空。单元 10 的 `body_text(css)` 遍历 shadowRoot 取文本，首次跑出 0 条正文后已修复并重跑单元 10—12。
- `SCROLL_CSS` 实测为 `div.ui-float-scroll-body:has([data-mailid])`。
- `data/` 三份公开 CSV 由 `make_public.py` 生成（各 8 行，原始邮箱与原始邮件 ID 出现次数均为 0）；`images/` 已放 7 张脱敏证据图；报告已按真实输出填好数字与排错过程。
- 仍未做：单元 13 选做附件下载；收件箱不足 10 封、只跑 1 批属如实记录；报告中的课时日期与 Jupyter 代码/输出类实拍截图请按课堂实际补齐。
