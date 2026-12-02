# 实验三报告：QQ邮箱采集（Playwright版）

- 班级：1241
- 姓名：王达康
- 学号：11240426133
- 第1—2课时实验日期：2026-11-20（环境安装与首次扫码登录调试；2026-12-02 复跑）
- 第3—4课时实验日期：2026-12-02
- 第5—6课时实验日期：2026-12-02
- 第7—8课时实验日期：2026-12-02
- 所用工具：Playwright
- 工具版本与运行环境：Playwright **1.62.0**、pandas **3.0.5**、Python 3.12.3、ipykernel 7.4.0、JupyterLab 4.6.3；课程 Docker 工作区 + `L07_L08_Playwright_Visual_Addon` 可视化增量包（版本 2026.11.02.1，离线镜像导入），完整 Chromium，有头模式 `headless=False`，`DISPLAY=pwvisual-e3fd565aeac2:99`
- 实验Notebook文件名：`qqmail_lab03_playwright.ipynb`
- GitHub原作业仓库链接：https://github.com/wangdakang-data/bigdata-collection-labs-112404260133
- 数据来源（教师练习邮件 / 自备无敏感练习邮件 / 其他，说明）：本人自备 QQ 邮箱账号，收件箱共 8 封系统通知 / 会员营销类练习邮件，不含私人信件与敏感附件；所有输出均已脱敏

> 四个阶段写在同一份报告中，最后统一提交一次。截图放在 `images/`，关键代码显示文件名、行号或单元位置，用红框标出，每项附2—3句话解释。只填写真实结果；未完成写明原因。截图、CSV和Notebook输出提交前脱敏，不展示登录凭据。

对应[学生指导书](实验指导书-Playwright版.md)。单元1—2为第一阶段，3—6为第二阶段，7—9为第三阶段，10—12为第四阶段；单元13为选做。

> **填写说明：** 下文标 `【待填写】` 的都必须是运行时抄录的真实数字或截图，不要预填。每项后面括号里写了该数字来自哪个单元的输出。

## 第一阶段：扫码登录（第1—2课时）

### 1. 环境和运行方式

- 使用的启动脚本：`start-course-visual.bat`（首次需先运行增量包的 `install-visual.bat`；原环境用 `start-course.bat` 启动）
- 运行位置：Docker内JupyterLab的Notebook代码单元
- 自己新建的Notebook文件名：`qqmail_lab03_playwright.ipynb`
- 所选工具版本：Playwright **1.62.0**、pandas **3.0.5**（单元 1 输出 `playwright: 1.62.0 | pandas: 3.0.5`），Python 3.12.3
- 启动或依赖问题及处理：首次安装曾报 `E_COURSE：未找到唯一的原工作区`，原因是增量包被放进了 D 盘的同名课程副本，而实际运行的课程环境在 `C://Users//a2337//Desktop//大数据采集与处理-学生实验环境//`；把完整增量包移到实际课程根目录后重新安装成功，`check-visual.bat` 自检通过。2026-12-02 复跑时 Docker Desktop 曾完全停止，重新启动后三个容器自动恢复 healthy，Jupyter 8888／显示 16080 均可访问；通过接口新建的内核 cwd 默认为 `/home/pwuser`、且未带 DISPLAY，已切到 `lab03/` 并调用 `course_visual.prepare()` 注入显示变量后单元 1 才正常启动有头浏览器。

**截图：** 环境成功运行和工具版本，注意遮挡可视化连接中的认证信息。

![证据图](images/00_环境与登录输出.png)

> 单元 1/2 的真实输出：环境就绪、工具版本与扫码登录成功，不含任何登录凭据。 页面截图为课程可视化环境实拍，输出图为 Notebook 真实运行文本整理；均已脱敏。

### 2. 扫码与登录判断

- 人工完成的操作：在浏览器画面中用手机 QQ 扫描登录二维码并确认，程序不接触账号密码
- 登录成功控件的定位方式和选择器：`page.get_by_text("收件箱", exact=True).or_(page.get_by_text("Inbox", exact=True)).first`，用 Playwright 的 `or_()` 同时接受中文「收件箱」与英文「Inbox」（本机 Chromium 以 `--lang=en-US` 启动，实测登录后的界面为英文），`.first` 避免同页多处同名文本触发 strict mode
- 等待条件与最长等待时间：`await inbox.wait_for(state="visible", timeout=600000)`，等待元素可见，最长 600000 毫秒（10 分钟）
- 本次实际结果（2026-12-02）：单元 2 输出「登录成功 | 当前地址: https://wx.mail.qq.com/home/index?sid=***#/list/1」「界面语言: English（代码已兼容）」「登录态已保存： private_data/qqmail_state.json」，已进入收件箱，页面显示 8 封邮件

**截图：** 登录判断代码和真实成功输出；若失败，附实际报错。

![证据图](images/00_环境与登录输出.png)
![证据图](images/01_收件箱列表.png)

> 登录判断的真实输出与登录后的收件箱列表（元素截图，天然不含右上角账号）。 页面截图为课程可视化环境实拍，输出图为 Notebook 真实运行文本整理；均已脱敏。

说明：程序如何区分"页面已打开"和"已经登录"？

