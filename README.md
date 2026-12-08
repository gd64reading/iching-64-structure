# iching-64-structure · V0.1.2 Candidate

独立 Agent Skill：六十四卦的数学计算、传统结构与可视化数据。解压后完整保留 `iching-64-structure/` 目录；阅读 `SKILL.md`，不要只复制入口文件。运行依赖 Python 3.9+ 标准库。未安装到任何 Agent 或项目；应由相应环境配置及独立审计后再采用。

```sh
cd iching-64-structure
python -m unittest discover -s tests -v
python scripts/iching.py inspect 屯
python scripts/render_svg.py circle --output circle.svg
```

Windows 上 `py -3` 可替代 `python`。脚本输出 UTF-8 JSON，输入使用明确命名空间。SVG 可用浏览器打开；`assets/` 含已生成示例。未打包原项目视频、字体或 Remotion 工程；本包事件时间表可作为后续动画渲染输入。

状态：`CANDIDATE_NOT_INSTALLED / NOT_FORMAL_CURRENT`。详见 `SOURCE_MANIFEST.md`、`TEST_REPORT.md`。

## Optional Three.js viewer

See [viewer/README.md](viewer/README.md). Run `npm --prefix viewer install`, then `python -m http.server 8000 --bind 127.0.0.1` from the root and open `http://127.0.0.1:8000/viewer/`. Python core stays offline and dependency-free. SVG `hypercube` now gives an exact matrix and a separate six-neighbor star; use `--focus 屯`. Export with `--ascii` when CJK fonts are missing; existing files are protected unless `--overwrite` is explicitly supplied.

Candidate remediation, not an independent audit PASS or installed version. Historical upstream commit used at original development remains unverified; see source manifest.
