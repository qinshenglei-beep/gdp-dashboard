# 2026 中超联赛 Impect 报告 / CSL 2026 Impect reports

数据来源 Impect；数据截止 2026-11-08；报告日期 2026-12-13。
Data: Impect • cut-off 8 Nov 2026 • prepared 13 Dec 2026.

| 文件夹 | 内容 |
|---|---|
| `league/` | 联赛技战术总结报告，中英文 PDF + 可编辑 PPTX（38 页） |
| `por she gua sdt cdr zhe tjt dal yun hen qwc qdh wh lia cq sz` | 16 支球队赛季报告，中英文 PDF + PPTX（26 页）；`lia/` 另含韩文版 |
| `crosscheck/impect_reference.json` | 与懂球帝对比用的 Impect 积分榜、射手榜、助攻榜 |
| `cl1/` | 2026 中甲联赛技战术报告（样本版）/ China League One 2026 league report (sample edition)：中文与英文 PDF + 可编辑 PPTX（40 页）。Impect 目前只有 240 场中的 162 场数据，所有球队数据均为各队样本场均；嘉定样本仅 8 场。生成与审计脚本见 `src/cl1/`（`build_facts.py` → `build_text.py`（同时生成中英文文本）→ `src/report/cl1/report_zh.html` / `report_en.html`；`audit.py` 从原始数据独立重算并与中文 PDF 逐项核对；`audit_en.py` 逐页核对英文 PDF 与中文 PDF 的数字和球队） |
| `src/` | 生成脚本与原始数据，见 `src/README.md` |

口径：助攻 = 进球前的最后一传；红牌含两黄变一红；积分榜已计入联赛扣分（大连第一、成都第二，同积 52 分）；排名按显示数值计算，相同即并列。
