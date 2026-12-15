# 生成脚本与原始数据 / Build scripts and source data

目录结构与生成时一致：HTML 模板用相对路径引用 `../tpl.css`、`../../league/` 等，请勿单独移动子目录。

## 目录

| 路径 | 内容 |
|---|---|
| `league/raw/` | 从 Impect 拉取的联赛原始数据（iteration 1915，240 场）：L0 名称、L1/L2 球队汇总、L3 比赛进程、L4/L5 球员、L6 比赛列表、L7 球员角色画像、L8 球队 ISR / 对手水平 / 接球区域、L9 各队射门 xG / 射正后 xG / 进球、L10 点球事件、L11 全精度重读（L1/L2/L4/L5 与风格值原先以 2–4 位小数保存，L11 用同一代码不取整重读，供一次性四舍五入）（L7–L11 为自定义分析）|
| `league/pulls/` | 在 Impect 分析沙箱中运行的拉取代码（L1、L2、L4、L5、L7、L8、L11），本地不能直接运行，输出即 `raw/` 下同名 JSON |
| `league/build_facts.py` | 读取原始数据，做 1130 项一致性校验（含 L11 全精度值与原存储值相差不超过半个存储单位），生成 `data_league.js` / `facts.json` |
| `league/build_text.py` | 由 `facts.json` 生成中英文文字（`text_en.js` / `text_zh.js`）和排名表（`data_rk.js`），含并列与"最高/最多"断言 |
| `league/build_text_ko.py` | 由 `text_zh.js` 和 `ko_strings.json`（逐条韩文译文）生成韩文版文字 `text_ko.js`；每条韩文的数字必须与对应中文完全一致（球员拉丁拼写、标记同样核对），有缺失、过期或不一致即中止。模板中的韩文标签见 `league_tpl.js` 的 `KO_TPL` |
| `league/audit.py` | 独立审计：不调用上述生成代码，直接由 `raw/` 原始数据重新计算全部 38 页（中英文）的数字、排名、并列与文字中的数值断言，并与渲染出的 PDF 文本逐项比对；退出码非 0 表示有不一致 |
| `league/league_tpl.js` | 联赛报告渲染模板（页面上的数字全部来自数据，无手工录入） |
| `report/` | 共用模板 `tpl.js`、`tpl.css`、`labels.js`、`logo.js`，渲染 `render_kw.js`，PPTX 生成 `make_pptx_edit.js`，联赛积分与球队数据 `data_team.js` |
| `report/<球队>/` | 16 支球队报告的数据（`team.js`、`data_events.js`、`data_players.js`）与文字（`text_*.js`）；`lia/` 含韩文 |
| `report/league/` | 联赛报告 HTML 入口 |
| `tjt_work/` | 各队及联赛的 Impect 拉取脚本与其输出（`*.json`）：最后一传助攻 `lg_fp.json`、红牌事件 `lg_reds.json`、12-13 重拉快照 `lg_snap_1213.json` 等；`gen_*.py` 由拉取结果生成球队数据文件；`qwc_call_*.txt` 为当时的命令记录 |

注意：`tjt_work/` 中使用 `load(...)` 的脚本（如 `h1.py`、`wh1.py`、`qwc_call_2323.txt`）是在 Impect 分析沙箱里运行的拉取代码，本地不能直接运行；它们的输出已保存为同目录下的 JSON 文件。

## 重新生成

需要 Python 3、Node.js、Chromium/Playwright、poppler（pdfinfo）。

```bash
cd league && python3 build_facts.py && python3 build_text.py   # 应输出 checks 1130 failed 0
cd league && python3 build_text_ko.py   # 韩文版；应输出 failed 0
cd ../report && npm ci                                          # 安装 pptxgenjs
HTML=league/report_zh.html node render_kw.js "$PWD/league/out_zh.pdf" "." "/tmp/shot_"
node make_pptx_edit.js league/report_zh.html league/out_zh.pptx "2026 中超联赛 Impect 技战术报告" "Microsoft YaHei"
```

独立审计（PDF 生成后运行，应输出 `0 failed`）：

```bash
cd league && python3 audit.py ../report/league/out_en.pdf ../report/league/out_zh.pdf
```

`render_kw.js` 会输出页数、`overflow`（超出页面）和 `CLIP`（卡片内被裁切），两者都应为空。16 支球队的批量重建见 `report/rebuild_all.sh`。
