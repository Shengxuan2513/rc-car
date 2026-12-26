# Embodied Car · MJX 16207 四驱遥控车

用 Xbox 手柄驾驶一辆保留原厂底盘、传动、悬挂和转向的无刷四驱车，再逐步验证车载采集与转向辅助。主要场景是柏油和平整砖路上的目视驾驶。本仓库记录设计、证据和离线实验，**不是可直接刷写的固件**。

> **当前：P0 未通过。** 拆枪控前试跑正常，枪控已开壳，车端未拆。改装后带动力试验尚未放行。原厂无线是比较基准，ELRS/CRSF 优先评估，均未定型。

## 按任务查文档

| 想知道什么 | 先读 | 再查 |
| --- | --- | --- |
| 下一步做什么 | [阶段与退出条件](docs/16207-upgrade-roadmap.md) | [E1–E6 实验卡](docs/reviews/60ec9e6/experiments.md) |
| 为什么还没选链路 | [ADR-0008：撤驱和重连](docs/adr/0008-link-gates.md) | [故障与安全验收](docs/16207-research/safety.md) |
| 哪些硬件已有、哪些还要测 | [硬件清单](docs/hardware.md) · [首车依据](docs/adr/0006-mjx-16207-first-car.md) | [原厂板识别](docs/16207-t3b-r30-hardware.md) · [测量空表](docs/16207-oem-tx-measurements.csv) |
| 如何追溯结论 | [研究档案](docs/16207-research/README.md) · [引用索引](docs/16207-research/references.md) | [评审处置](docs/reviews/60ec9e6/README.md) · [历史决策](docs/adr/) |
| 如何交给 AI 接续 | [阅读顺序与术语](AGENTS.md) | [独立评审任务](docs/16207-research/review-prompt.md) |

## 下一轮验证

先核对板号、接口和供电，物理隔离牵引电机。E1 记录原厂失联输出，E2 检查非中位重连是否自动恢复；并行 E3 区分 Xbox 合法恒按和旧报告重复。再做 E4 电调语义与 E5 接口故障验证。保留波形和异常记录，无法确认的结果标为未知。

后续顺序：P1 仅 Xbox 驾驶 → P2 车载采集与稳向 → P3 车辆动力学 → P4 障碍感知 → P5 高级辅助研究。S3 初期只记录，不接管油门。图传、遥测和手机仪表盘并行开发，不是驾驶前提。

## 离线阅读与复核

在仓库根目录使用 Python 3.10+，只需标准库：

```sh
python tools/docs.py          # 校验本地链接、文档状态及替代关系
python tools/docs.py --json   # 输出按路径排序的 UTF-8 文档索引
python docs/reviews/60ec9e6/recompute.py
```

[滤波演示](docs/16207-research/compare.py)使用合成数据，复现方法见 [AGENTS.md](AGENTS.md)。离线检查通过不代表实车验收通过。
