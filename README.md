# 学习通刷课 · DeepSeek 版

在 [Samueli924/chaoxing](https://github.com/Samueli924/chaoxing) 的基础上改造的学习通自动化脚本：**用 DeepSeek 答题**，并修掉了上游几个会让任务点"假完成"、让答案被丢弃的问题。

原项目是 GPLv3，本仓库沿用 GPLv3，见 LICENSE。

---

## 相对上游改了什么

### 1. 微课(microCourse)任务点原生支持

上游的解码器只认 `video / document / workid / read / live`，遇到 `microCourse` 直接打一行 `Unknown card type` 丢掉，整章任务点变 0，接着走"空页面"兜底把章节标成已完成——**实际一个页面都没看**。

- `api/decode.py` 新增 `_process_microcourse_task()` 与 `microcourse` 分派
- `api/base.py` 新增 `study_microcourse()`：上报 `/ananas/job/microCourse`（返回是 JSONP 风格，需抠出 JSON）

### 2. 视频 isPassed 不再盲信

学通新版章节页对**只播了 49%** 的视频也会回 `isPassed: true`，上游据此跳过，视频永远刷不掉。

- 新增 `_task_really_finished()`：视频按 `playTime / attDuration >= 90%` 判定，其他类型才看 `isPassed`

### 3. 任务点扫描范围 7 → 10 并去重

上游 `num` 只扫 0-6，8 个任务点的章节会漏掉最后一个；中间几个 num 还会重复吐同一附件。

- `num` 扫 0-9，按 `(type, jobid)` 去重，整页没有 `mArg` 才收工

### 4. 答题匹配逻辑重写

上游先用"字符是否依次出现"（子序列）匹配，答案 `2` 会命中选项 `2.5`，这类题必错；相似度阈值 0.8 又过严，正确但表述略不同的答案被判"未匹配"后**随机选**。

现在的顺序：**选项字母直取 → 归一化后完全相等 → 相似度(0.62) → 子序列兜底**。

### 5. 批改结果反向学习

学通每次提交都会给出每道题的**正确答案**，上游只打印一条日志就丢掉。现在把它写进 `cache.json`，同题下次直接复用正解；配合 `work_redo_enabled`，第一轮交卷 → 学到正解 → 第二轮基本满分。

### 6. DeepSeek 适配

- 模型 id 是 `deepseek-flash`（即 DeepSeek-V4.1-Flash）；脚本只在模型名命中判定时才发 `thinking: disabled`，否则默认思考模式下 `content` 为空、解析失败、一题都答不出
- 判定已放宽到同时认 `deepseek-v4*` 与 `deepseek-flash`

### 7. 配置健壮性

- `-c` 指向的配置文件不存在 / 缺 `[tiku]` 段 → 直接报错退出，不再静默禁用题库（上游会一声不响地跳过所有答题）
- `ask_account = true`：每次启动询问手机号密码，方便换号
- `hide_password`：密码回显开关

---

## 快速开始

```bash
git clone https://github.com/<你的用户名>/chaoxing-deepseek
cd chaoxing-deepseek

# 1. 装依赖（Windows 双击 安装依赖.bat 亦可）
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 2. 建配置
copy 学习通刷课.ini.example 学习通刷课.ini
```

然后编辑 `学习通刷课.ini`，**只需要填这三项**：

```ini
endpoint=https://api.deepseek.com/v1
key=sk-你的DeepSeek密钥
model=deepseek-flash
```

```bash
# 3. 自检 key 与答题链路
python check_answer.py

# 4. 开跑
python main.py -c 学习通刷课.ini
# Windows 直接双击 启动刷课.bat
```

---

## 目录说明

| 文件 | 作用 |
|---|---|
| `main.py` | 主程序（CLI） |
| `app.py` | Web 界面入口 |
| `api/decode.py` | 章节/任务点/题目解析（本仓库改动最大） |
| `api/base.py` | 学通接口封装（视频、微课、测验、批改学习） |
| `api/answer.py` | 题库与 AI 适配 |
| `check_answer.py` | 自检：验证 key 与答题链路 |
| `只刷微课.py` | 只刷微课任务点、不碰测验（安全清理用） |
| `基准测试_答题匹配.py` | 10 道 C 语言题，评估模型 + 匹配逻辑准确率 |

---

## 已知情况

- **示例配置默认 `submit=false`**：只答题、不提交（答案会存下来供你检查）。要自动提交改成 `submit=true`，并留意 `cover_rate`（覆盖率阈值）。

- **图片题不处理**：`api/answer.py` 没有 vision 分支，题干带图的题在脚本眼里是空题面。deepseek-flash 本身支持图片输入，接上需要改提示词组装逻辑。
- **微课/视频是按"时长/倍速"真实消耗时间的**，`speed` 最大 2；`jobs` 决定章节并发。
- **章节检测默认 `work_max_retries = 1`**（提交→学正解→重交一次）。只允许作答一次的课程请把 `work_redo_enabled` 改成 `false`。

---

## 免责

仅供个人学习与技术研究，请遵守所在学校与平台的规定。使用产生的任何后果由使用者自行承担。
