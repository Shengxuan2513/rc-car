# Formula X · 四驱轻越野遥控车

**当前阶段：拆前试跑完成，当前 P0 测量和安全验收未通过。** 首车选用二手美嘉欣 MJX 16207 无刷四驱整车，议价 ¥250 包邮。以柏油和平整砖路的目视驾驶为主，首版保留原底盘、传动、悬挂和转向。

- [ADR-0006：16207 首车与改装顺序](docs/adr/0006-mjx-16207-first-car.md)
- [采购记录与收货验收](docs/purchases.md)

## 最新研究

[16207 技术档案](docs/16207-research/README.md) · [安全验收](docs/16207-research/safety.md) · [证据索引](docs/16207-research/references.md) · [独立审阅提示词](docs/16207-research/review-prompt.md)

[ADR-0007](docs/adr/0007-xbox-safety.md)：仅 Xbox 驾驶，保留原厂无线；先证明异常时可撤销驱动。以下 V 编号是功能版本，执行顺序按路线图 P0–P6。

## 实施顺序

1. **V0**：拆枪控前原车试跑正常（车主确认），车端未拆。
2. **V1**：Xbox → 手持 ESP32 → 模拟输入 → 原厂枪控 → 原厂接收机。先测电位器，再验证失联保护。
3. **后续**：V2 独立图传，V3 车载遥测，V4 稳向，V5 测距与融合。

改装方向、验收条件和暂缓采购项见 [16207 改装路线图](docs/16207-upgrade-roadmap.md)。

## 历史方案

[ADR-0001](docs/adr/0001-controller-link.md) 的手柄直连思路及 [ADR-0004](docs/adr/0004-control-state-machine.md) 的安全逻辑仍可参考。[ADR-0002](docs/adr/0002-autonomy-budget.md)、[ADR-0003](docs/adr/0003-elrs-openipc.md) 与 [ADR-0005](docs/adr/0005-formula-x-b1.md) 保留供追溯。旧四电机差速方案、HSP 94107／伟力 104002 母车及 B1 自研底板暂不作为首车采购或加工依据。
