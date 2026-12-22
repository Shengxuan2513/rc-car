---
status: active
superseded_by: none
evidence: mixed
updated: 2026-12-22
---

# MJX 16207｜从 Xbox 单一输入到车载辅助：论文与实物验证笔记

> 更新：[ADR-0008](../adr/0008-link-gates.md) 优先。下文原厂链路为条件分支，不是采购或放行决定。

**项目边界**：车主确认拆枪控前行驶正常；枪控已拆，车端尚未拆。只保留 Xbox 作为驾驶输入，不设枪控/Xbox 双驾驶模式。旧笔记中有关双模式、视频尚未核验的描述以本篇为准。下文的论文实车、视频样机、我们的试验建议和合成数据不是同一种证据。

## 阅读入口

[当前路线](../16207-upgrade-roadmap.md)：P2 合并采集与稳向。图传、遥测、手机仪表盘并行，旧文献中的 V 编号不作为当前排期。

**进度：P0 未通过。** 拆前试跑正常，枪控已拆，车端未拆。仅 Xbox 驾驶。所有辅助与接线都是候选方案。冲突以 [ADR-0007](../adr/0007-xbox-safety.md) 和 [安全验收](safety.md) 为准。

- [书目与 DOI](literature.md) · [全部外部链接及引用位置](references.md) · [第三方审阅提示词](review-prompt.md)
- [原板方案](../16207-oem-tx-paths.md) · [原始测量空表](../16207-oem-tx-measurements.csv) · [换控比较](hardware-comparison.md) · [其他板子](../16207-boards-and-obstacles.md)
- [接线](wiring.md) · [实时预算](compute-budget.md) · [车辆控制与滤波](vehicle-control.md) · [融合](sensor-fusion.md) · [采购](procurement.md)

证据标签：实物＝车主反馈或照片；文献＝来源平台报告；推算＝条件计算；待验＝本车未测；设想＝远期选项。下列原始阅读笔记保留定位上下文。

## 1. 按实施顺序读的 9 份研究资料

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

## 2. 手端：实物证据和第一版边界