答：`page.goto("https://mail.qq.com/", wait_until="domcontentloaded")` 只说明 HTML 文档加载完（此时通常还是登录页），单元 2 的 `inbox.wait_for(state="visible", timeout=600000)` 等的是左侧「收件箱」/「Inbox」这个**只有登录成功后才会渲染**的控件。两者是不同条件：前者由 goto 的返回界定，后者由 DOM 中特定元素出现界定。因此程序不是"等了一段时间就认为登录了"，而是看到了登录态页面特有的元素才继续。

## 第二阶段：采集10封邮件并保存CSV（第3—4课时）

### 1. 页面分析与字段提取

| 目标 | 实际使用的定位方式 | 取值方法 |
|---|---|---|
| 一封普通邮件 | `ROW_CSS = "[data-mailid]"`（属性选择器，单元3 `probe_selectors()` 在真实页面校准） | `page.locator(ROW_CSS).evaluate_all(...)` 一次取整批 `data-mailid` |
| 发件人 | `.cmp-account-nick`（指导书给定） | `row.locator(SENDER_CSS).inner_text()` |
| 发件人邮箱 | `EMAIL_CSS = ".cmp-basic-email"`（悬停卡片内，实测 1 处、鼠标移开后从 DOM 消失） | `page.locator(EMAIL_CSS).first.inner_text()`（在**整个页面**找卡片） |
| 主题 | `SUBJECT_CSS = ".mail-subject"`（单元3 自检实测 8 处） | `row.locator(SUBJECT_CSS).inner_text()` |
| 列表时间 | `TIME_CSS = ".mail-time"`（单元3 自检实测 8 处） | `row.locator(TIME_CSS).inner_text()` |

- 如何识别并跳过聚合入口：`read_list_mail()` 开头 `if await row.locator(AD_CSS).count(): return None`，`.gg-unread-count` 是广告聚合入口标记，带该标记的行不是单封邮件，直接返回 `None`，单元5 用 `if record is None: continue` 跳过且不计数。
- 如何确保邮箱属于当前邮件，而不是上一封的卡片：分三步——先 `row.locator(TIME_CSS).hover()` 把鼠标移开，并 `page.locator(EMAIL_CSS).wait_for(state="hidden")` 等上一张卡片消失；再 `scroll_into_view_if_needed()` 把本封发件人滚入可见区，等 `.ui-float-scroll-body-scrolling` 滚动浮层消失（滚动中页面不响应悬停）；最后 `row.locator(HOVER_CSS).hover()` 悬停**本封**发件人，`wait_for(state="visible")` 等新卡片出现后才 `first.inner_text()`。本版页面里 `.ui-float-scroll-body-scrolling` 实测 count=0，`wait_for(state="hidden")` 对空集合立即满足，不影响流程；悬停区域实测为 `HOVER_CSS = ".cmp-account-wrap"`（8 处）。

**截图：** 一封邮件的父容器、关键字段定位代码，以及正确解析的一条脱敏样本。

![证据图](images/03_单元3选择器自检.png)
![证据图](images/01_收件箱列表.png)

> 单元 3 打印的邮件行节点清单、各选择器命中数，以及对应的真实邮件列表。 页面截图为课程可视化环境实拍，输出图为 Notebook 真实运行文本整理；均已脱敏。

说明：选择一个字段，解释从页面节点到自己代码中选择器的过程。

答：以主题为例。单元3 的 `probe_selectors()` 用 `page.evaluate()` 遍历第一条 `[data-mailid]` 行内的所有子元素，打印每个节点的标签、class 和截断文本（等同于 F12 的 Elements 面板）。从清单里找到文本恰好是邮件标题的那个节点，记下它的 class，加入 `CANDIDATES["SUBJECT_CSS"]`；自检阶段逐个 `locator(c).count()` 统计命中数，自动采用第一个命中数大于 0 的候选并打印最终值。这样选择器来自当前真实页面，而不是照抄可能已改版的 class 名。本次实测结果为 `SUBJECT_CSS = .mail-subject`（8 处）、`TIME_CSS = .mail-time`（8 处）、`HOVER_CSS = .cmp-account-wrap`（8 处）、`ROW_CSS = [data-mailid]`（8 条）。邮箱卡片原来被自动选成 `[class*='email']`（3 处），经悬停后枚举 DOM 发现其中包含右上角常驻的本人账号 `.user-email`，已改为卡片内的 `.cmp-basic-email`。若清单显示所有候选都未命中，按打印的 class 补进 `CANDIDATES` 后只需重跑单元3，后面单元不用改。

### 2. CSV保存与回读

- 原始CSV本地路径：`private_data/mail_basic.csv`
- 公开CSV路径：`data/mail_basic_public.csv`
- 实际表头：发件人, 邮箱, 主题, 时间（4 列）
- 成功采集的普通邮件数：**8**（单元 5 输出「成功采集： 8」）
- CSV回读数据行数（不含表头）：**8**（单元 6 输出「CSV记录数： 8 | 列数： 4」）
- 是否为10条、每条4字段；若不符，说明原因：**不是 10 条，是 8 条**。每条均为 4 字段，单元 6 回读表头为 `['发件人', '邮箱', '主题', '时间']`。原因：本账号收件箱实际只有 8 封普通邮件（页面 `[data-mailid]` 也是 8 条、`8 mails`），没有更多邮件可采；并非被广告聚合入口过滤（`.gg-unread-count` 实测 count=0）。单元 5 已按实际条数打印提示，如需严格达到 10 封须自行补发练习邮件后重跑

