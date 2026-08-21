# SofaPilot 中文说明

**搬家之前，先把转弯路线算出来。**

![SofaPilot 求解 L 形走廊](examples/l-turn.report.svg)

SofaPilot 是一个本地命令行工具：给出房间边界、矩形墙体、家具尺寸、净空和起终姿态，它会在 `(x, y, 角度)` 配置空间中搜索一条经过碰撞检查的搬运路线，并导出 JSON、SVG 和无需联网的单文件 HTML 报告。

它不是“只比较门宽”的计算器，也不是界面空壳。核心功能包括确定性 A*、旋转矩形的分离轴碰撞检测，以及对相邻姿态之间的运动采样，避免一步跨过薄墙。

## 快速体验

安装 [uv](https://docs.astral.sh/uv/) 后运行：

```console
git clone https://github.com/KanadeK/sofapilot.git
cd sofapilot
uv sync --locked
uv run sofapilot demo artifacts
```

打开 `artifacts/l-turn.report.html` 即可查看 L 形走廊的完整路线。三个内置实例分别覆盖直门可行、转角可行和狭窄转角无路。

## 求解自己的数据

```console
uv run sofapilot validate my-room.json
uv run sofapilot solve my-room.json --json route.json --svg route.svg --html route.html
```

- 退出码 `0`：输入有效或找到路线。
- 退出码 `1`：在当前空间/角度精度下没有找到路线。
- 退出码 `2`：输入错误、搜索上限耗尽或文件操作失败。

`no_path` 不是现实世界的绝对“不可能”。减小 `xy_step` 或 `angle_step_degrees` 可能找到粗网格漏掉的路线，但会增加搜索量。报告始终保存精度和搜索指标，避免把技术结果冒充物理验收。

## v0.1 边界

当前只处理二维、刚性矩形家具、矩形世界和轴对齐矩形障碍物。它不处理家具倾斜、楼梯、层高、软体变形、搬运人员、曲墙或任意多边形。实际搬运仍需精确测量和安全判断。

完整资料：

- [输入格式](docs/input-format.md)
- [架构说明](docs/architecture.md)
- [失败修复流程](docs/troubleshooting.md)
- [安全边界](SECURITY.md)
- [研究与去重依据](docs/research/gap-analysis.md)

## 验收

```console
uv run python scripts/check.py
```

该命令依次检查锁文件、格式、静态规则、严格类型、分支覆盖率、三类实例、wheel/sdist 构建、全新环境安装、入口命令和安装后真实求解。任何步骤失败都会立即停止并显示原始错误；对应修复命令见[故障排查文档](docs/troubleshooting.md)。

项目采用 MIT 许可证。英文主页见 [README.md](README.md)。

