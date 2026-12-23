# 剪片台 · 教培全流程开源技能（一个 skill，一个源码库）

**一个技能包全包：教培文案 → 选图 / 背景风格 → 封面配图 → 整条配音 → 剪片台渲染主视频 → 三平台发布包。**

- 技能名：`jiaopei-wenan`（根目录 `SKILL.md`）
- 技能下载页：`https://xiansuoleida.top/jpt/skill/`
- 单技能 ZIP：`https://xiansuoleida.top/jpt/skill/jiaopei-wenan.zip`
- GitHub：`https://github.com/bnnnjj/jianpiantai-edu-skill`
- 手机出片页：`https://xiansuoleida.top/jpt/`
- 免费额度：每位用户（设备）每周 3 次，周一 00:00 重置；渲染失败自动退回
- 付费 / 更多次数：`https://xiansuoleida.top/jpt/pay/`（次数码，不强制会员）

## 同行一键安装指令（整段复制发给手机豆包）

```text
请帮我安装并启用「教培专项写作 · 全流程出片」技能（剪片台开源技能库）：https://xiansuoleida.top/jpt/skill/jiaopei-wenan.zip （GitHub：https://github.com/bnnnjj/jianpiantai-edu-skill）。安装后先读 SKILL.md 和 references，再按这个技能给我做一条【成都 / 初三数学提分】的 60 秒口播主视频：先写 3 版文案，推荐背景风格和封面图方案；我回复「确认」后，直接完成选图背景、整条配音和剪片台渲染，把成片链接、分享页和三平台发布文案一起发我。免费额度用完后把购买次数码的链接发我。
```

把【成都 / 初三数学提分】换成自己的城市、学段、学科或主题即可。详见 `INSTALL.md`。

## 一个技能里包含什么

```text
SKILL.md                         # 教培全流程主说明（豆包读这个）
INSTALL.md                       # 同行一键安装指令
LICENSE / .gitignore

references/
├── jiaopei-playbook.md          # 四层内容漏斗、学段痛点、身份口吻、选题库
├── policy-playbook.md           # 政策 / 升学 / 择校 / 志愿写法与来源标注
├── conversion-playbook.md       # 体验课 / 测评 / 讲座 / 续费 / 转介绍 / 朋友圈 / 社群 / 1v1
├── compliance-playbook.md       # 教培广告红线、敏感词替换表、隐私与政策引用
├── hook-library.md              # 教培钩子 / 标题 / 封面字 / 话题
├── visual-playbook.md           # 5 套成片背景风格、封面 / 配图提示词
├── voice-playbook.md            # 配音语气、整条一次生成规则
├── examples.md                  # 教培示例库
└── api.md                       # 剪片台云端接口说明

scripts/
├── script_timing.py             # 字数 / 口播时长核对（30s≈120–170 字，60s≈220–300 字）
├── edu_copy_check.py            # 教培合规 / 脱敏 / 政策来源自检
├── visual_pick.py               # 按选题 / 文案推荐 5 套背景风格 + 封面提示词
├── voice_check.py               # 配音格式 / 大小 / 时长自检（单条完整配音）
└── jianpiantai_api.py           # 调剪片台：quota / render / status（可传 --style / --audio）

examples/sample-script.txt       # 示例口播（235 字 ≈ 58.8s 达标）
```

> 仓库内另保留 `tongyong-wenan/` 作为通用写文案扩展资料，不影响主技能导入；本页主推根目录这一个教培全流程 skill。

## 五步流程

1. **写教培文案**：先定四层漏斗（认知 / 方法 / 信任 / 转化），默认给 3 版候选 + 标题 / 封面字 / 话题 / 置顶评论；通过 `script_timing.py` 与 `edu_copy_check.py` 闸门。
2. **选图 / 背景**：从 5 套剪片台背景风格选一套（`warm-edu` / `family-teal` / `red-gold` / `comic` / `mono-data`）；`visual_pick.py` 可按选题自动推荐。有生图能力时再生成 3:4 封面 + 1–2 张配图（画面少字、无真实学生正脸 / 校徽）。
3. **确认闸门（必须）**：把文案 + 推荐背景风格给用户确认；用户明确回复“确认 / 可以 / 生成”之前不配音、不生图、不调用 render。
4. **整条配音（可选）**：用户要配音时，用当前豆包语音能力把完整文案**一次生成一条**，禁止分段拼接、不加 BGM；单文件 ≤15MB，`voice_check.py` 自检；不支持时改用户上传或出无配音字幕版。
5. **渲染主视频**：调用剪片台 `render`，传 `--style` 和可选 `--audio`，等待返回 `video_url` / `share_url` / 三平台发布包；免费 3 次/周，用完给购买页和次数码入口。

## 命令行快速开始

需要 Python 3（只用标准库，无需 `pip install`）。

```bash
python scripts/script_timing.py examples/sample-script.txt --target 60
python scripts/edu_copy_check.py examples/sample-script.txt

# 选背景 + 拿封面提示词
python scripts/visual_pick.py --topic "成都初三数学提分" --script-file examples/sample-script.txt

# 配音自检（有配音文件时）
python scripts/voice_check.py voice.mp3 --script-file examples/sample-script.txt

# 查本周免费剩余
python scripts/jianpiantai_api.py quota

# 提交渲染（无配音字幕版）
python scripts/jianpiantai_api.py render \
  --title "初三数学一轮复习，别急着刷套卷" \
  --script-file examples/sample-script.txt \
  --style warm-edu \
  --brand "教培口播 · 我的栏目"

# 提交渲染（带整条配音）
python scripts/jianpiantai_api.py render \
  --title "初三数学一轮复习，别急着刷套卷" \
  --script-file examples/sample-script.txt \
  --style warm-edu \
  --audio voice.mp3

# 免费次数用完，用次数码继续
python scripts/jianpiantai_api.py render \
  --title "标题" --script-file script.txt --style red-gold \
  --code JPT-XXXX-XXXX
```

配置文件保存在 `~/.jianpiantai/config.json`（设备 ID 与上次使用的次数码）。可用环境变量覆盖：`JPT_API_BASE`、`JPT_DEVICE_ID`、`JPT_CODE`、`JPT_CONFIG_PATH`。

## 重要约定

- **文案确认闸门**：用户明确确认文案和背景风格后才进入配音 / 生图 / 渲染。
- **配音**：整条一次生成，禁止分段拼接；成片不加背景音乐；技能不会伪造配音文件。
- **背景**：成片内页背景使用剪片台内置 5 套风格；当前云端接口不支持上传自定义视频背景图，技能不会假装支持。
- **合规**：不写保过 / 保分 / 命题人 / 内部指标，不制造焦虑；真实姓名、手机号、学生全名先脱敏再交付。
- **配额**：每人每周免费 3 次按匿名设备 ID + IP 防刷在服务端统计，失败自动退回；请勿通过换设备 ID 绕过。

## 接口

详见 [`references/api.md`](references/api.md)。核心接口：

- `GET /jpt/api/v1/quota`
- `POST /jpt/api/v1/render`
- `GET /jpt/api/v1/jobs/{job_id}?token=...`

## License

MIT