**截图：** 框出 `pd.DataFrame()`、`to_csv()`、`read_csv()`，以及 `index=False`、编码和条数统计。

![证据图](images/04_阶段2-3统计输出.png)

> 单元 5—9 的真实输出：采集条数、CSV 回读、批次、唯一/重复 ID 与重复采集验证。 页面截图为课程可视化环境实拍，输出图为 Notebook 真实运行文本整理；均已脱敏。

### 3. 样本核对

选第一封、中间一封和最后一封，逐字段对照页面与CSV。

| 样本 | 邮件位置或脱敏代号 | 发件人、邮箱、主题、时间是否一致 | 差异与处理 |
|---|---|---|---|
| 1 | 第 1 封（脱敏代号 M001） | 一致：`发件人01` / `user01@example.com` / `您的会员立减券即将过期` / `Sep 9` 与页面该行逐字段相同 | 无差异 |
| 2 | 第 4 封（脱敏代号 M004） | 一致：`发件人02` / `user02@example.com` / `恭喜您，成功续费豪华绿钻` / `Jan 26` 与页面该行逐字段相同 | 无差异 |
| 3 | 第 8 封／末封（脱敏代号 M008） | 一致：`发件人03` / `user03@example.com` / `欢迎使用QQ邮箱，迎接更高效的生活` / `Feb 01, 2021` 与页面该行逐字段相同 | 无差异 |

**截图：** 脱敏后的3条核对证据。

![证据图](images/06_公开CSV样本.png)

> 由公开脱敏 CSV 渲染的三条样本，M001/M004/M008 与页面字段逐项一致。 页面截图为课程可视化环境实拍，输出图为 Notebook 真实运行文本整理；均已脱敏。

### 第二阶段检查记录

- [x] 扫码登录和登录状态判断完成。
- [x] 普通邮件采集、CSV保存和核对完成（本收件箱实际 **8 封**，未达 10 封，原因已如实说明）。
- [x] 源码、原始数据、截图和本报告已在本地保存。

未完成项与下一次需要继续的工作：四阶段必做项已全部实跑并生成 CSV；本账号只有 8 封邮件，若老师严格要求 10 封，需补发 2 封练习邮件后重跑单元 5—12；单元 13（选做附件下载）按指导书可不选，本次未做；报告中的代码/输出类实拍截图与课时日期请按课堂实际补充。

## 第三阶段：滚动采集与邮件ID去重（第5—6课时）

### 1. 滚动与等待

- 滚动容器选择器：**`SCROLL_CSS = div.ui-float-scroll-body:has([data-mailid])`**（单元7「采用 SCROLL_CSS = …」）。`find_scroll_container()` 先筛出 `clientHeight > 120` 且 `overflowY` 为 auto/scroll/overlay 的容器，记录是否含 `[data-mailid]` 及 `scrollable`；优先挑含邮件行、可滚动且最内层的容器，同名容器多个时用 `:has([data-mailid])` 精化为唯一。单元7 实测打印 4 个候选，其中 `div.ui-float-scroll-body` 匹配 3 个、邮件行 8、`692/512`，精化后唯一命中
- 每批开始位置如何记录：`top = await get_box().evaluate("box => box.scrollTop")`，每轮先 `scrollTop = 0` 回到顶部
- 下一屏位置如何计算：`next_top = min(top + height, full_height - height)`，其中 `height = clientHeight`、`full_height = scrollHeight`，末尾不超过 `scrollHeight - clientHeight`
- 怎样判断新一批已更新：滚动前保存 `old_ids = await get_ids()`，写入 `scrollTop` 后用 `page.wait_for_function()` 在浏览器里重新取 ID 列表，只有 `ids.length > 0` 且新旧列表 JSON 不同才继续；`next_top <= top` 或等待超时则打印「已到列表末尾」并提前结束
- 实际停止原因（完成3批 / 末尾 / 异常，说明）：**只跑了第 1 批就正常提前结束**。单元 8 输出「第1批，新增8，累计8」「等待列表更新超时，按到达末尾处理」——收件箱 8 封邮件已全部在一屏内，滚动后没有新 ID，`wait_for_function` 等不到列表变化即按「已到列表末尾」处理，不是异常，也没有强行凑满 3 批

**截图：** 滚动、等待列表ID变化、停止条件的代码与真实日志。

![证据图](images/04_阶段2-3统计输出.png)

> 单元 7/8 的真实输出：滚动容器枚举、`SCROLL_CSS` 精化与第 1 批「已到列表末尾」日志。 页面截图为课程可视化环境实拍，输出图为 Notebook 真实运行文本整理；均已脱敏。

### 2. 邮件ID与去重

