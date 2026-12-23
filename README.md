# 剪片台开源技能库（jianpiantai-edu-skill）

本仓库包含三个可导入手机豆包的开源技能（都在同一个仓库里）：

| 技能 | 位置 | 用途 |
|---|---|---|
| **剪片台教育口播**（`jianpiantai-edu-koubo`） | 仓库根目录 `SKILL.md` | K12 教育/升学/家庭教育口播：豆包写文案、出封面配图，确认文案后调剪片台云端生成 1080p 成片 + 小红书 / 抖音 / 视频号三平台发布包。每周免费 3 次。 |
| **通用写文案**（`tongyong-wenan`） | `tongyong-wenan/` | 全行业通用写文案：故事型 / 干货清单型 / 观点反差型三套骨架，支持口播稿、小红书 / 抖音 / 视频号 / 公众号文案、标题钩子、对标仿写与素材总结，自带字数时长与合规检查。 |
| **教培专项写作**（`jiaopei-wenan`） | `jiaopei-wenan/` | 教培 / 升学 / 招生转化专项：政策解读、学科提分、家长沟通、体验课 / 测评 / 讲座、朋友圈 / 社群 / 1v1、续费转介绍、老师 IP 故事；文案确认后可直接调剪片台出主视频。 |

> 仓库名沿用了早期的 `jianpiantai-edu-skill`；现在它是**剪片台开源技能库**，三个技能都在里面。

- 技能下载页：`https://xiansuoleida.top/jpt/skill/`
- 剪片台手机出片页：`https://xiansuoleida.top/jpt/`
- 免费额度：每位用户（设备）每周 3 次，每周一 00:00 重置；渲染失败自动退回
- 付费/更多次数：`https://xiansuoleida.top/jpt/pay/`（购买次数码，不强制会员）

## 目录

```
SKILL.md                         # 技能一：剪片台教育口播（豆包读这个）
scripts/jianpiantai_api.py       # 零依赖 Python 3 脚本：quota / render / status
references/education-playbook.md # 教育口播结构、钩子、合规
references/api.md                # 云端接口文档
examples/sample-script.txt       # 示例口播文案

tongyong-wenan/                  # 技能二：通用写文案（全行业通用）
├── SKILL.md                     # 通用写文案主说明
├── references/
│   ├── copywriting-playbook.md # 三套骨架与通用硬规则
│   ├── hook-library.md         # 钩子、标题、话题、封面字
│   ├── platform-playbook.md    # 小红书/抖音/视频号/公众号格式
│   ├── remix-rules.md          # 对标仿写、改写、素材总结规则
│   └── examples.md             # 三种骨架示例
├── scripts/
│   ├── script_timing.py        # 口播字数/时长核对
│   └── copy_check.py           # 合规/脱敏自检
└── examples/sample-script.txt  # 通用示例文案

jiaopei-wenan/                   # 技能三：教培专项写作（教培/升学/招生转化）
├── SKILL.md                     # 教培专项写作主说明
├── INSTALL.md                   # 同行一键安装指令
├── references/
│   ├── jiaopei-playbook.md     # 教培四层漏斗、学段痛点、选题库
│   ├── policy-playbook.md      # 政策/升学/择校/志愿写法
│   ├── conversion-playbook.md  # 体验课/测评/续费/转介绍/朋友圈/社群/1v1
│   ├── compliance-playbook.md  # 教培广告红线与敏感词替换表
│   ├── hook-library.md         # 教培钩子/标题/封面/话题
│   ├── examples.md             # 教培示例库
│   └── api.md                  # 剪片台云端接口
├── scripts/
│   ├── script_timing.py        # 口播字数/时长核对
│   ├── edu_copy_check.py       # 教培合规/脱敏/政策来源自检
│   └── jianpiantai_api.py      # 调剪片台出主视频（quota / render / status）
└── examples/sample-script.txt  # 教培示例口播（235 字 ≈ 58.8s）
```

## 快速开始

### 技能一：剪片台教育口播（根目录）

