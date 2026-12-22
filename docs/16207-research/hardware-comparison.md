---
status: active
superseded_by: none
evidence: reference
updated: 2026-12-22
---

# 原板与换控决策

> 更新：[ADR-0008](../adr/0008-link-gates.md) 优先。下文原厂链路为条件分支，不是采购或放行决定。

保留 T3B 无线。先实测再决定片内 DAC、外置 MCP4728 或 MCP4251；扫描激励时不能直接套固定电压。芯片顶标仅为候选，详见[原板路径](../16207-oem-tx-paths.md)和[社区记录](../16207-t3b-r30-hardware.md)。[ELRS](../adr/0003-elrs-openipc.md) 需匹配发射与接收；仅实测原厂距离不足才评估，图传掉线不构成换控理由。[BotanicRC 00:44](https://www.youtube.com/watch?v=7eQICuMLXUY&t=44s) 是方向反向，不是手柄改装成功。

## 原厂精度：用同一组慢扫拆分瓶颈

[16207 手册及零件表](https://www.hobbiesaustralia.com.au/assets/files/MJX-16207-manual.pdf#page=19) 可查 16701 舵机、16702 舵保、16430S 转向总成、16431 拉杆、16300C 车轮。不能用零件号反推出内部精度。[第三方 T3A 代码](https://github.com/pascallanger/DIY-Multiprotocol-TX-Module/pull/1193/files) 的 CH1/CH2 单字节转换只是另一个实现的表示方式，[适用性有限](https://github.com/pascallanger/DIY-Multiprotocol-TX-Module/pull/1193#issuecomment-5824554217)，不证明 T3B 是 8 位。

| 环节 | 可执行的分辨方法 | 如何解释 |
|---|---|---|
| 原厂 ADC | 记录 RW2 滑臂实际电压与接收端 CH1 输出；确认是脉宽信号后才按脉宽统计 | 只能估整条电路的有效台阶，无法由此单独定 ADC 位数 |
| 固件死区 | 从中位分别向两侧慢扫，再从两侧回中 | 记录首次有稳定输出变化的两边界，区别中位平区和回差；不能单独归因于固件 |
| 无线量化 | 多个位置小步进，记录稳定 CH1 输出档位和刷新间隔 | 若电压变、脉宽不变，先查上游；不直接断言空口位数 |
| 舵机 | 同步拍摄带标记舵臂，比较相邻脉宽下的角度 | 脉宽变、舵臂不动，再查舵机死区、负载与供电 |
| 机械虚位 | 同时拍舵臂与轮缘，悬空和落地静态各做双向扫 | 舵臂动、轮不动，查舵保、球头、拉杆和转向座 |
| 轮胎和地面 | 同一实测轮角、速度，换路面或轮胎之一 | 用俯拍轨迹拟合半径，对照 IMU 横摆率，不把抓地差当成电子死区 |

建议每个方向重复 5 次，静止时先估噪声；输出变化超过静止标准差的 3 倍且至少 4/5 次同向重复，作为工程筛选门槛，不是厂家指标。还需满足仪器分辨率。记录方向、供电、微调位置、时间戳。两设备时钟需用共同事件对齐。

## 换控是否增强

| 方案 | 能换来的功能 | 对 Xbox 单输入的代价 |
|---|---|---|
| [T22 实车](https://www.youtube.com/watch?v=B4NmfmkZ4-w) · [安装案例](https://www.bilibili.com/video/BV1WG411t7zt/) | GPS 速度、轨迹、电压等遥测，取决于套件和 App；[搜索展示约 ¥160](https://item.taobao.com/item.htm?id=680877635018) 未确认含 GPS | 鸿蒙原生支持未证实；没有证据表明能直接接 Xbox，不能据此推断车变快 |
| [DumboRC X6 + X6FG](https://m.media-amazon.com/images/I/B1flUoHSAxL.pdf#page=2) · [16207 案例](https://www.bilibili.com/video/BV15d4y1g7Po/) | 六通道、接收端陀螺仪稳向，注意 X6F 与 X6FG 区别；[约 ¥125 的条目](https://item.taobao.com/item.htm?id=770105457939) 不确认含陀螺仪版 | 仍需手柄接入方案，还要核对车端接口、重新标定。不要和自写稳向同时闭环 |

两者都更换链路。现在不建议采购：没有同条件数据证明比现有链路分辨率更高、延迟更低或距离更远。