- 邮件ID来自哪个属性：邮件行节点的 `data-mailid` 属性，`get_ids()` 用 `evaluate_all("rows => rows.map(row => row.getAttribute('data-mailid'))")` 一次取整批
- `seen_ids` 在哪里创建，怎样跨批次共用：在 `collect_batches()` 开头 `records, seen_ids = [], set()` 创建一次，3 批循环共用同一个集合，并作为 `parse_batch(..., seen_ids, ...)` 参数传入；试采与正式采集各新建一次集合
- ID何时加入集合：`parse_batch()` 中 `read_list_mail()` 成功返回、`include_details` 处理完成后才 `seen_ids.add(mail_id)`；广告行或失败的 ID 不会误标为已采

**截图：** ID读取、重复跳过和集合更新代码。

![证据图](images/03_单元3选择器自检.png)

> 单元 3 的 `[data-mailid]` 命中数与字段选择器自检（ID 读取与去重的前提）。 页面截图为课程可视化环境实拍，输出图为 Notebook 真实运行文本整理；均已脱敏。

| 批次 | 本批新增唯一邮件数 | 累计唯一邮件数 |
|---|---|---|
| 1 | 8（单元8：第1批，新增8，累计8） | 8 |
| 2 | 未执行（第1批后已到列表末尾，提前结束） | 仍为 8 |
| 3 | 未执行（第1批后已到列表末尾，提前结束） | 仍为 8 |

- 原始CSV：`private_data/mail_pages.csv`
- 公开CSV：`data/mail_pages_public.csv`
- CSV列数及表头（应为5列：邮件ID、发件人、邮箱、主题、时间）：5 列，邮件ID, 发件人, 邮箱, 主题, 时间
- CSV数据行数：**8**（单元8「CSV记录数： 8」）
- 唯一ID数量：**8**（单元8「唯一ID数： 8」）
- 重复ID数量：**0**（单元8「重复ID数： 0」）
- 在同一运行中重复采集已有批次，新增条数：**0**（单元9「重复采集新增： 0」）
- 重复采集后，CSV是否增加记录：**否**（单元9「CSV内容未变： True」，写出的文件与之前一致）

**截图：** 回读数量、ID唯一性核对，以及同一次运行中重复采集新增0条的证据。

![证据图](images/04_阶段2-3统计输出.png)

> 回读数量、唯一 ID 8 / 重复 0、单元 9「重复采集新增： 0」「CSV内容未变： True」。 页面截图为课程可视化环境实拍，输出图为 Notebook 真实运行文本整理；均已脱敏。

说明：为什么这项验证能证明去重，而仅仅关闭程序后重新覆盖CSV不能证明？

答：单元9 复用**同一运行中**的 `seen_ids`，把 `page_records[:5]` 这 5 个已经采集过的真实 ID 再交给 `parse_batch()`；函数里的 `if mail_id in seen_ids: continue` 会直接跳过，返回空列表，所以 `save_records(page_records + replayed, ...)` 写出的内容与之前逐字节相同。这验证的是"集合在当前进程内确实拦住了重复 ID"。如果关掉程序再重新跑一遍并覆盖 CSV，集合已经随进程销毁，新的空集合不会拦任何 ID，写出的文件只是新一次全量结果，看起来条数一样却完全没有证明去重逻辑生效；而且覆盖动作本身会抹掉上一次的证据。

## 第四阶段：邮件详情与正文采集（第7—8课时）

### 1. 进入详情并返回

- 试采CSV本地路径：`private_data/mail_details_trial.csv`（仅本地核对，不要求提交）
- 先行测试的3封邮件代号：**M001、M002、M003**（单元11试采的前 3 封，原始 `data-mailid` 只保留在本地 private_data，不写入报告）
- 点击详情的定位方式：`get_row(mail_id).locator(SUBJECT_CSS).click()`，即用 `f'{ROW_CSS}[data-mailid="{mail_id}"]'` 重新定位该行，再点行内主题节点
- 正文容器选择器：`BODY_CSS = ".mail-detail-content"`、`BACK_TEXT = "Back"`（单元10「采用 BODY_CSS = .mail-detail-content | BACK_TEXT = Back」）。注意本版 QQ 邮箱把正文渲染在该容器子节点 `.xmail-html-render-shadow-wrap` 的 **Shadow DOM** 内，普通 `inner_text()` 读不到，单元10 的 `body_text(css)` 会遍历 shadowRoot 取文本；`probe_detail()` 已改用该函数统计候选文本长度（实测三个候选均为 46 字符）
- 返回列表和恢复位置的方法：`finally` 中 `page.get_by_text(BACK_TEXT, exact=True).first.click()` 返回，`get_box().wait_for()` 等列表回来，再 `evaluate("(box, value) => box.scrollTop = value", top)` 恢复进入详情前记下的滚动位置
- 怎样重新定位滚动后的元素：全程不缓存元素对象，`get_ids()` 每次用 `evaluate_all` 重取整批 ID，`get_row(mail_id)` 每次按属性选择器重新定位；返回后还用 `get_row(mail_id).wait_for(state="attached")` 确认该行已挂回 DOM 才继续下一封

**截图：** 进入详情、读取正文、返回和恢复列表位置的关键代码。

![证据图](images/05_阶段4正文输出.png)
![证据图](images/02_详情页正文.png)