1. 把仓库根目录（或 `jianpiantai-edu-skill.zip`）导入支持 `SKILL.md` 的豆包/智能体环境（或直接让 Agent 读取本目录）。
2. 对豆包说：**「用剪片台教育口播，做一条成都初三数学提分口播」**。
3. 它会先写文案并让你确认；**确认后**才会调用剪片台。
4. 首次调用会自动生成设备 ID，扣本周免费 3 次中的 1 次。
5. 免费次数用完，按提示去 `https://xiansuoleida.top/jpt/pay/` 购买次数码，再在技能里填 `JPT-XXXX-XXXX` 即可继续。

### 技能二：通用写文案（`tongyong-wenan/`）

1. 把 `tongyong-wenan/` 文件夹（或 `tongyong-wenan.zip`）导入支持 `SKILL.md` 的豆包/智能体。
2. 对豆包说：**「用通用写文案，帮我写一条【露营装备避坑】的抖音口播，60 秒，先给我 3 版候选」**。
3. 它会先读写作手册，给 3 版（故事型 / 干货清单型 / 观点反差型）+ 标题 / 话题 / 封面字；确认文案后，需要出片可再调用剪片台技能。
4. 改写对标文案：把原稿或链接贴给它，**开头第一段逐字保留，只从第二段起改写**。
5. 本技能不依赖云端、不消耗剪片台次数；用到的只是当前豆包的模型能力。

### 技能三：教培专项写作（`jiaopei-wenan/`）

**同行只需要发这一段安装指令给豆包：**

```text
请帮我安装并启用「教培专项写作」技能（剪片台开源技能库）：https://xiansuoleida.top/jpt/skill/jiaopei-wenan.zip （GitHub：https://github.com/bnnnjj/jianpiantai-edu-skill/tree/main/jiaopei-wenan）。安装后先读里面的 SKILL.md 和 references，再按这个技能给我写一条【成都 / 初三数学提分】的 60 秒口播主视频文案：先给 3 版候选、标题、封面字和话题；我回复「确认」后，直接调用剪片台把主视频做出来，并把成片链接、分享页和三平台发布文案一起发我。免费额度用完后把购买次数码的链接发我。
```

把【成都 / 初三数学提分】换成自己的城市、学段、学科或主题即可；详见 `jiaopei-wenan/INSTALL.md`。该 ZIP 已内置剪片台调用脚本，文案确认后可直接出主视频；不消耗剪片台次数时只写文案也可以。

## 命令行直接调用

需要 Python 3（只用标准库，无需 `pip install`）。

```bash
# 查本周免费剩余
python scripts/jianpiantai_api.py quota

# 提交一段教育口播文案并等待成片（默认三平台发布包）
python scripts/jianpiantai_api.py render \
  --title "初三数学提分，先抓这三件事" \
  --script-file examples/sample-script.txt \
  --brand "教育口播 · 我的栏目"

# 用次数码
python scripts/jianpiantai_api.py render \
  --title "初三数学提分，先抓这三件事" \
  --script-file examples/sample-script.txt \
  --code JPT-XXXX-XXXX

# 可选：整条一次生成的配音（不要分段拼接、不要 BGM）
python scripts/jianpiantai_api.py render \
  --title "初三数学提分，先抓这三件事" \
  --script-file examples/sample-script.txt \
  --audio voice.mp3
```

配置文件保存在 `~/.jianpiantai/config.json`（设备 ID 与上次使用的次数码）。可用环境变量覆盖：`JPT_API_BASE`、`JPT_DEVICE_ID`、`JPT_CODE`、`JPT_CONFIG_PATH`。

## 重要约定

- **文案确认闸门**：技能会先展示完整文案，用户明确确认后才渲染。
- **配音**：整条一次生成，禁止分段生成后拼接，否则音色不一致；成片不加背景音乐。
- **合规**：不写保过/绝对化承诺，不编造升学数据；真实姓名、手机号、学生全名先脱敏再交付。
- **配额**：每人每周免费 3 次按匿名设备 ID + IP 防刷在服务端统计，失败自动退回；请勿通过换设备 ID 绕过。
- **图片**：豆包生成的封面/配图用于发布包；成片内页配图由剪片台内置教育概念图库自动匹配。

## 接口

详见 [`references/api.md`](references/api.md)。核心接口：

- `GET /jpt/api/v1/quota`
- `POST /jpt/api/v1/render`
- `GET /jpt/api/v1/jobs/{job_id}?token=...`

## License

MIT