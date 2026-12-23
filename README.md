# 剪片台教育口播 · 开源技能（jianpiantai-edu-skill）

把手机豆包变成 K12 教育口播剪辑台：豆包写教育文案、出封面配图，确认文案后调用剪片台云端接口，生成 1080p 成片链接 + 小红书 / 抖音 / 视频号三平台发布包。

- 适用：K12 学习方法、升学规划、家庭教育、教培老师/机构口播
- 免费额度：每位用户（设备）每周 3 次，每周一 00:00 重置；渲染失败自动退回
- 付费/更多次数：`https://xiansuoleida.top/jpt/pay/`（购买次数码，不强制会员）
- 网页版：`https://xiansuoleida.top/jpt/`

## 目录

```
SKILL.md                        # 技能主说明（豆包读这个）
scripts/jianpiantai_api.py      # 零依赖 Python 3 脚本：quota / render / status
references/education-playbook.md # 教育口播结构、钩子、合规
references/api.md               # 云端接口文档
examples/sample-script.txt      # 示例口播文案
```

## 快速开始

1. 把整个文件夹导入支持 `SKILL.md` 的豆包/智能体环境（或直接让 Agent 读取本目录）。
2. 对豆包说：**「用剪片台教育口播，做一条成都初三数学提分口播」**。
3. 它会先写文案并让你确认；**确认后**才会调用剪片台。
4. 首次调用会自动生成设备 ID，扣本周免费 3 次中的 1 次。
5. 免费次数用完，按提示去 `https://xiansuoleida.top/jpt/pay/` 购买次数码，再在技能里填 `JPT-XXXX-XXXX` 即可继续。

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