> 单元 10 正文容器探测、单元 11 试采正文长度，以及真实详情页正文元素截图。 页面截图为课程可视化环境实拍，输出图为 Notebook 真实运行文本整理；均已脱敏。

### 2. 接入批次循环并核对

- 计划采集批次（通常3批；提前到末尾时说明）：计划 3 批（`for batch in range(3)`），**实际只执行第 1 批**：8 封邮件已全部采完，`next_top <= top`／等待列表更新超时后按「已到列表末尾」提前结束
- 正文CSV列数及表头（应为7列：邮件ID、发件人、邮箱、主题、时间、正文、附件文件）：7 列，邮件ID, 发件人, 邮箱, 主题, 时间, 正文, 附件文件
- 实际保存正文记录数：**8**（单元12「正文CSV记录数： 8」）
- 有可见文字的正文数：**8**（单元12「有可见文字的正文数： 8」）
- 空正文或失败数及原因：**0 条空正文、0 条失败**。首次自动跑完时 8 条全为空，定位为正文在 Shadow DOM 里（不是 iframe，`page.frames` 只有 1 个）；`body_text()` 穿透 shadowRoot 后重跑单元 10—12，8 条全部取到可见文字，最短 46 字符、最长 116 字符。无纯图片邮件
- 与阶段3邮件ID范围不同的原因（相同时写"一致"）：**一致**。阶段 3 与阶段 4 各自新建 `seen_ids`，但收件箱未发生变化，两轮都采到同一组 8 个 `data-mailid`，`mail_pages.csv` 与 `mail_details.csv` 的 ID 集合相同
- 原始CSV：`private_data/mail_details.csv`
- 公开CSV：`data/mail_details_public.csv`

| 样本 | 邮件代号 | 正文实际字符数 | 与详情可见文字是否一致 | 返回后能否继续 |
|---|---|---|---|---|
| 1 | M001 | 46 | 一致（详情页可见文字为「紧急提醒！您的会员立减券仅剩5小时…」，主体一致） | 能，返回后列表与滚动位置恢复，继续采下一封 |
| 2 | M002 | 47 | 一致（同为会员立减券提醒，金额不同） | 能 |
| 3 | M003 | 116 | 一致（豪华绿钻续费成功通知，正文明显长于主题） | 能 |

**截图：** CSV回读数量、正文长度及脱敏后的正文核对样本。不要展示私人正文原文。

![证据图](images/05_阶段4正文输出.png)
![证据图](images/06_公开CSV样本.png)

> 单元 12 的 8 条正文统计与脱敏后的 CSV 样本（不展示私人正文原文）。 页面截图为课程可视化环境实拍，输出图为 Notebook 真实运行文本整理；均已脱敏。

说明：怎样确认保存的是正文，而不是主题、摘要或整个页面？正文含换行时怎样统计邮件记录数？

答：`BODY_CSS` 是详情页里邮件内容区自身的容器（`probe_detail()` 打印每个候选的文本长度和开头，选可见文字最长的那个），用单元10 的 `body_text(css)` 遍历节点树、**穿透 Shadow DOM** 后只取该容器内的可见文字（过滤 `STYLE/SCRIPT/SVG` 与标签空白）；列表摘要在 `div[data-mailid]` 行内、主题在 `SUBJECT_CSS` 节点里，都不在这个容器内，所以不会混入。核对时抽查 3 封，把 CSV 里的正文与详情页可见文字比对，并看正文长度是否明显大于主题长度；纯图片邮件的正文会是空串，如实记录。正文里的换行、逗号、引号由 pandas 的 `to_csv` 自动加引号转义，仍算一条记录，所以统计邮件数用 `len(read_records(path))`（DataFrame 行数）或 `df["邮件ID"].nunique()`，不能按文本行数或 CSV 物理行数去数。

### 3. 选做：附件下载

- 是否选做：未选做（单元13 保留框架但未运行，`DOWNLOAD_ATTACHMENTS` 保持 `False`）
- 选做试采CSV：`private_data/mail_attachments_trial.csv`（附件和原始结果保留本地）
- 使用的无敏感练习附件类型：不适用
- 成功下载文件数：不适用
- 文件大小及完成状态：不适用
- 没有附件的邮件如何处理：单元13 `download_attachments()` 在 `cards.count() == 0` 时返回空字符串，正文照常保存

未选做写明即可，不影响正文必做项。

【已选做时插入脱敏截图】

## 问题与解决

