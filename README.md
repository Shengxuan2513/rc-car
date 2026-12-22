# Formula X · 四驱轻越野遥控车

**当前阶段：拆前试跑完成，当前 P0 测量和安全验收未通过。** 首车选用二手美嘉欣 MJX 16207 无刷四驱整车，议价 ¥250 包邮。以柏油和平整砖路的目视驾驶为主，首版保留原底盘、传动、悬挂和转向。

- [AI 协作与阅读入口](AGENTS.md)
- [ADR-0006：16207 首车与改装顺序](docs/adr/0006-mjx-16207-first-car.md)
- [采购记录与收货验收](docs/purchases.md)

## 最新研究

[16207 技术档案](docs/16207-research/README.md) · [安全验收](docs/16207-research/safety.md) · [证据索引](docs/16207-research/references.md) · [独立审阅提示词](docs/16207-research/review-prompt.md)

## 三方审查后的决定

[三份报告原文与逐项处置](docs/reviews/60ec9e6/README.md) · [ADR-0008](docs/adr/0008-link-gates.md) · [实验卡](docs/reviews/60ec9e6/experiments.md)

**P0 首先测原厂失联、带油门重连和 Xbox 恒按报告。** 原厂无线作为基准；ELRS/CRSF 优先评估，不是采购决定。仅 Xbox 驾驶，保留车和动力。S3 初期只记录，不串入驾驶。未放行改装后带动力试验。

## 实施主线与并行开发

P0 失效验证 → P1 Xbox 驾驶 → **P2 车载采集与稳向** → P3 车辆动力学 → P4 障碍感知 → P5 高级辅助研究。

图传、遥测、手机仪表盘并行开发，均不是驾驶或稳向的前置条件。P2 先只读、离线和只算不输出，通过旁路与故障测试后才评估限幅转向，不接管油门。

[实施顺序与验收](docs/16207-upgrade-roadmap.md) · [上一版决策](docs/adr/0007-xbox-safety.md)

## 历史方案

[ADR-0001](docs/adr/0001-controller-link.md) 的手柄直连思路及 [ADR-0004](docs/adr/0004-control-state-machine.md) 的安全逻辑仍可参考。[ADR-0002](docs/adr/0002-autonomy-budget.md)、[ADR-0003](docs/adr/0003-elrs-openipc.md) 与 [ADR-0005](docs/adr/0005-formula-x-b1.md) 保留供追溯。旧四电机差速方案、HSP 94107／伟力 104002 母车及 B1 自研底板暂不作为首车采购或加工依据。
