---
name: iching-64-structure
description: Deterministically calculate and validate I Ching (Yijing) 64 hexagram structures, including 六十四卦、先天方圆图、错综互变、文王卦序、十二消息卦、京房八宫、世应、二进制编码、六维超立方体. Use when analyzing, converting, checking, teaching, or generating data-driven visualizations of hexagrams. Not a divination or prediction engine.
license: MIT
compatibility: Python 3.9+ standard library; UTF-8 terminal recommended. No network access or external Python packages required for calculations and SVG export.
metadata:
  version: "0.1.2-candidate"
  status: "CANDIDATE_NOT_INSTALLED"
  provenance: "jianxinss/iching-64-motion; adapted independently in Python"
---

# 六十四卦数学结构基础 Skill

## 使用边界

本技能只负责可复现的符号计算、传统结构表、关系检验与图形数据输出。不负责占断、预测准确率、交易决策、起卦随机数生成、纳甲装卦全流程或对古籍真伪作结论。不得将本候选包视为任一项目的 FORMAL CURRENT，也不得自行安装、修改正式工程、替换项目编码或扩大任务范围。

## 调用程序

1. 先确定用户请求的输入命名空间及爻序；不确定时询问或明确标记歧义。以 `references/DEFINITIONS.md` 为本包内部计算合同。
2. 使用本目录下 `scripts/iching.py` 计算，不依赖 LLM 心算；从技能根目录运行下列命令（Windows 可用 `py -3` 代替 `python`）。
3. 检查退出码。非零表示失败；不得用猜测填补。读取 JSON 的 `result`，输出必要字段、输入及口径，保留计算版本。
4. 输出图形时用 `scripts/render_svg.py`，输出动画事件时用 `scripts/animation_plan.py`。静态 SVG 与事件计划不是成片。SVG 默认不覆盖同名文件，明确授权后才使用 `--overwrite`；无中文字体时使用 `--ascii`。Q6 SVG 采用精确邻接矩阵和独立六邻卦图。可选 Three.js 模块详见 `viewer/README.md`，不属于 Python 核心依赖。
5. 对正式工程交付、跨编码转换或批量计算，先运行 `python -m unittest discover -s tests -v`，并遵从目标工程的实际 CURRENT/STATUS、数据合同和审计流程。

## 输入规范

- 初爻在数组最前、上爻最后；阴=0，阳=1；初爻为二进制最高位。`b:100010` 为屯。
- 卦名如 `屯`，部分常见繁体别名支持；`kw:3` 为文王第3卦；`v:34` 为整数编码；`u:䷂` 为 Unicode 卦符。
- 裸数字字符串拒绝：避免文王编号与编码混淆。所有变爻位置为 1..6，自下而上且不重复。
- 输入六七八九时必须是完整六爻、自下而上：6 老阴、7 少阳、8 少阴、9 老阳。仅 6、9 变。空变爻列表表示不变。

## 命令速查

```sh
python scripts/iching.py inspect 屯
python scripts/iching.py change kw:3 --lines 1 4
python scripts/iching.py compare 乾 坤
python scripts/iching.py cast 6 7 8 9 7 8
python scripts/iching.py orbit 既济
python scripts/iching.py neighbors 乾
python scripts/iching.py generate
python scripts/iching.py layouts
python scripts/iching.py pairs
python scripts/iching.py sequence king-wen
python scripts/iching.py sequence xiantian
python scripts/iching.py messages
python scripts/iching.py palaces --palace 乾
python scripts/iching.py palaces
python scripts/iching.py graph
python scripts/iching.py catalog
python scripts/render_svg.py square --output square.svg
python scripts/render_svg.py hypercube --focus 屯 --output graph.svg
python scripts/animation_plan.py
```

SVG mode: `generation`, `square`, `circle`, `pairs`, `orbit`, `hypercube`, `sequence`, `messages`, `palaces`.

## 关键口径

- 文王全序使用传统映射表，不是由数学公理唯一推出；先天序采用数值 63 至 0。
- 错、综、互、变的定义详见 `references/DEFINITIONS.md`。不要混淆同时为错和综的配对；不要把多爻变化当作一条超立方体边。
- 十二消息的月份及中气为传统对应，不提供历法转换。
- 八宫世应及五行仅宫属结构，不包含完整纳甲、六亲、六神或预测规则。
- 方圆图使用原项目坐标约定，不宣称覆盖所有历史版本。
- 如需《序卦传》完整原文或历史出处，先取得并校核指定版本；本包未收录全文。

## 资料入口

- `references/DEFINITIONS.md`：数学公式、传统规则边界及样例。
- `SOURCE_MANIFEST.md`：上游路径、许可及未核验项。
- `assets/catalog.json`：生成的64卦机器可读目录。
- `assets/animation-plan.json`：七章动画事件数据；可供下游 Remotion 或其他 renderer 消费。
- `tests/`：回归测试；`TEST_REPORT.md`：本次实际执行结果。

- `assets/graph.json`：Python 生成的64顶点、192无向边。
- `viewer/`：可选 Three.js 交互投影及精确邻卦清单；真实 WebGL 验收需在目标环境完成。