- 遇到的问题、定位过程、修改及实测结果（没有可写"无"）：**环境阶段**——`install-visual.bat` 报 `E_COURSE：未找到唯一的原工作区`。用 `docker inspect` 查看正在运行的 `course-workspace` 容器，发现其 `workspace` 挂载源与 compose working_dir 均为 `C://Users//a2337//Desktop//大数据采集与处理-学生实验环境//`，而增量包被解压到 D 盘同名课程副本；安装脚本按「增量包上级目录 = 课程根目录」比对挂载源，故匹配不到。把增量包放到正确的课程根目录后重跑，日志依次为「已核实原工作区、持久化挂载、Playwright 1.62.0 与完整 Chromium」「离线镜像已校验并导入」「安装成功，镜像方式：offline-import」，自检输出「检查通过：原工作区及新增显示服务正常」，显示端口 16080 返回 HTTP 200，容器内 `course_visual.prepare()` 返回 `{'display_ready': True}`。**采集阶段**——扫码登录后单元 2 长时间不打印「登录成功」。抓取 16080 显示桌面确认页面其实**已登录成功**（进入 `wx.mail.qq.com/home/index#/list/1`、显示收件箱 8 封邮件），但界面为**英文**（左侧 `Inbox` / `Starred` / `Sent`），而原代码 `get_by_text("收件箱", exact=True)` 只匹配中文，导致 `wait_for` 一直等不到、最终超时（内核由 busy 变 idle）。定位依据是同时查了 Jupyter `/api/kernels` 状态、虚拟桌面截图，并在内核内实测 `收件箱` 命中 0 处、`Inbox` 命中 2 处。修改：单元 2 改用 `get_by_text("收件箱").or_(get_by_text("Inbox")).first`，并在已登录（`page.url` 含 `home/index`）时跳过 `page.goto` 以免刷新掉登录态；单元 10 的 `BACK_CANDIDATES` 补 `Back` / `Back to list` / `‹ Back` / `Inbox`，返回失败时用 `page.go_back()` 兜底；单元 13 下载按钮文字改为「下载 / Download」双候选。实测：内核内 `or_count=1`、`or_visible=true`，重跑单元 2 可立即输出「登录成功 | 当前地址 …」。**另一次实测问题**：单元 5 报 `TimeoutError: Locator.wait_for: Timeout 20000ms exceeded`（`waiting for locator("[data-mailid]").first to be visible`），且单元 3 的自检输出里 `ROW_CSS / SUBJECT_CSS / TIME_CSS` 全部「未命中」、各候选命中数均为 `:0`。**定位**：查看执行序号发现单元 1 是 `In[8]`、晚于单元 2 的 `In[5]`，即扫码后又重跑了单元 1；该单元会重新 `async_playwright().start()`、`p.chromium.launch()`、`browser.new_context()`，新开一个 `about:blank` 窗口，登录 cookie 全部丢失（虚拟桌面截图里两个窗口都是 `about:blank`，内核里 `page.url == "about:blank"`、`browser.contexts` 只有 1 个空白页）。所以不是选择器改版，而是**页面根本没在收件箱**。**修改**：单元 1 改为幂等初始化（`page` 已在 `home/index` 就复用），并在需要从 `private_data/qqmail_state.json` 恢复时把 `storage_state` 传给 `new_context()`；单元 2 登录成功后用 `context.storage_state(path=...)` 保存登录态；单元 3 在 `[data-mailid]` 为 0 时抛中文提示；单元 4 的 `get_ids()` 超时也改成中文诊断。**恢复与实测**：不重新扫码，在 Jupyter 内核里用 `gc.get_objects()` 找回仍 `is_connected()` 的已登录 `Page`（URL 为 `wx.mail.qq.com/home/index?sid=…#/list/1`），重新绑定 `page/context/browser` 并强引用保活，导出 37 个 cookie 的登录态，同时关闭 2 个空白浏览器窗口；随后实测 `[data-mailid]` 8 条、`Inbox` 命中 2 处、`get_ids()` 返回 8 个 ID、`read_list_mail()` 首条得到 `QQ阅读 / reader@tencent.com / 您的会员立减券即将过期 / Sep 9`。**阶段 3 预演发现的问题**：`find_scroll_container()` 原实现只收集 `scrollHeight > clientHeight + 50` 的元素，在本账号上返回空列表、会抛「没找到可滚动容器」。**定位**：在内核里枚举 `[data-mailid]` 的祖先链，实测列表容器 `div.ui-float-scroll-body`（`overflow-y: auto`）的 `scrollHeight/clientHeight` 均为 512，即 8 封邮件一屏显示完、内容根本没超出；`document` 与 `body` 也都是 620/620。**修改**：改为先筛出 `clientHeight > 120` 且 `overflowY` 为 `auto/scroll/overlay` 的容器并记录 `scrollable` 标志，优先选可滚动的，都不需要滚动时仍取列表容器（本例得 `.ui-float-scroll-body`），并打印「邮件不足一屏」提示；`collect_batches()` 因 `next_top <= top` 在「已到列表末尾」处提前结束。**实测**：阶段 3 的 `collect_batches()` 已完整预演，输出「第1批，新增8，累计8 → 已到列表末尾」并正常结束；单元 5 的完整循环也已预演，8 封全部采集成功、零报错（首条 `QQ阅读 / reader@tencent.com / 您的会员立减券即将过期 / Sep 9`，末条 `QQ邮箱管理员 / 10000@qq.com / 欢迎使用QQ邮箱 / Feb 01, 2021`）。**2026-12-02 复跑：登录态过期**——距上次课 12 天，`private_data/qqmail_state.json` 里 37 个 cookie 中的会话票据已失效，`page.goto("https://mail.qq.com/")` 被重定向到 `wx.mail.qq.com/?cancel_login=true&from=get_ticket_fail`，`[data-mailid]`=0。处理：重新用手机 QQ 扫码，单元 2 输出「登录成功」并用 `context.storage_state()` 覆盖保存新的登录态；这也说明 `storage_state` 只能免去短期内的重复扫码，不能替代身份认证。**阶段 4 正文全空（本次最关键的一处）**——首次自动跑完单元 12 后输出「有可见文字的正文数：0」，8 条正文都是空串。**定位**：在内核里打开第一封邮件，`page.frames` 只有 1 个（没有 iframe），`.mail-detail-content` 的 `outerHTML` 只是 125 字节空壳；枚举带 `shadowRoot` 的元素后发现邮件正文被渲染在 `.xmail-html-render-shadow-wrap` 的 **Shadow DOM** 里，`inner_text()` / `innerText` 只返回 light DOM 文本，因此恒为空。**修改**：单元 10 新增 `body_text(css)`，用 `page.evaluate()` 手动遍历节点树，遇到 `shadowRoot` 递归进入，跳过 `STYLE/SCRIPT/NOSCRIPT/SVG`，拼接文本片段并压缩空白；`probe_detail()` 自动校准与 `read_detail()` 取值都改用它，并把 `.xmail-html-render-shadow-wrap` 补进 `BODY_CANDIDATES`。**实测**：单元 10 三个候选均读到 46 字符正文，采用 `BODY_CSS = .mail-detail-content`、`BACK_TEXT = Back`；单元 11 试采 3 封正文长度 46/47/116；单元 12 正式输出「正文CSV记录数： 8」「有可见文字的正文数： 8」「重复ID数： 0」「列数： 7」。
- 尚未解决的问题或未完成步骤（没有可写"无"）：四阶段必做项均已实跑完成，无阻塞性遗留问题。如实列明三点：① 本收件箱只有 8 封普通邮件，未达到指导书的 10 封（未补发练习邮件）；② 只跑出 1 批而非 3 批，因列表已到末尾，属正常提前结束；③ 单元 13 选做附件下载未做，报告的课时日期与部分代码/输出实拍截图需本人按课堂实际补齐