[BotanicRC 转向反向视频，00:39 起](https://www.youtube.com/watch?v=7eQICuMLXUY&t=39s)：在 Edge 检查播放画面。00:39 指向转向三脚；00:44 出现交叉飞线，画面看似两外端交叉、中端未改；00:47–52 背面可读 T3B V01 1010；00:55–01:01 绝缘处理；01:14 车轮演示；01:32 路试。示范车是 14304，并非这台 16207。**只能确认反向改装思路**，看不清原铜箔如何隔离、不能确认焊点电气连通性，也没展示 DAC。不要把仍连接供电的两外脚直接短接。Xbox 方向反了就对归一化摇杆值取反，再做左右分段映射。

拟议链路：Xbox 1914 → BLE → 手端 ESP-WROOM-32E → 两路经标定并隔离原滑臂的模拟信号 → 原发射板 → 原接收端 → 舵机/电调。车端 ESP32、图传另走通信，初期不参与驾驶。车端仅记录时无法自动刹车；要实施辅助，须先确认接收机输出、旁路和失联行为。

- 用车主确认的 RW2 做转向；主油门为大扳机，RW1 编号待核；RW3 油门中位、RW4 方向微调，先固定并记录。细红黑线为灯按钮，粗线为电池，ANT 不动。
- 先不接车上动力。核对原板地、参考端、滑臂，测两路全行程和回中重复性，示波器核查有无扫描供电。不要把电位器输出和 DAC 硬并联。若为扫描激励，固定电压模拟方案须重新评估。
- 第一轮只验证转向，主油门不接入 Xbox；原扳机留在中位，不是备用驾驶模式。下一轮才加入油门。硬件超时保护独立于软件，异常时切回已实测的中位并锁定；重连后需松开扳机、确认中位再显式解锁。中位可能是滑行，不等于制动。分别验证手柄断连、ESP32 重启/卡死、发射机掉电、无线失联，不能假定原接收机会自动停车。
- [原版 ESP32 DAC](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/peripherals/dac.html) 为 8 位。若假设满量程 3.3 V、有效行程仅 0.6 V，理想可用间隔约 46 个；同条件 12 位约 745 个。仅是算例，两路的实际跨度、噪声、原厂上下游量化才决定是否值得升级。

## 3. 原厂精度：用同一组慢扫拆分瓶颈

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

## 4. 换控是否增强

| 方案 | 能换来的功能 | 对 Xbox 单输入的代价 |
|---|---|---|
| [T22 实车](https://www.youtube.com/watch?v=B4NmfmkZ4-w) · [安装案例](https://www.bilibili.com/video/BV1WG411t7zt/) | GPS 速度、轨迹、电压等遥测，取决于套件和 App；[搜索展示约 ¥160](https://item.taobao.com/item.htm?id=680877635018) 未确认含 GPS | 鸿蒙原生支持未证实；没有证据表明能直接接 Xbox，不能据此推断车变快 |
| [DumboRC X6 + X6FG](https://m.media-amazon.com/images/I/B1flUoHSAxL.pdf#page=2) · [16207 案例](https://www.bilibili.com/video/BV15d4y1g7Po/) | 六通道、接收端陀螺仪稳向，注意 X6F 与 X6FG 区别；[约 ¥125 的条目](https://item.taobao.com/item.htm?id=770105457939) 不确认含陀螺仪版 | 仍需手柄接入方案，还要核对车端接口、重新标定。不要和自写稳向同时闭环 |

两者都更换链路。现在不建议采购：没有同条件数据证明比现有链路分辨率更高、延迟更低或距离更远。

## 5. 多点测距与采购

价格是本次 Edge 淘宝搜索展示值或商家页面参考，非实时库存或结算价，需核对单模块/套件、线材和供电。

| 方案 | 人民币参考 | 用途 |
|---|---:|---|
| VL53L1X | [17.7](https://item.taobao.com/item.htm?id=597981154375)–[19](https://item.taobao.com/item.htm?id=1093146105181) | 近距离单点实验 |
| VL53L5CX | [42.49](https://item.taobao.com/item.htm?id=1034217760051) / [47](https://item.taobao.com/item.htm?id=1107335744494) / [78](https://item.taobao.com/item.htm?id=1102231473791) | 第一颗建议，室内低速分区预警 |
| TF-Luna | [198](https://item.taobao.com/item.htm?id=611972321146) | 单束前向测距 |
| TFmini-S | [296](https://item.taobao.com/item.htm?id=649532115034)–[347](https://item.taobao.com/item.htm?id=724945609076)，[DFRobot 316](https://wechat.dfrobot.com.cn/goods-1642.html) | 按单价两颗 592–694，三颗 888–1041 |
| LD19 / STL-19P 系列、LD06 | [399 档](https://item.taobao.com/item.htm?id=705713097611) / [432 档](https://item.taobao.com/item.htm?id=658885143870) | 后期评估二维扫描；核对 SKU、尺寸、重量、扫描高度和供电 |
| TI IWRL6432BOOST | [1462.22](https://www.digikey.cn/en/products/detail/texas-instruments/IWRL6432BOOST/21296838) | 毫米波开发板，非即插即用的避障器 |

**多颗 TFmini-S 可行，但仍有盲区。** [规格](https://benewake.com/uploadfiles/2025/04/20250430172017105.pdf) 标称视场约 2°。2 m 处几何宽度约 2×2×tan(1°)=7 cm。假设三束从同一点分别指向 0°、±10°，旁束中心距中线约 35 cm，相邻覆盖间还空约 28 cm。考虑直行防撞，先按实测车宽分开放置近似平行的束，拿细杆横向扫过实测漏检区域。不能据此判定旁边有空路。

- [厂商 FAQ](https://benewake.com/uploadfiles/2025/04/20250430172025579.pdf#page=19) 区分两台同向、超过两台重叠与正面对射。先逐颗工作，再同时开机比较无效帧、跳变和漏检，不保证三台同时无干扰。
- 额定 5 V ±0.1 V、单颗峰值 200 mA；三颗仅传感器按 600 mA 峰值预留并留余量，核对负载下纹波。信号按 3.3 V 逻辑核对。UART 用独立接收通道，不能把多台 TX 并在一起；改 I²C 需先逐颗配置并验证不同地址，确认与开发板资源不冲突。
- [VL53L5CX 规格](https://www.st.com/resource/en/datasheet/vl53l5cx.pdf) 的 8×8 模式最高 15 Hz。隔帧约 67 ms，3 m/s 时车已走 20 cm，尚未计通信和刹车。记录各区距离、有效状态、帧龄，测试黑布、斜面、椅腿、低矮障碍、阳光和颠簸。无效读数表示未知，不是前路清空。
- 先做低速提示。静止障碍的初步距离预算：速度 × 从障碍出现到制动开始的总延迟 + 同路面实测制动开始到停稳距离 + 余量。若是人工响应，延迟还包括人。只有检测距离覆盖最差预算、失效策略验证通过，才讨论限制油门；转向绕行还需确认车体扫过范围内的净空。

## 6. 可复跑的离线对照

[compare.py](compare.py) 只用 Python 3 标准库，不连接车辆。包内 [clean.csv](clean.csv)、[spikes.csv](spikes.csv) 是已生成的合成结果。示例在新的空目录内运行，脚本以独占模式写入，不覆盖同名输出。

```powershell
$script = (Resolve-Path .\compare.py).Path
$demo = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
Push-Location $demo.FullName
python $script --demo
Pop-Location
# 有实测 run.csv 后，在脚本目录执行：
python .\compare.py .\run.csv
```

真实输入表头：`t_s,wheel_mps,ref_mps,valid`。时间严格递增、单位秒；轮速按轮周换成 m/s；参考为独立、时间对齐的地速（如标定俯拍），可留空；有效标志 1 或 0。输出 run.compared.csv。无参考时不排名。无效行保留空值，距上个有效点超过 0.25 s 后重新初始化。

四条曲线为原始值、指数平滑、标量随机游走 KF、鲁棒 KF。默认时间常数 0.06 s，观测标准差 0.12 m/s，过程方差增长率 0.18 (m/s)²/s，鲁棒版用 R_eff = R × (1 + (创新 / 0.55)²)，创新为观测减预测，单位 m/s。合成 100 Hz，0→4→0 m/s，5 个无效点；第二组额外含 5 个孤立尖峰和持续 0.2 s 的偏置。以下为本次运行后回读的 RMSE，单位 m/s，各组 1196 个有效配对：

| 输入 | 原始 | 指数平滑 | KF | 鲁棒 KF |
|---|---:|---:|---:|---:|
| 仅噪声 | 0.1198 | 0.0689 | 0.0545 | 0.0540 |
| 附加尖峰与偏置 | 0.3447 | 0.1913 | 0.2160 | 0.1809 |

**不能把这张表视为实车结果。** 第二组鲁棒版最大绝对误差仍约 1.54 m/s。实车要分段分析平稳、起步、制动、持续空转、丢帧与恢复，比较 RMSE、P95、最大误差和响应延迟；后三者中的响应延迟需单独按同步事件测量，脚本未自动评估。分开调参与验证数据。没有轮速输入时先记录 IMU 和操作时间戳，不要把 IMU 角速度填入速度列。

## 7. 下一次只需要取得什么

先补发射板背面正拍、RW2 和主扳机三脚在各自两端与中位的电压，保留原始微调位置。车端暂不必拆。获得读数后决定模拟接口，再做失联回中试验；车载 IMU 和测距可以独立记录，验证后再接入控制。
