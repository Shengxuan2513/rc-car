---
status: active
superseded_by: none
evidence: reference
updated: 2026-12-22
---

# 九份研究资料｜书目补录与阅读笔记

按下文编号列第一作者等。期刊 DOI 和预印本标识分列；只引用来源，不再分发订阅全文。L3、L6 核过 IEEE 正文，其余依据公开文本或摘要，均非本车测试。

|编号|作者、年份、入口|证据定位|
|---|---|---|
|1|Johan Ek 等，2015，[Advanced vehicle control systems: A multi-vehicle experimental platform for automotive algorithms](https://publications.lib.chalmers.se/records/fulltext/219292/219292.pdf)，SSYX02-15-36，未确认 DOI|[图 16](https://publications.lib.chalmers.se/records/fulltext/219292/219292.pdf#page=27)，[馆藏](https://odr.chalmers.se/bitstream/20.500.12380/219292/1/219292.pdf#page=14)|
|2|Lovro Kos 等，2025，[EDPE DOI](https://doi.org/10.1109/EDPE66853.2025.11224066)|§IV 表 II|
|3|Matteo Corno 等，2015，[ACC DOI](https://doi.org/10.1109/ACC.2015.7170934)|图 3–4，瞬态滑移|
|4|Romijn 等，2017，[IFAC DOI](https://doi.org/10.1016/j.ifacol.2017.08.1726)|§3 单轨模型|
|5|Nicolas Baumann 等，[2024 公开版](https://arxiv.org/abs/2403.11784)，[期刊 DOI](https://doi.org/10.1002/rob.22429)|[图 23](https://f1tenth.github.io/publications/ForzaETH.pdf#page=34)|
|6|Hanna Müller 等，2023，[T-RO DOI](https://doi.org/10.1109/TRO.2023.3315710)|深度图和椅子样例|
|7|Gerardo Duran-Martin 等，2024，ICML，[预印本 DOI](https://doi.org/10.48550/arXiv.2405.05646)|WoLF-IMQ|
|8|Christopher Oeltjen 等，2025，[预印本 DOI](https://doi.org/10.48550/arXiv.2509.15423)|摘要：滑移与摩擦估计|
|9|Benjamin David Evans 等，2024，[预印本 DOI](https://doi.org/10.48550/arXiv.2402.18558)|综述与基准|

补充线索：[SuperBat](https://cris.unibo.it/handle/11585/1004779)，多区域 ToF 和超声组合，非本车验证。

## 按实施顺序读的 9 份研究资料

### A. 先让手柄稳定控制原厂车

1. **Chalmers，多车实验平台，学位论文**。[第 2 章系统组成](https://publications.lib.chalmers.se/records/fulltext/219292/219292.pdf#page=13) · [图 16 附近的发射机接口](https://publications.lib.chalmers.se/records/fulltext/219292/219292.pdf#page=27)。论文用 Arduino Uno 和 TLC5620CN DAC 代替 Kyosho Perfex KT-18 的油门、转向电位器输入，保留发射机。这是最贴近手端的先例，但不是 T3B 接线图。我们应先测两路原始电压，分别标定左/中/右和推/松/扣，不套用别人的参考电压。
2. **Kos 等，Upgraded Scale Vehicle Model for Control Systems Testing**。[第 IV 节、表 II](https://static1.squarespace.com/static/60227ff9e856a911d792159c/t/68c99689f025cd379cadf3a5/1758041737102/Id_32.pdf#page=4)。作者把通信、位置跟踪、舵机响应延迟分开，还区分开始动作与转到目标位置。在本车上可给 ESP32 的手柄到包、DAC 更新各打一个时间标记，同步记录 CH1 和轮子视频。要看延迟的分布，不只看循环频率。该平台有四轮转向，表中毫秒数不是 16207 规格。

### B. 确认转向误差来自哪里，再谈稳向

3. **Corno 等，Coordinated lateral and longitudinal vehicle dynamics control of a scale RC vehicle，ACC 2015**。[IEEE 正文](https://ieeexplore.ieee.org/document/7170934) · [DOI](https://doi.org/10.1109/ACC.2015.7170934)。通过机构访问核对正文。1:8 四驱模型车，六轴 IMU 加电机转速，控制器夹在接收机与舵机、动力驱动器之间，100 Hz 执行。内环限制打滑，外环控制横摆角速度（车头转动快慢）。图 3、4 值得细看：同一起始速度做油门阶跃，比较辅助开/关；其传感器组合对瞬态滑移有用，对持续滑移不可靠。**本车先学试验方法，不复制增益**。无独立地速，不能把电机转速直接当车速；100 Hz 也不代表接收机或舵机接受 100 Hz。
4. **Romijn 等，Modeling and Control of a Radio-Controlled Model Racing Car，IFAC 2017**。[模型与试验](https://laris.univ-angers.fr/_resource/IFAC2017/IFAC_Paper_2235.pdf#page=5)。借用固定转向、改变速度的思路，左右分别跑低速圆，记录实际前轮角、速度、横摆率，观察相同命令在不同路面、轮胎下的半径变化。对方是双电机平台；不能照搬左右独立扭矩分配。
5. **ForzaETH Race Stack**。[图 23 转向查表](https://f1tenth.org/publications/ForzaETH.pdf#page=33) · [系统辨识代码](https://github.com/ForzaETH/On-Track-SysID)。论文由纵向速度和期望横向加速度查转角。简化到 Xbox：低速时保留小转弯半径，车速提高后，按实测表逐渐收窄大转角。先有可信车速再启用；扳机开度不是速度。如果暂时没有车速，只做固定曲线与变化率限制。

### C. 传感器与离线验证

6. **Müller 等，Robust and Efficient Depth-Based Obstacle Avoidance for Autonomous Miniaturized UAVs，IEEE T-RO**。[IEEE 正文](https://ieeexplore.ieee.org/document/10272390) · [公开版](https://arxiv.org/abs/2208.12624)。已通过机构访问核对正文。用 VL53L5CX 的 8×8 深度图和轻量决策树，两颗传感器分别朝前、后，而非前方三束。约 210 µs 是特定处理器上的算法耗时，不是整帧测距时间。椅子示例说明看到椅面未必看全细腿。地面车应按车宽、车高、转弯扫过区域来判断；第一步只做提示，不按无人机规则直接绕行。
7. **Duran-Martin 等，Outlier-robust Kalman Filtering through Generalised Bayes，ICML 2024**。[论文、PDF 与附录](https://proceedings.mlr.press/v235/duran-martin24a.html)。借鉴 WoLF 的思路：观测远离预测时减少它对状态的影响。适合对照轮速尖峰；真实急加速也可能被降权，因此还要看响应滞后。下附标量示例，不是论文完整复现，更不是已经标定的车速估计器。
8. **Online Slip Detection and Friction Coefficient Estimation for Autonomous Racing，2025 预印本**。[摘要与全文](https://arxiv.org/abs/2509.15423)。研究结合惯性、激光雷达观测和控制输入识别打滑。留到有可靠运动参考后再做；前向一束到障碍物的距离不等于车体运动估计。
9. **Unifying F1TENTH Autonomous Racing: Survey, Methods and Benchmarks，综述**。[公开版](https://arxiv.org/abs/2402.18558)。用来区分感知、定位、规划和控制任务，不把全自动竞速系统当第一版采购单。另见 [CMU 紧急制动实验](https://github.com/f1tenth-cmu/f1tenth_lab2) 和 [间隙跟随实验](https://github.com/f1tenth-cmu/f1tenth_lab4_template)，两者是课程代码，不算论文。