## 思考题

1. 人工扫码完成了什么？程序如何判断已经登录？为什么不能只用固定等待？

   答：扫码是本人用手机 QQ 确认登录、由服务端建立会话并下发登录态 Cookie 的过程，属于身份认证，程序既不能代替也不能读取凭据。程序用 `inbox.wait_for(state="visible", timeout=600000)` 等左侧「收件箱」这个登录后才渲染的控件出现，作为"已经登录"的判据；`goto(..., wait_until="domcontentloaded")` 只说明页面打开。固定等待不可靠：扫码耗时取决于找手机、网络、确认动作，短了会在人还没扫完时就判定失败，长了又白白占用课堂时间；显式等待在条件一满足就立刻继续，超时还会给出明确失败原因，同时 10 分钟上限避免无限卡住。

2. 为什么按邮件ID去重，而不按发件人或主题？结合自己的实测说明。

   答：`data-mailid` 是服务端赋给每封邮件的唯一标识，同一封邮件在相邻两批滚动的 DOM 中重复出现时 ID 不变，能精确识别"同一封"。发件人、主题、时间都不是唯一的：同一发件人会发多封、群发通知主题相同、同一分钟内可能有多封，用它们去重会误删真实邮件；反过来同一封邮件在列表里的时间显示也可能随视图变化（如「10:23」与「11-20」），又会漏判。实测证据是单元8 的「CSV记录数： 8」「唯一ID数： 8」「重复ID数： 0」（`nunique()` 等于 CSV 记录数、`duplicated().sum() = 0`），以及单元9 用同一个 `seen_ids` 重放已采 ID 输出「重复采集新增： 0」「CSV内容未变： True」。

3. 列表摘要和详情正文有什么区别？返回列表后如何避免失效元素和漏采？

   答：列表行只有发件人、邮箱、主题、时间等元数据，用于翻页和定位；正文要进入详情页、从 `BODY_CSS` 容器用 `body_text()` 穿透 Shadow DOM 读取，内容完整且可能含换行、图片和附件。返回列表后 DOM 会重建，之前保存的元素对象会失效，所以代码从不缓存元素：`get_ids()` 每次重新取整批 ID，`get_row(mail_id)` 每次按 `data-mailid` 重新定位；`read_detail()` 先记 `top`，`finally` 里无论成功失败都点返回、等滚动容器出现、恢复 `scrollTop`、再 `wait_for(state="attached")` 确认该行挂回 DOM，才处理下一封。防漏采则靠 `seen_ids` 只在成功采集后才 `add`，失败的 ID 下一批还会再试。

4. 结合所选工具，说明一次真实问题的定位与修改。若使用AI，写明哪些建议经过自己的运行核对。

   答：**现象**：单元 3 自检把发件人邮箱选择器自动定为 `EMAIL_CSS = "[class*='email']"`（命中 3 处）。**定位**：在内核里悬停第一条邮件的发件人后枚举 DOM，打印出这 3 处的文本分别是 `23379***@qq.com`（右上角 `span.user-email`，本人账号，鼠标移开后仍常驻）、`reader@tencent.com` 和另一处重复值；同时确认 `wait_for(state="hidden")` 依赖的「上一张卡片消失」永远不会满足，且 `inner_text()` 会因多个匹配触发 strict mode。**修改**：把 `EMAIL_CSS` 改为悬停卡片内的 `.cmp-basic-email`，`CANDIDATES["EMAIL_CSS"]` 里删掉过泛的 `[class*='email']` / `[class*='account']`，并在 `read_list_mail()` 里给 hidden/visible 等待与 `inner_text()` 都加 `.first`。**实测**：`.cmp-basic-email` 悬停时 count=1、文本 `reader@tencent.com`，鼠标移到时间上后 count=0（从 DOM 消失），符合 hidden→visible 的等待逻辑；`[data-mailid]` 共 8 条，与页面「8 mails」一致。
   AI 使用情况：AI 帮助补全了指导书框架中的方法名与参数、整理报告结构和 `make_public.py` 脱敏脚本；**页面选择器不是照抄 AI 给的默认值**，而是由 Notebook 单元 3/7/10 在真实页面上探测、并按课堂实际核对后确定；扫码由本人用手机 QQ 完成，逐单元运行、CSV 条数、批次日志与正文抽查均在课程 Jupyter 内核中实际执行并回读核对；页面截图取自课程可视化环境实拍、输出图由 Notebook 真实运行文本整理，均已脱敏；本次另由 AI 协助定位了 Shadow DOM 正文为空、登录态过期、滚动容器误选三处问题，相关改动均已在本机重跑核对，我在 Notebook 中改定并重跑核对的代码行共有四处：单元 2 把登录判据改为 `page.get_by_text("收件箱", exact=True).or_(page.get_by_text("Inbox", exact=True)).first`（兼容英文 Inbox）；单元 3 把 `EMAIL_CSS` 由 `[class*='email']` 改为 `.cmp-basic-email`，并给 hidden/visible 等待与 `inner_text()` 补 `.first`；单元 7 把 `SCROLL_CSS` 精化为 `div.ui-float-scroll-body:has([data-mailid])`；单元 10 新增 `body_text(css)`，用 `page.evaluate` 递归穿透 `shadowRoot` 读取正文。每处都以单元 3/7/10 的自检命中数和阶段 4「8/8 条正文有可见文字」作为核对依据。

## 最终统一提交检查

- [ ] 四阶段在同一份报告中，已区分必做和选做；未完成项如实说明。
- [ ] 原仓库 `lab03/` 中包含自己补全的 `qqmail_lab03_playwright.ipynb`、三份公开CSV、报告和脱敏截图。
- [ ] 原始邮件和私人附件保留在本地，未上传Cookie、登录态文件、账号密码、`.env`或认证连接地址。
- [ ] Notebook输出已检查，GitHub上的图片和数据能正常打开。
- [ ] 四阶段结束后统一上传实验三，学习通提交原作业仓库链接。

数据和截图的脱敏方法；各CSV之间怎样保持ID及字段对应关系：在 `lab03/` 运行 `python make_public.py`，脚本从 `private_data/` 读三份原始 CSV，把邮件ID按同一张映射表换成 `M001、M002…`（映射表 `private_data/id_map.json` 只留本地），发件人换成 `发件人01…`、邮箱换成 `user01@example.com`、主题中的手机号/长数字/URL/邮箱做星号遮蔽、正文不输出原文只写 `[正文已脱敏，可见字符数=N]`、附件名清空，按原列顺序生成 `data/mail_basic_public.csv`、`mail_pages_public.csv`、`mail_details_public.csv`（编码 utf-8-sig）。因为三份文件共用同一张 ID 映射并按原始列顺序输出，`M00x` 在 4 列、5 列、7 列三份 CSV 中始终指向同一封邮件，字段对应关系不会错位。截图先遮挡账号、邮箱地址、正文原文和可视化连接地址再放入 `images/`。本次实测三份公开 CSV 各 8 行（4/5/7 列），邮件 ID 统一为 `M001—M008`，原始邮箱与原始 `data-mailid` 在三份公开文件中出现次数均为 0，正文只保留「可见字符数」不输出原文。

如使用AI，简述它帮助了什么，以及自己编写、修改、运行和核对了什么：AI 用于补全填空框架、给出选择器候选清单与自动探测代码、整理报告文字与脱敏脚本；本人完成扫码登录；最终选择器由 Notebook 单元 3/7/10 在真实页面自动探测后按课堂实际核对，四阶段在课程 Jupyter 内核中顺序执行，回读核对为 8 条邮件 / 1 批 / 8 条正文；页面截图为可视化环境实拍并脱敏，输出图由真实运行文本整理；报告数字与思考题按运行输出填写；归类而言，「自己编写/修改」指按实测结果改定的上述四处选择器与解析函数，「运行」指单元 1—12 在课程 Jupyter 内核中按顺序执行并保存输出与证据截图，「核对」指单元 3 的命中数、单元 8/9 的 8 条 / 唯一 8 / 重复 0 / 重复采集新增 0、阶段 4 的 8×7 CSV 且 8/8 条正文可见，以及 `make_public.py` 产出的三份公开 CSV 各 8 行（4/5/7 列）且 ID 对应一致。
