# MJX 16207 改装项目｜独立工程审查

**评审人：ChatGPT（OpenAI）**  
2026-12-21 · Shengxuan2513/rc-car · main · [60ec9e6c6fd16b3054ac45f1584219d3ab17da6d](https://github.com/Shengxuan2513/rc-car/tree/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d)

## 01　总体评价与放行结论

> **保留车，暂留原控做对照；不批准改装车带动力落地。** 当前最值得投入的是验证接收机断链、重新连线和电调上电时究竟做什么，而不是更高位数的 DAC、更快的处理器或第二颗雷达。

|评审对象|判定|尚欠的决定性证据|
|---|---|---|
|离线仿真、断动力台架|允许|先确认电源域，隔离牵引电机；未知节点不接输出。|
|改装后架空带动力|暂不放行|需要无动力故障矩阵、实物约束和独立断能。架空不是安全屏障，空载轮胎也会高速旋转。|
|封闭场低速目视驾驶|不放行|还需架空验证实际撤驱动、禁止自动重启及受控的滑行距离试验方案。|
|S3 接管 CH1 / CH2|分别不放行|前者缺实际方向、延迟和无毛刺旁路；后者缺独立授权、可靠地速和电调状态验证。|
|仅靠视频驾驶或主动避障|不放行|画面冻结、盲区和最坏停车空间没有闭合证据。|

**给架构设计者：** 请先看第 4 节 B1～B9 和第 9 节五项实验，再核对第 3 节的计算。本文提出的是修改建议，不是对现有实现的描述。

**审查范围。** 只读获取 main，审查时 HEAD 与指定提交相同。核读全部 28 个文件（24 份 Markdown，含根目录、7 份 ADR、研究档案、9 项书目和 103 条链接索引；1 个 Python；3 个 CSV）。对照 d287987 的差异涉及 20 个文件。逐行解析两份合成输出，在独立目录运行原脚本并另作复算。没有改动或推送仓库，未连接实车。可点击的文件名与行号均固定在本次提交。

**证据分级。** “记录”指项目方描述或实际存档；“复算”指可重复的数字结果；“外证”只适用于对应版本和平台；“建议”不是现有实现或试验成绩。已读仓库内全部参考资料条目，并对影响决策的外链独立交叉核查；不声称逐一获得 103 个外链的全文、商家 SKU 或视频原帧。外部访问限制见第 10 节。

**实物证据极少。** [README.md:L3-L18](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/README.md#L3-L18)、[purchases.md:L14-L19](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/purchases.md#L14-L19) 只有拆前可开、车端未拆等记录。[16207-oem-tx-measurements.csv:L1-L49](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-oem-tx-measurements.csv#L1-L49) 的 48 行覆盖两档、两机构、每组 12 个位置，测量栏有值的行数是 **0**。没有提交车主原图、接收机波形、实车运行日志、整机原理图、实时固件或上板测试。下文是在审查设计和可验证性，并非指认某台 R30 已经失效。

**需求排序。** Xbox 是唯一能发出驾驶请求的设备；独立急停只能撤销权限，不能给方向或油门。复用原厂以不牺牲安全为条件。图传、遥测、辅助都必须可撤掉。把“任何故障都不危险”改写成可验收边界：指定车速、场地、坡度与逃逸空间内，逐项单故障及合理共因不得引起非预期驱动或自动再启动，撤驱动后的滑行仍在界内。机械卡死、功率器件短路和人失误不能只靠软件排除；若要求覆盖这些，必须另设经验证的物理隔离及场地防护。

## 02　现有方案值得保留的设计

- **保留机械母车，不重做底盘。** 先把旧车轮胎、回差、轴承、传动和舵保修到可重复。[0006-mjx-16207-first-car.md:L5-L13](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/adr/0006-mjx-16207-first-car.md#L5-L13) 与 [hardware-comparison.md:L5-L18](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/hardware-comparison.md#L5-L18) 的“电压 → CH1 → 舵臂 → 轮角 → 轨迹”双向慢扫能区分电子量化与机械空行程，比先买高精度舵机更有价值。
- **保留按权限分期，不按硬件分期。** [0007-xbox-safety.md:L3-L5](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/adr/0007-xbox-safety.md#L3-L5) 和 [16207-upgrade-roadmap.md:L9-L21](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-upgrade-roadmap.md#L9-L21) 明确 P0 未通过、车辆先旁听、后只改方向。将原滑臂只作断电维修复原，避免双驾驶源。在手柄映射里保留双扳机冲突锁止、死区重标定、正常斜率限制和故障直接退出，不把 LT 当作简单负速度。见 [16207-oem-tx-paths.md:L97-L102](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-oem-tx-paths.md#L97-L102)。
- **保留不同物理量的区分。** [safety.md:L3-L10](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/safety.md#L3-L10) 正确区分停发、回中、撤驱动和停车。[16207-boards-and-obstacles.md:L48-L76](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-boards-and-obstacles.md#L48-L76) 已写明实测停车距离不要重复计电调延迟、近障不能被远读数冲掉。[vehicle-control.md:L5-L7](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/vehicle-control.md#L5-L7) 把偏航阻尼和航向保持分开。这些是设计要求，不是已通过的测试。
- **保留离线工具和负结果。** [compare.py:L27-L46](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/compare.py#L27-L46) 使用独占输出、检查时序和非有限数；没有参考地速不排名。[vehicle-control.md:L25-L32](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/vehicle-control.md#L25-L32) 已明确合成数据的局限，没把论文参数或手柄刷新率当实车成绩。

## 03　错误、证据不足与独立复算

### 3.1 原厂链路：最严重的反例是“掉线时正常，重连时突然起步”

假设 Xbox 持续按住 RT，手端仍接收新 BLE 报告。原厂射频消失，R30 正确回中；射频恢复，由于手端从未发现掉线，仍发送原来的正驱动。即使所有手端看门狗、输入有效性、DAC 回读都正常，车仍可能重新起步。**只检验断线瞬间是否回中，不能验证重连锁止。** 只重启接收机或只重启电调也有同一问题。见 [safety.md:L18-L23](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/safety.md#L18-L23)、[16207-upgrade-roadmap.md:L31-L35](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-upgrade-roadmap.md#L31-L35)、[16207-oem-tx-paths.md:L110-L115](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-oem-tx-paths.md#L110-L115)。

更强的限制是**可观测性**：若 R30 在失联时继续输出同样周期和宽度的合法脉冲，车端测到的序列与驾驶者持续按住扳机完全相同。反之，若失联产生合法中位，它也可能与驾驶者主动松手完全相同。前者无法凭 PWM 检测失联，后者无法凭中位识别一段新会话。对两种历史输入完全相同的算法，不能要求不同判决。加一块同样只看 CH2 的 MCU 不能解决。

**最小修改：** 把 OEM 准入条件从“失联不保持油门”提高为“有界撤驱动且无条件禁止未授权恢复”。观察到本机接收机/电调自身满足才可依赖该特性；否则需独立可观测的链路有效性和车端锁止，或换链路。不能把 CH3 灯光键未经验证当连续使能。公开 [16207 手册镜像](https://device.report/m/4e0d69e7ff9baf63edda1d794e104441ca293909ea22878278e16bbb49e05510) 和 [安装手册](https://www.manualslib.com/guide/4257064/mjx-hyper-go-16207-rc-car-installation-and-operating-manual.html) 只能支持 T3B、R30、E45A 等候选及接口用途，指示灯表不能证明超时时间、输出波形或重连行为。[社区 PR](https://github.com/pascallanger/DIY-Multiprotocol-TX-Module/pull/1193) 是 T3A/H16BM 特定样本，不能推出本车无线帧率或兼容性。

### 3.2 版本与接口契约

|位置|问题|最小修订建议|
|---|---|---|
|[0004-control-state-machine.md:L11-L19](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/adr/0004-control-state-machine.md#L11-L19)、[0007-xbox-safety.md:L3-L5](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/adr/0007-xbox-safety.md#L3-L5)、[safety.md:L10](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/safety.md#L10)|历史状态机回中就绪后可由普通输入进入手动；现行方案要求明确解锁。|标注旧表不再可执行。统一成复位优先锁止 → 新会话 → 连续中位 → 解锁键先释放再新按下 → 允许运行。失效清队列并作废旧授权。|
|[0006-mjx-16207-first-car.md:L3-L13](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/adr/0006-mjx-16207-first-car.md#L3-L13)、[purchases.md:L14-L19](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/purchases.md#L14-L19)、[16207-upgrade-roadmap.md:L3-L15](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-upgrade-roadmap.md#L3-L15)、[16207-boards-and-obstacles.md:L78](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-boards-and-obstacles.md#L78)|收车状态、直连优先的归属和 V5 纵向介入描述不同。ADR-0006 本身并未指明 BLE 直连优先。|保留历史，统一索引指向 ADR-0007；P5 仅建议与提示，P6 研究不等于授权。旧 ADR-0003 的 50 ms、100 m 等不是本车实测或现行承诺。|
|[hardware-comparison.md:L3](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/hardware-comparison.md#L3)、[0007-xbox-safety.md:L5](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/adr/0007-xbox-safety.md#L5)|换链路条件写成仅距离不足，漏掉安全性不可验证。|增加保持旧值、无重连锁止、时限超标、模拟接口不可靠四项退出条件。|
|[wiring.md:L7-L16](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/wiring.md#L7-L16)、[vehicle-control.md:L7](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/vehicle-control.md#L7)|GPIO18 单路脉冲一般只有速率，不能凭其确认正向。LT、正驱 PWM 也不能排除反向滑行。|前进/后退/未知三态。用有符号测量，例如 A/B 正交及独立地面参照；补第二输入与诊断资源。方向不明时不闭环。|
|[sensor-fusion.md:L5-L7](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/sensor-fusion.md#L5-L7)、[16207-boards-and-obstacles.md:L44](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-boards-and-obstacles.md#L44)|要求每帧序号和测量时间，但 [TFmini-S 9 字节帧](https://benewake.com/uploadfiles/2025/04/20250430172025579.pdf) 没有原生帧号或测量时间。|区分传感器元数据、主机收包计数与估计采样区间；原生未知就留空。递增的主机编号不能证明传感器内部没冻结。|

### 3.3 ESP32-S3：计算余量可能足够，截止时间尚未证明

[compute-budget.md:L3-L18](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/compute-budget.md#L3-L18) 的每核 240 MHz / 200 Hz = **120 万时钟/周期**正确；若计算目标 1 ms，则实际只预算 24 万时钟，不是 120 万条指令。双核与 512 KB SRAM 是[芯片规格](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf)，不等于两倍单任务时限或可用堆。对 SPI IMU、脉宽捕获、标量滤波、低维估计及有限幅度 CH1 修正，我会保留 S3；没有证据需要 Linux 主机，也没有基准支持同时运行密集视觉、建图和高频优化。

**一个应实际改正的配置：** [16207-upgrade-roadmap.md:L39](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-upgrade-roadmap.md#L39) 选 BMI270，而 [compute-budget.md:L11](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/compute-budget.md#L11) 用 500 Hz IMU 举例。[Bosch 数据表表 9、13](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.PDF#page=30) 中邻近原生 ODR 是 400、800 Hz，非 500 Hz。若以 500 Hz 轮询 400 Hz 源会重复读，轮询 800 Hz 则会漏样。建议从 400 Hz 数据就绪或 FIFO、200 Hz 计算开始，按实际时间戳降采样。普通滤波设置下 400 Hz 陀螺典型群延迟约 3.55 ms、加速度约 2 ms；相同读取时刻也不等于同一物理时刻。

|输入与假设|纯传输时间|总线占用下界|按原表另加 5+1+20 ms 到输出开始|
|---|---|---|---|
|TFmini-S，100 Hz，115200 8N1|9×10/115200 = 0.781 ms|7.81%（独立 UART）|36.78 ms|
|L5CX，4×4，60 Hz，124 B|124×9/400k = 2.790 ms|16.74%|45.46 ms|
|L5CX，8×8，15 Hz，316 B|316×9/400k = 7.110 ms|10.67%|99.78 ms|
|L5CX，8×8，15 Hz，3360 B|75.600 ms，大于 66.67 ms 周期|113.4%，不可持续|会积压或掉帧，不能给稳态延迟|
|BMI270，400 Hz，新建议|假设 14 字节、SPI 8 MHz，仅 14 µs|约 0.56%|2.5+0.014+26≈28.51 ms；另计滤波、排队与执行器|

纯数据量复核通过。来源：[ST UM2887 表格](https://www.st.com/resource/en/user_manual/um2887-a-software-integration-guide-to-implement-the-ultra-light-driver-of-the-vl53l5cx-timeofflight-8-x-8-multizone-ranging-sensor-with-wide-field-of-view-stmicroelectronics.pdf#page=4)、[UM2884 §4](https://www.st.com/resource/en/user_manual/um2884-a-guide-to-using-the-vl53l5cx-multizone-timeofflight-ranging-sensor-with-a-wide-field-of-view-ultra-lite-driver-uld-stmicroelectronics.pdf#page=8)、[S3 I²C 上限](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/i2c.html)、[北醒手册](https://benewake.com/uploadfiles/2025/04/20250430172025579.pdf)。精简包是假定单目标且只取距离、状态、目标数，须核对实际驱动配置。I²C 若另计一次读的写地址、两字节寄存器和读地址，至少再加 36 个时钟，即 0.09 ms；轮询、分块、时钟拉伸和重试另计。若线路只能跑 100 kHz，316 B 即 28.44 ms。8×8 自主模式有四个积分时段，不能把同一帧所有区当作瞬时曝光，也不应盲加一整帧造成重复计时。

**平均带宽不是截止时间。** 7.11 ms 一次阻塞读取就超过 5 ms 周期，哪怕总线占用仅 10.67%。使用独立 SPI、硬件捕获和有界队列；慢传感器只发带时间和状态的最新快照，不能持控制任务所需的锁。160 B 文本每秒 200 行是 32 kB/s，115200 8N1 仅约 11.52 kB/s，不能同步打印。避免运行中写配置或擦 Flash；[ESP-IDF 对缓存与跨核并发的限制](https://docs.espressif.com/projects/esp-idf/en/v5.0.8/esp32s3/esp-idf-en-v5.0.8-esp32s3.pdf#page=1652) 与版本、配置有关，绑核不等于隔离。

### 3.4 三条时延要分开验收

- **驾驶手感。** 扳机物理动作 → 手柄采样与 BLE → 手端处理、更新模拟端并建立 → 原板 ADC/滤波 → 空口与接收机 → 完整 CH 脉冲 → 舵臂首动/到位或轮端响应。V1 路径不含 S3。例：若手端任务 100 Hz 且接收机 50 Hz，两处相位等待就可能接近 30 ms；另有手柄、原板和执行器，不能用此推断达到 50 ms。参照 [Kos 等表 II](https://static1.squarespace.com/static/60227ff9e856a911d792159c/t/68c99689f025cd379cadf3a5/1758041737102/Id_32.pdf#page=4) 分测各段，不搬用该车数值。
- **本地辅助。** 物理事件 → 积分/滤波与等帧 → 读完 → 调度与计算 → 选择器、完整输出 → 机械首动。单次假设 50 Hz 输出，200 Hz 控制每四次计算才可能交付一个新脉冲；若相位不利或为切换等待安全窗口还会更晚。对 8×8 若要求下一新帧确认，原 99.78 ms 示例变为约 166.45 ms，10 km/h 再多走 18.5 cm。视频另做镜头到屏幕的同时拍摄，包含显示缓存与冻结检测。
- **故障撤销。** 对每个故障点，从最后可信事件或故障注入边沿起，测检测、锁存、切换、剩余链路传播、实际不再产生推进力和停稳。并行保护按最早确实生效者，串联段相加；无线已断时不能计入无法送达的中位。正常驾驶 P99 不能替代这条时限。

**预算反推。** 令 D 可用为从故障点到场地边界的可用距离，Dcmd 为从 CH2 已改变至停稳的同条件保守上界。若延迟内不加速，前段可花时间至多 (D可用−M−Dcmd)/v。示例：2 m/s、总长 3 m、余量 0.5 m、Dcmd 假设为 2.2 m，仅剩 150 ms；若 Dcmd≥2.5 m 已无正预算。会继续加速则用 vT+½bT²+Dcmd(v+bT)+M，未知 b 不能用匀速假定作安全保证。

**看门狗选型。** 正常最大心跳间隔要小于器件最早可能的超时，正常最小间隔要大于窗口最晚可能的开启时刻；器件最晚超时加后续撤驱动须不超过上述时限。计入电容、温度、启动和异步调度。检查最后一份有效报告能否被反复用于喂狗，否则输入过期时间与硬件超时可能串接。不能让输入事件突发直接驱动窗口狗，也不能由独立定时器刷新。

### 3.5 动力学与稳定：先辨识转向，再谈“车身稳定”

[vehicle-control.md:L3-L7](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/vehicle-control.md#L3-L7) 的近直行 −K·横摆率可作为阻尼研究，不是完整电子稳定系统。定义 x 向前、y 向左、左转为正。低速小侧滑单轨模型以后轴中心速度 v 表示：r≈v·tan(δ)/L，R≈L/tan(δ)，横向加速度约 v·r。δ 是前轮等效角，L 是实测轴距，均不能用舵机标称角代替。等速左右圆、不同路面、同角不同速度记录 r、半径和滞回；残差随速度系统增长时停止沿用运动学模型。

**闭环反例。** 小角度下转向到横摆率的增益约 v/L，倒车会换符号，高速则同一个 K 的闭环增益变大。假设总延迟 40 ms，在 5 Hz 仅纯延迟已多出 72° 相位滞后，尚未算舵机与轮胎。静态负反馈可能动态摆振。先用影子模式验证方向与量级，再在确定前进、近中位、时间戳可信且车速在试验域内时试小幅修正；驾驶者明显转向立即交还，退出不制造跳变。量化峰值、整定时间、横向偏离、修舵次数与反向摆动。不要为跨越舵保间隙而猛加增益。[Romijn 双驱平台](https://laris.univ-angers.fr/_resource/IFAC2017/IFAC_Paper_2235.pdf) 和 [Baars 非线性模型](https://doi.org/10.1109/TVT.2021.3085503) 不能为本车增益背书。

**状态估计建议。** 先输出带质量标志的偏航率、短时相对航向、带符号轮周速度和可信时间；无绝对参考不宣称长期航向。静止估陀螺零偏、核对 IMU 安装角，远离质心时检查角加速度及向心项。仅 2° 俯仰误差就投影约 0.34 m/s² 重力，纯积分 2 s 可偏约 0.68 m/s。可用 v 与纵向偏置作两状态短时预测，按轮速可信度更新；持续滑转或未知姿态时应扩大不确定度、撤销相关辅助。

**打滑可观测性。** 单路轴速不等于四个接地点速度。四驱共同空转、转弯内外轮速差、轮胎有效半径变化、抬轮都能造成误判。先用标定俯拍同步得到车体位置、航向及投影地速，作为独立真值，不占实时驾驶链路。直线且远离零速时可用 (R有效·ω−v地)/max(绝对地速, ε) 定义一个明确约定的纵向残差比例；低速看绝对差，转弯需补轮位和转角。没有在线独立地速，只报告“疑似瞬态滑转”，不做持续滑移率闭环，更不声称能观测质心侧偏角或逐轮分配扭矩。[Corno](https://re.public.polimi.it/handle/11311/984513)、[Oeltjen](https://arxiv.org/abs/2509.15423) 的传感器与执行权限不同。

**轮速硬件的隐藏瓶颈。** 间隔 Δt≈轮周长/(每圈脉冲数×速度)。假设轮周 0.20 m、1 脉冲/圈、速度 1 m/s，则每 200 ms 才有一条新证据；若希望间隔不超过 20 ms，要至少 10 次有效边沿/圈。用周期法、超时和方向编码；若装在传动轴，必须另计传动比、差速及松旷。200 Hz 循环读同一计数不等于 200 Hz 地速。

### 3.6 鲁棒卡尔曼滤波：数学合理，不值得现在上车

[compare.py:L8-L17](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/compare.py#L8-L17)、[compare.py:L47-L66](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/compare.py#L47-L66) 是标量随机游走：P⁻=P+qΔt，e=z−x⁻，K=P⁻/(P⁻+R有效)，x=x⁻+Ke，P=(1−K)P⁻。令 w=1/√(1+(e/c)²)，则 R有效=R/w²，与 [WoLF-IMQ 的标量权重形式](https://arxiv.org/pdf/2405.05646#page=4) 一致。默认 σ=0.12 m/s，q=0.18 (m/s)²/s，c=0.55 m/s。固定 c 不随速度、Δt、创新方差或工况变化，不能把 P 直接视作已校准的实际误差界。这不是 IMU 融合器或物理打滑检测器。

**原样复现。** Python 3.14.3，在空目录执行 `python <快照中的 compare.py> --demo`；另用 csv.DictReader 读取固定提交的 [clean.csv:L1-L3](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/clean.csv#L1-L3) 和 [spikes.csv:L1-L3](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/spikes.csv#L1-L3) 全部字段。各 1201 个数据行、1196 对有效，逐字段均相同（不以行尾形式判失败）。分别重算 MAE、RMSE、最近秩 P95 绝对误差、最大绝对误差，单位 m/s。

|算法|clean：MAE / RMSE / P95 / Max|spikes：MAE / RMSE / P95 / Max|
|---|---|---|
|原始|0.0950 / 0.1198 / 0.2393 / 0.3887|0.1347 / 0.3447 / 0.2630 / 4.1331|
|EMA|0.0527 / 0.0689 / 0.1388 / 0.1944|0.0867 / 0.1913 / 0.2438 / 1.4770|
|普通 KF|0.0430 / 0.0545 / 0.1082 / 0.1904|0.0812 / 0.2160 / 0.1819 / 1.5522|
|鲁棒 KF|0.0428 / 0.0540 / 0.1093 / 0.1830|0.0669 / 0.1809 / 0.1242 / 1.5434|

**新分析：按事件取同一批时刻的 RMSE，而不是只看整段。** 尖峰在 1.50、2.45、4.40、7.90、9.03 s。偏差段加 1.5 m/s，恢复段不再加。未改变原脚本参数。

|spikes.csv 子集|原始|EMA|普通 KF|鲁棒 KF|
|---|---|---|---|---|
|5 个孤立尖峰时刻|3.9959|0.6023|1.1741|0.0590|
|5.30 ≤ t < 5.50 s，20 点|1.5069|1.1479|1.3470|1.1361|
|5.50 ≤ t < 5.70 s，20 点|0.1221|0.5327|0.3463|**0.7036**|

在 5.49 s 鲁棒估计仍偏约 1.5434 m/s。它已逐渐相信错误观测，偏差消失时又把真实恢复当作大创新。全段 P95 也容易淹没少于 5% 的危险事件。对照输出，鲁棒法适合稀疏尖峰，不支持用它屏蔽持续打滑。

**独立压力测试，全部为合成，不是制动距离或本车估计。**

- 以种子 0…99 替换单一种子，保持同一轨迹、噪声模型、故障时刻与默认参数；先逐条算 RMSE 再取 100 条均值。含异常全段 EMA / KF / 鲁棒 / 三点后向中值再普通 KF 分别 0.1920 / 0.2168 / 0.1806 / 0.1901；恢复段分别 0.5163 / 0.3363 / 0.6626 / 0.4731。100 次恢复段中鲁棒均差于普通 KF。中值法前两次有效点直用原值。这里只改变噪声，并未覆盖其他故障分布。
- 原脚本按 100 Hz 输入：前 1 s 恒为 4 m/s，t=1 s 突变到 0，首个 ≤0.4 m/s 的时间相对变化点，EMA / KF / 鲁棒为 130 / 60 / 250 ms。换成 0.4 s 线性减至零，三者分别 420 / 390 / 400 ms，原始约 360 ms。阶跃是算法极限试验，不能当实车减速模型。
- 真值恒零，0.70…0.99 s 无效，1.00 s 首个有效读数误为 4，随后全为零。[compare.py:L41-L55](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/compare.py#L41-L55) 在距上个有效点超过 0.25 s 时全部重置成 4；鲁棒版约 220 ms 才回到 ≤0.4。故障后第一点恰好绕过降权。原演示只有 6.70…6.74 s 五个空点，未覆盖该分支。

**建议。** 离线工具保留，新增覆盖率、连续缺测、分段误差、恢复时间、误报与漏报、时间加权误差；不规则采样按点平均会偏向高频段。缺测应单独标记预测可用期，重获先一致性检查，状态无效时禁止控制；保留原始创新供打滑检测。用独立地速对照，按整场划分训练/验证，比较等响应延迟的 EMA、中值、KF 和鲁棒法。只有在实测离群确有收益且不恶化制动/恢复上限时才升级。

### 3.7 多雷达与停车空间

[16207-boards-and-obstacles.md:L34-L46](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-boards-and-obstacles.md#L34-L46)、[procurement.md:L21-L31](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/procurement.md#L21-L31)、[sensor-fusion.md:L3-L9](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/sensor-fusion.md#L3-L9) 把不同设备放到一张表是合理的，但 TFmini-S 是窄束光学测距，VL53L5CX 是分区光学 ToF，LD19 类是单平面扫描，毫米波才是不同射频模态。两种光学设备可能同时受阳光、低反射、玻璃和俯仰影响，不能假设漏检独立并把概率相乘。

- [北醒 2° 全角](https://benewake.com/uploadfiles/2025/04/20250430172017105.pdf) 在 2 m 的几何宽度约 6.98 cm。中央与 10° 旁束中心相距 35.3 cm，空隙约 28 cm；三束不等于覆盖整车。假设安装高 6 cm、下俯 2°，中心约 1.72 m 打地；若看下边沿 3°，约 1.15 m 已可能扫地。名义光斑不是必检区。
- 先用单颗 L5CX 做低速分区提示，目标若是户外前方宽靶，先借窄束实测。比较 A 单开、B 单开、双开与双开但软件单源，区分光学干扰和融合增益。按距离、横向位置、材料、光照、颠簸记录首次可信距离、漏警、每分钟误警、最长盲时和帧龄；整次漏检算失败，不从分位数样本删除。
- 映射到随时间移动的车体扫掠区，补前悬、转弯、车宽、外参误差与帧龄；远读数不清除可信近障，冲突或过期标未知，已触发限制不自动恢复。TTC 只对已关联目标及正接近速度使用。绕障还须证明侧后净空、轨迹可达和终点可停。只有新增传感器在独立路段减少关键漏检、未恶化时限和误报预算，才值得买。

**停车表复核。** [16207-boards-and-obstacles.md:L48-L68](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-boards-and-obstacles.md#L48-L68) 的 11 档速度、三列减速度逐项复算，按表内取整无实质算术错误。例：T=0.10 s，M=0.30 m，a=3 m/s² 时，10 / 20 / 40 km/h 分别需 1.86 / 6.00 / 21.99 m。若 20 km/h 时再假设人和提示多耗 0.5 s，已要 8.78 m，超过 [TFmini-S 对低反射率靶标的 7 m 标称值](https://benewake.com/uploadfiles/2025/04/20250430172017105.pdf)。这不是推荐速度，也不是实测。中位通常只能按未知滑行处理；没有实测减速下界，不能倒算安全极速。

## 04　按严重程度排序的风险清单与失效模式分析

判断按危险后果与现有隔离能力排序，不编造故障概率或 RPN。**阻断**＝相应阶段不得放行；**高**＝引入该功能前关闭；**中**＝影响决策、性能或可复现性。表中置信度指失效机制是否成立，不代表断言此车已发生。E1～E5 见第 9 节。

|编号 / 等级|位置与触发条件|传播后果与证据判断|最小修改与可证伪验收|
|---|---|---|---|
|B1 阻断|[safety.md:L20](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/safety.md#L20)、[16207-upgrade-roadmap.md:L33-L35](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-upgrade-roadmap.md#L33-L35)；原厂断链、接收机单独复位，RT 保持|旧脉宽可持续，或断时中位、重连即恢复；手端不知断链。机制高，本车未知。|E1：记录故障、失联全程和恢复；停发、保持或回中分别判读。未显式重新授权前任何正驱均失败。|
|B2 阻断|[16207-oem-tx-paths.md:L97-L102](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-oem-tx-paths.md#L97-L102)；Xbox 断电、BLE 在线但报告停止或缓存被反复读取|发射板仍在线，合法旧油门被无限转发。手柄恒定时的报告规律未测。高。|E2：只用新到达且属于当前会话的有效报告刷新时限；静置、恒按、冻结都测。若无法区分恒按与冻结，不能持续放行。|
|B3 阻断|[16207-oem-tx-paths.md:L80-L92](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-oem-tx-paths.md#L80-L92)、[safety.md:L18-L19](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/safety.md#L18-L19)；手持 ESP32 挂死、DAC 保持最后值、总线写失败|DAC 在主控消失后仍可能有电；I²C ACK 只证明通信，不证明模拟量正确。高。|E4：独立时基清硬件锁存、断开运行源；测选择器后原板节点和 CH2，不只看 DAC 寄存器。强制保留末值仍须撤驱。|
|B4 阻断|[safety.md:L7-L10](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/safety.md#L7-L10)；看门狗被后台任务或按正确节拍但错误的算法喂狗|定时正确、数值错误可同时成立；若期望与回读均由同一错误指令生成，比较必然通过。高。|E4：冻结输入、保持心跳、保持“合法”正驱。独立观察请求/许可与最终输出；没有第二信息源时注明不能检出，并有独立撤权途径，否则不批准。|
|B5 阻断|[16207-oem-tx-paths.md:L85-L92](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-oem-tx-paths.md#L85-L92)；选择器卡在运行侧、输出短接、参考中位开路、EN 浮动|看门狗和急停即便都清了同一个锁存，也可能都无法撤销油门。共用 SEL 还可能同时失去方向。高。|E3/E4：假负载验证高阻、卡通和失电；优先固有中位偏置，第二截断路径不得依赖同一开关。开路偏移超出无驱区即退回设计。|
|B6 阻断|[wiring.md:L3-L5](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/wiring.md#L3-L5)、[wiring.md:L16](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/wiring.md#L16)；舵机峰值、电池内阻、稳压跌落、USB 或信号线反向供电|接收机、监控和主控可能共复位或半上电；逻辑复位未必使 ESC 断能。高。|E5：分别断每个电源域，测关断轨残压、反向电流、输入电平及复位序列。未供电引脚超限、异常脉冲或锁存恢复均拒绝。|
|B7 阻断|[0004-control-state-machine.md:L11-L19](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/adr/0004-control-state-machine.md#L11-L19)、[safety.md:L10-L23](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/safety.md#L10-L23)；重启时扳机或解锁键一直按住，队列有旧事件|电平式解锁、沿用旧会话或复位释放瞬态可意外起步。高。|每个独立端复位均作废授权，优先异步清锁。E1/E2/E4/E5：打乱上电次序并保持输入，必须先释放、稳定回中、再产生新的确认边沿。|
|B8 阻断|[16207-oem-tx-paths.md:L99-L101](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-oem-tx-paths.md#L99-L101)、[16207-boards-and-obstacles.md:L25-L28](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-boards-and-obstacles.md#L25-L28)；中位只滑行、LT 静止倒车、连续刹车二次触发|“撤正驱”仍可能倒车或冲出安全界；未测电调状态。高。|E1 先识别请求；后续受约束动力台架验证前进、滑行、刹车、回中再推、倒车和失联矩阵。未通过不自动发反向脉冲。|
|B9 接管阻断|[wiring.md:L5-L14](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/wiring.md#L5-L14)、[safety.md:L21](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/safety.md#L21)；S3 死机而 PWM 外设仍持续错误输出|脉宽合法不代表更新。CH1 锁死可甩尾；CH2 若从限油直通原全油门会突然加速。高。|只读期物理不接输出；介入前 E4 模拟持续 PWM，外部超时兜底。CH1 只回可信原路，CH2 独立撤权锁止，不用同一回退策略。|
|H1 高|[16207-boards-and-obstacles.md:L13](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-boards-and-obstacles.md#L13)、[wiring.md:L5](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/wiring.md#L5)；切换两路异相 PWM 或旁听支路短路|可拼出一个超长/残缺脉冲；高阻旁听器损坏仍能拉低原信号。高。|限流、失电高阻并验边沿；两路安全低相窗口切换或重新按完整帧输出。扫全相位与卡高故障，测舵机端而非 SEL。|
|H2 高|[sensor-fusion.md:L5-L9](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/sensor-fusion.md#L5-L9)、[vehicle-control.md:L5-L7](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/vehicle-control.md#L5-L7)；IMU 饱和、雷达冻结、重复值、总线卡住或误判|新收包时间掩盖旧测量；振动可伪造偏航，强光可同时致盲。高。|E5：冻结“看似合理”的值，另测饱和与超时。核对源时钟、FIFO、状态与跨源一致性；不以相同值直接判死。退出稳向，近障未知不清限。|
|H3 高|[16207-upgrade-roadmap.md:L19-L21](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-upgrade-roadmap.md#L19-L21)、[16207-oem-tx-paths.md:L115](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-oem-tx-paths.md#L115)；BLE、ESP-NOW、原控并发，遮挡、图传冻结或重启|同频竞争、近场阻塞、供电噪声形成共因；显示最后一帧不等于车辆停止。高，程度待测。|E5：分组对照丢帧串、尾延迟、有效距离和画面龄。遥测拥塞先丢遥测，视频不可用时靠目视安全停车；不得仅靠画面驾驶。|
|H4 高|[hardware-comparison.md:L14-L18](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/hardware-comparison.md#L14-L18)、[purchases.md:L16-L19](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/purchases.md#L16-L19)；舵保滑移、轮胎松脱、线束卡转向、装载遮挡风扇|机械卡滞或热衰减不会被软件中位消除。二手车磨损未知。|先查轮缘与拉杆、悬挂全压缩、左右极限、紧固与散热；重复静态扫角和负载试验。轮角不可重复或顶死先修机械。|
|M1 中|[compute-budget.md:L7-L18](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/compute-budget.md#L7-L18)、[wiring.md:L7-L16](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/wiring.md#L7-L16)；传感器超预算、GPIO 未预留|平均负载不大也会丢期限；看门狗、急停、方向编码没有完整资源表。高。|冻结引脚/总线/DMA/中断分配、ODR 和失电默认状态，实测最大抖动、栈余量和溢出。|
|M2 中|[compare.py:L41-L66](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/compare.py#L41-L66)、[procurement.md:L14-L32](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/procurement.md#L14-L32)；按整体 RMSE 或器件数量采购|恢复长尾和共同盲区被平均值隐藏。复算置信高。|保留事件级误差，先证明单源不足，再做受控增量采购。|
|M3 中|[0006-mjx-16207-first-car.md:L3-L5](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/adr/0006-mjx-16207-first-car.md#L3-L5)、[hardware-comparison.md:L3](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/hardware-comparison.md#L3)；历史说明优先级冲突|下一位实现者可能按旧状态机自动解锁。文本置信高。|在新的规范索引中列明已作废条款及放行负责人，历史记录不必删除。|

## 05　保护措施是否独立：从最终执行端倒查

> **结论：现有文件提出了独立保护要求，但还没有证据表明存在两条经验证、独立到达执行器的撤权路径。** “两个 MCU”“两个任务”和“两块稳压板”都不是充分条件。

|候选措施与出处|真实覆盖范围|仍然共用或看不见的部分|
|---|---|---|
|[safety.md:L7-L10](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/safety.md#L7-L10) [TPS3431](https://www.ti.com/lit/ds/symlink/tps3431.pdf) / [TPS3430](https://www.ti.com/lit/ds/symlink/tps3430.pdf)|可用独立时基发现缺失心跳；窗口型还可发现过早心跳。|WDO 低脉冲本身不是永久锁定，启动也有例外。错误逻辑仍可合规喂狗；不能由主控自由屏蔽监控。|
|[16207-oem-tx-paths.md:L89-L92](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-oem-tx-paths.md#L89-L92) [TMUX1574 真值表](https://www.ti.com/lit/ds/symlink/tmux1574.pdf#page=24)|供电正常且 EN 低时，SEL 低选 A，高选 B。|EN 高为高阻，断电保护也不导通 A。开关一旦卡通，多个清锁来源仍共用同一末端。|
|[safety.md:L8-L9](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/safety.md#L8-L9) 模拟量/脉宽回读|独立测选择器之后的真实值，可发现断线、错码、卡住及越界。|同一基准漂移、同一算法算错期望、原厂下游失效仍可能漏过；必须定义比较容差和持续时限。|
|[16207-boards-and-obstacles.md:L13](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-boards-and-obstacles.md#L13) [Pololu 2806](https://www.pololu.com/product/2806) / [MCPWM 单次故障动作](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/mcpwm/mcpwm_operator.html)|前者可切换原路，后者可作为芯片内附加抑制。|选择信号一直合法时无法证明源正确；拉低不是中位。芯片内保护仍共用硅片、电源和配置，不能当第二独立控制器。|
|[16207-upgrade-roadmap.md:L19-L21](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-upgrade-roadmap.md#L19-L21) 独立视频、遥测|应用不阻塞时，视频掉线不切断控制程序。|电池、地、安装、天线距离、干扰仍可能共因。若让遥测负责安全许可，它就不再是可选遥测，必须单独定级与验证。|

**要求架构设计者补一张“谁能撤销谁”的图。** 对每一危险输出列：请求来自谁、实际测量点、谁拥有最终使能、失电态、何时撤权、谁可重新授权。对授权节点分别假定卡高、断线、无时钟、欠压；若任一反例仍能维持危险输出，就必须减少权限、加独立隔离或缩小适用范围。

**给出可执行的状态约束。** 安全初态为 LOCKED，禁止正反向动力；本地健康、当次会话新输入、无故障、实际中位稳定后才进入 READY；只有 READY 后新产生的 Xbox 确认边沿进入 RUN。任一必需条件失效都异步撤权、丢弃缓存、清除许可。急停复原不自动解锁，传感器恢复不自动解除已施加的纵向限制。仅可选遥测丢失不撤销人工驾驶；当信号本身不可信时，不能将不可信值重新旁路给执行器。

**复位域不能只在手端实现。** 若车端无法知道手端新会话，或手端无法知道车端恢复，必须在实际能看到故障的端点锁止。若保留两通道 OEM 无法传递新的确认信息，明确承认该路径不能满足要求，而非发明一个 PWM 猜测规则。

**剩余单点。** 即使有输入回读和独立监控，ESC 功率级故障、最终执行器卡死、共用电源/地或断能器件本身失效仍在边界内。信号级“禁用”不能消除功率级导通。若要求覆盖，设计额定适合实际电池、峰值、电感和再生条件的独立断能，保留必要转向供电并验证失电后的滑行；未验证前只做隔离台架，不建议用普通小继电器临时串主电流。

## 06　替代架构与手端模拟接口选择

### 6.1 三个可证伪的候选方案

|方案|驾驶路径|价值与淘汰条件|
|---|---|---|
|A　条件复用，优先试验|Xbox 1914 → 现有 WROOM-32E → 固有中位的受保护模拟接口 → 原发射板及接收机 → 原舵机 / ESC|新增车端逻辑最少。只有 E1 证明原车失联、单端复位及防止未授权恢复都满足安全目标，且 E2～E5 通过才保留。不能只因已经买了原车而继续。|
|B　最短近距架构|Xbox BLE → 车端 BLE 接收/映射 → 独立输出监督 → 舵机 / ESC；S3 先只记录|去掉模拟注入和第二段无线。不再复用原无线，保留机械与执行器。只适合实测距离足够的目视场地；BLE 同源错误、车辆金属遮挡及重启闭锁仍需验证。不要把 S3 同时当唯一驾驶源、估计器和独立裁判。|
|C　可观测数字链路|Xbox → 手端桥 → 有明确输入协议的发射/接收对 → 车端独立许可与脉冲输出 → 原执行器；S3 作为可撤除顾问|选能在车端得到有效性、会话/新鲜性或等效授权证据的组合。若延迟、范围或可靠性要求超过 B，优先此项。手端桥合成合法旧数据仍可能骗过射频，必须保留手端失效控制。|

**我的选择顺序：** 若原车断链和恢复均安全，A 最省拆改；原控不合格而距离短，优先实测 B；需要远一些的稳定目视范围再评 C。若为了保住 A 必须再造一整套安全无线链路，A 已不再最简单。T22、X6FG 解决的是不同的操纵/遥测需求，不能自然满足 Xbox 唯一输入。

**ELRS 不是安全证明。** [官方原生 PWM 文档](https://www.expresslrs.org/hardware/pwm-receivers/) 给出的失效条件是 LQ 降为零或 1 秒未收有效通道包，取先发生者；输出映射和默认值需复核，不能断言总等 1 秒或必定满足本车预算。初始无脉冲、预设中位、有效会话、新鲜 Xbox 报告四者不同。若采用串行接收，另测所选固件的串行失联语义，不能照抄 PWM 文档。与 [0003-elrs-openipc.md:L27-L31](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/adr/0003-elrs-openipc.md#L27-L31) 的四电机旧控制层完全解耦。

### 6.2 原厂模拟输入有没有更好的做法？

有。相较于“开关有电才会选中位”，我更愿意先验证**原板侧一直存在无源中位偏置，运行时才接入受限的驱动源**。它改善高阻和掉电情形，但不是通用接线图，不能解决短路卡通。

1. [16207-oem-tx-paths.md:L62-L76](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-oem-tx-paths.md#L62-L76) 的判型先于选芯片。固定微调并记录档位、电池与方向，断电量阻，离车同时看 L、H、W 电压和波形，按有效采样窗求 r=(W−L)/(H−L)。确认单调、参考是否漂移、负载下源阻抗、采样建立和中位回差。RW3 是微调，不等于主扳机；RW1 编号待核。
2. 若确认为稳定分压，隔开原滑臂，在原板采样侧保留由原参考产生的实测中位 C，等效电阻 R₀；受控驱动源 Vd 经等效串阻 Rs 和失效断开的通路注入。同地、静态、高阻采样近似下 W=(C·Rs+Vd·R₀)/(R₀+Rs)。断开回 C；接通可达跨度被 R₀/(R₀+Rs) 缩小。先求端点余量与故障电流，再验采样瞬态、断线、温漂和开关泄漏。若新分压与原电位器并存会改变负载，不能假定不影响参考。
3. 若 C 落在实测无驱窗口 [N低,N高] 内，要求 min(C−N低,N高−C) 大于参考、负载、量化、测量不确定度、热漂移与切换误差的保守合计。分别测两档及电源上下界。不能用“均值在中间”代替最差余量。若参考扫描、极性翻转、输入不能隔离或保护后跨度不够，放弃这个偏置方案。
4. 固定参考且量程适合，先用[经典 ESP32 的 GPIO25/26 双 8 位 DAC](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/peripherals/dac.html) 在假负载验证转向。0.6 V/3.3 V 的假设仅约 46 个理想间隔，12 位约 745；实际有效台阶由整条链路最差环节决定。若确有量化瓶颈再选 [MCP4728](https://www.microchip.com/en-us/product/MCP4728)，运行不写非易失油门值；核实 LDAC、上拉、输出建立与回读。
5. 若比例输入且等效阻抗重要，优先比较 [MCP4251](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/22060b.pdf#page=2) 与参考跟随方案。双路 257 个位置、易失上电中点不等于无驱动，必须核端子电压、电流、滑臂电阻及总负载。扫描输入不能只看万用表均值。机械舵机拉扳机可能断电卡住，PWM+RC 有纹波和建立延迟，未知焊盘不当教练口；三者不作为首选。

### 6.3 三条链路的物理分工

- **驾驶**只传真实请求。手柄端使用 [Bluepad32 的 1914 支持表](https://github.com/ricardoquesada/bluepad32/blob/main/docs/supported_gamepads.md) 或 [NimBLE 实例](https://github.com/asukiaaa/esp32-client-for-xbox-controller-with-nim-ble) 中一套，记录固件并校验报告时间；Bluepad32 对该型号列出 v5.15 及以上。不要将“能配对”视作通过恒按新鲜性试验。
- **图传**先选成套 5.8 GHz 一体机和接收屏，独立稳压支路，测电机噪声、热点、安装遮挡、屏幕延迟和断流恢复。屏幕显示旧帧时驾驶员应能识别；没有失效提示且无法同时目视时不开展该驾驶模式。
- **遥测**先本地记录再限速广播。优先单独地面接收器，不让手持 BLE 任务同步等无线回传。[乐鑫共存表](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-guides/coexist.html) 对经典 ESP32 的 ESP-NOW 接收有 STA 条件，片内调度不会协调旁边原厂发射机。先测原控，再加 BLE、图传、遥测，最后全开；随机化次序区分电量和温升。必要时另选链路，保留日志而非牺牲控制。
- **辅助**先只读；S3 可提出有限的 Δδ，独立端按驾驶输入、有效范围、变化率和会话检查，不能直接输出任意油门。若未来引入限油，必须锁住故障后的权限状态，不能简单取两个 PWM 中的较小值。

## 07　硬件与成本比较

价格口径：人民币。[purchases.md:L5-L19](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/purchases.md#L5-L19) 的 ESP-WROOM-32E ¥21.33、杜邦线 ¥8.87 合计 ¥30.20 是购物车口径，二手车 ¥250 为议价，手柄已有，均不当作已核销总成本。下列设备价格引用 [procurement.md:L3-L25](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/procurement.md#L3-L25)、[0003-elrs-openipc.md:L70-L76](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/adr/0003-elrs-openipc.md#L70-L76) 的历史线索；其余为本次建议的**预算预留**而非商家现价或已确认能买到的报价。工具、备用件、电池、运费及独立大电流断能若需要另核。不要用杜邦线作为车上长期接插件。

|阶段或路线|新增估算 / 依据|购买决策与隐藏成本|
|---|---|---|
|现在：P0|借用仪器，探测与线束预留 ¥20–60|优先万用表、合适的示波器/高阻探头、绝缘探针、转接线、假负载与固定治具。逻辑分析仪不能证明模拟过冲或跌落。无法借到示波器先不接油门。|
|A 的接口小样|分压/保护/锁存/监控预留 ¥30–90，DAC 或数字电位器 ¥0–50，板与连接 ¥20–50，合计 ¥50–190|先一轴假负载。若需车端独立授权或第二断能，另计，不能把该小样价当安全整套价。|
|B 的近距桥|复用现有 ESP32，适配/输出监督/电源与接插件合计预留 ¥50–160|比 A 少模拟标定，多了车端输出失效责任。若需独立硬件隔离同样另核。|
|C 的数字链路|旧 ADR 的收发对 ¥150–350，加车端输出监督/供电预留 ¥50–160，约 ¥200–510|假定复用手端板，不含特殊转接和独立断能。最终以协议、重连和时间试验决定，非先行采购。|
|车载只读研究套件|S3 ¥25–60、BMI270 ¥20–60、有方向轮速 ¥10–40、配电/固定/电平适配 ¥35–90，共预留 ¥90–250|先借用或买一套；若已计入路线接口，公共配电去重。测空间和满载温升再选稳压，不靠标称 5 V/3 A。|
|视频、遥测|模拟视频和独立屏预留 ¥150–350；额外遥测接收板 ¥20–60|这两项独立核价，先确认终端、天线、供电和散热。与历史 OpenIPC ¥400–700 的接收范围并不完全等价。|
|近场试验|VL53L1X ¥17.7–19；VL53L5CX ¥42.49–78|若目标是区域提示，优先借或买一颗 L5CX；若只需单点近距教学才选 L1X。|
|远距/扫描/毫米波|TFmini-S 一颗 ¥296–347，三颗 ¥888–1041；L5CX 加一颗 TFmini-S 约 ¥338–425；扫描模块约 ¥399–432；IWRL6432BOOST 约 ¥1462|先不买。三束价格已高于扫描候选，仍有盲区；扫描模块也不能覆盖所有高度。毫米波评估板不是成品防撞器。|

**成本决策：** 在尚未确认 OEM 行为时，建议增量支出只限第一行。不要同时采购三个候选链路，也不要把架构 A 的低小样价与架构 C 的完整收发对比较后直接决策。勘验发现必须额外购买独立安全控制与车端截断时，先重算三案总成本。

## 08　修改后的实施路线

|阶段|允许动作|退出证据 / 失败时去向|
|---|---|---|
|P0a 先做淘汰试验|先测原厂失联及重连；同步确认 Xbox 恒按报告。|E1、E2 有原始记录。原控不合格直接评 B/C，手柄无法提供可信新鲜性则所有方案暂停。|
|P0b 无动力闭合安全链|只在入选接口上做中位、锁存、断电、错误喂狗和外设冻结。|E3～E5，补足原理图、故障传播图、时序和失电态。任何未解释的正驱脉冲都返回设计。|
|P1a 受约束动力台架|通过前两关后才在可靠固定、防护和独立断能下短时低幅验证。|同步测实际撤驱、反向逻辑与恢复。无动力只证明命令，不能证明实际扭矩或制动。|
|P1b 低速目视|先在隔离、留足逃逸空间且能限制能量的场地建立人工基线。|同一进场速度分路面、电量、载荷测滑行和刹停，复核安全包络后才扩大范围。不可用油门百分比代替车速。|
|P2 / P3 被动功能|先加只读日志和同步真值，视频、遥测逐项加装。|与原车对照，实测方向响应、复位、供电和最差时延未越界。可选功能失败即移除。|
|P4 稳向|先离线、再影子、最后仅 CH1 小幅修正。|同路段左右对照，减少偏摆且不增加反向摆动、延迟和接管冲突。否则退回只读。|
|P5 / P6 研究|分区提示 → 单源与多源对照 → 打滑研究 → 单独复审纵向或绕障。|须有独立地速、目标首检下界、停车上界、执行授权和降级证据；不合格停在提示。|

## 09　最优先的五项实验

**以下五项均先物理隔离牵引动力，不以人员拦车、实际碰撞或高速断链验证。** 电源域未核实时仅在等效负载或独立台架工作。每项先做每条件至少 10 次筛查，随机相位、记录失败，不将零失败视作认证。即使独立同分布，10 次零失败的一侧 95% 故障概率上界仍约 25.9%（1−0.05^(1/10)）。对尾延迟另做长时间记录并注明样本数。

### E1　原厂 R30 / E45A 接口与带油门重连：最先决定是否保留原链路

拍板号、接插件方向和基线接线。核实供电与信号参考后，牵引断开，舵机安全隔离，用可辨识的小幅非中位输入记录 CH1、CH2、接收供电、事件标记。分别测试关原控、受控失去信号、仅接收机重启、仅电调逻辑重启、先车后手和先手后车。**重点保持手柄或等效原始请求非零直到链路恢复。** 若不能独立供电或不能安全隔离，标为未测，不临时并接两路电源。

判据：记录最后有效脉冲、首个非驱动状态、失联期间全部行为和首次恢复。任何保持旧驱动、恢复即带油门、无法辨识失联或时限超预算均不准按原 A 方案放行；无脉冲时电调真实反应另留 P1a 验证。

### E2　Xbox 新鲜性、缓存与解锁

只接现有手柄和 ESP32。记录手柄/库版本、控制器标识、连接代次、真实报告回调时刻与原始轴值，和应用读取时刻分开。分别静置、恒定半按、左右恒定、快速操作、应用消费暂停、关手柄、带 RT 或按住解锁键回连。比较接收间隔与处理排队年龄。

判据：重复读缓存不续期，积压的旧事件不能作为新授权；健康报告最大间隔加抖动与下游时间必须能放入停车预算。若无可靠周期报告或等效新鲜性证据，不调长超时掩盖问题。

### E3　T3B 比例、扫描与中位容差

原车断动力，完成 [16207-oem-tx-measurements.csv:L1-L49](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-oem-tx-measurements.csv#L1-L49) 的 48 行，附两档、微调、参考端与滑臂同步波形，另测电池变化与两侧回位。先无侵入测量，再在等效负载模拟供电缺失、切换高阻与中位源开路；只有验证后才单路接转向。记录实际原板输入及接收端输出，求最小可重复台阶与无驱窗口。

判据：中位最差误差小于剩余边界，输入单调且无削顶、切换无越界。发现扫描、参考不稳、未知负电位或源阻抗不匹配就停止固定 DAC 路线；不能由空表直接定料。

### E4　故障监督台架：故意让心跳“看起来正常”

在假负载上对照正常与故障：控制任务停止但定时输出继续；应用更新停止而喂狗仍正常；DAC 保持原值或回读错误；选择器失电/运行侧卡通；S3 等效 PWM 持续、相位错开或卡高。记录 WDI、WDO、锁存、选择器后电压/完整脉宽及下游输出。

判据：每项明确哪一条独立路径最终撤权及最大时间。心跳正确仍能稳定输出与真实请求矛盾的油门，或 WDO 释放后自动回 RUN，均为阻断；不能用“已复位”代替实际波形。

### E5　电源、通信和传感器共因

用受限电源与可控等效负载先验证；逐项改变手端 USB、枪控电池、车端 BEC、S3 稳压及外设上电次序，模拟舵机/视频负载阶跃。测各轨最低值、反灌和启动状态。依次加入 BLE、原控、遥测、图传；在记录器中注入旧帧、相同合法值、总线超时、IMU 饱和、视频冻结，比较全开与单开。

判据：原控制不受旁听板掉电影响、无超额反向电流、无意外授权、无过期数据继续参与控制。任何超过预先定义的驱动撤销预算、信号毛刺或未解释复位均停止。无设备的阶段先用记录回放和假负载；真实无线、热和负载测试仍须装机后重做。

**统一证据包。** 保存样机与板号、固件和参数版本、连接图、输入序列、供电和温度、原始波形/视频、时基对齐误差、每次起止事件、成功与失败次数、P50/P95/P99/实测最大值、丢帧串、超期与恢复行为。用同一采集时基或公共同步标记，不能直接相减两台未同步主机的时间戳。实测最大不是理论最坏值，样本不足不报高分位承诺。

## 10　补充文献、数据手册、开源项目及证据边界

### 10.1 对仓库九项书目的独立核查

依据 [literature.md:L5-L17](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/literature.md#L5-L17) 和 [references.md:L1-L107](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6c6fd16b3054ac45f1584219d3ab17da6d/docs/16207-research/references.md#L1-L107) 分辨来源层次。下列核查只说明可借鉴的方法，不使任何本车项目自动通过。

|研究入口|本次核查及对本车的影响|
|---|---|
|[Ek 等，Chalmers，2015，§2.1–2.2](https://publications.lib.chalmers.se/records/fulltext/219292/219292.pdf#page=14)|从可检索正文片段核对 1:43 dNaNo、Perfex KT-18、Arduino 和 TLC5620CN。证明模拟替代有先例，不能把该电压复制给 T3B。原 PDF 直开受限。|
|[Kos 等，2025，§IV 表 II](https://static1.squarespace.com/static/60227ff9e856a911d792159c/t/68c99689f025cd379cadf3a5/1758041737102/Id_32.pdf#page=4)|可读论文，支持分离通信、舵机和测量延迟。不同车辆、机构和时基，不移植具体数字。|
|[Corno 等，ACC 2015](https://re.public.polimi.it/handle/11311/984513)|机构摘要支持四驱模型车分层滑移与横向控制；全文受限，未独立确认图 3–4、100 Hz 或具体工况。|
|[Romijn 等，IFAC 2017](https://laris.univ-angers.fr/_resource/IFAC2017/IFAC_Paper_2235.pdf)|正文有左右电机与转向模型，支持做定角变速辨识；其差动执行能力不能假定本车具备。|
|[Baumann 等，ForzaETH](https://arxiv.org/abs/2403.11784) · [系统辨识仓库](https://github.com/ForzaETH/On-Track-SysID)|核对公开论文入口和开源项目，适合借用辨识流程；未把图号、查表参数当作本车证据。|
|[Müller 等，微型飞行器避障](https://arxiv.org/abs/2208.12624)|公开论文入口支持小型平台深度感知方向。未独立验证仓库所列全部图片与微秒级耗时；不是地面车制动验证。|
|[Duran-Martin 等，ICML 2024](https://proceedings.mlr.press/v235/duran-martin24a.html) · [IMQ 原文](https://arxiv.org/pdf/2405.05646#page=4)|核对权重形式与固定尺度假设；本次进一步用仓库 CSV 及新合成试验检验其边界。|
|[Oeltjen 等，2025，滑移与摩擦估计](https://arxiv.org/abs/2509.15423)|检索摘要描述 IMU、LiDAR 和控制动作；不将单束到目标距离替换为完整运动参考。|
|[Evans 等，F1TENTH 综述](https://arxiv.org/abs/2402.18558)|公开书目与摘要支持任务划分。综述不是一项 MJX 16207 的性能试验。|

### 10.2 另行检索及优先发给设计者的资料

- [Baars、Hellendoorn 与 Alirezaei，2021](https://doi.org/10.1109/TVT.2021.3085503)：1:10 实车与非线性单轨模型，适合作为“低侧滑近似何时失效”的进阶阅读。不是当前阶段上复杂控制器的理由。
- [Arduino 赛车模拟器遥控实车模案例](https://blog.arduino.cc/2025/04/08/using-a-racing-sim-rig-with-a-real-rc-car/)、[Negative-Zero 双端遥控开源案例](https://github.com/Negative-Zero/RC_Transmitter_Receiver)、[Xbox 1914 BLE 项目](https://github.com/asukiaaa/esp32-client-for-xbox-controller-with-nim-ble)：分别参考操纵输入转换、收发与输出分工、手柄接入。仅审阅公开说明，不作安全背书。
- [Bosch BMI270 原始数据表](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.PDF#page=30) 与 [官方 SensorAPI](https://github.com/boschsensortec/BMI270_SensorAPI)：核对真实 ODR、滤波、FIFO 和初始化。与 [ESP-IDF 的 MCPWM 故障模式](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/mcpwm/mcpwm_operator.html) 一起读，区分芯片内辅助和系统外部撤权。
- [ST UM2884](https://www.st.com/resource/en/user_manual/um2884-a-guide-to-using-the-vl53l5cx-multizone-timeofflight-ranging-sensor-with-a-wide-field-of-view-ultra-lite-driver-uld-stmicroelectronics.pdf#page=8) 与 [UM2887](https://www.st.com/resource/en/user_manual/um2887-a-software-integration-guide-to-implement-the-ultra-light-driver-of-the-vl53l5cx-timeofflight-8-x-8-multizone-ranging-sensor-with-wide-field-of-view-stmicroelectronics.pdf#page=4)：前者决定数据如何产生，后者决定读出多少字节；两者都不能单独给出整车时延。对照 [S3 I²C](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/i2c.html)。
- [TI 窗口狗](https://www.ti.com/lit/ds/symlink/tps3430.pdf)、[普通看门狗](https://www.ti.com/lit/ds/symlink/tps3431.pdf)、[模拟开关](https://www.ti.com/lit/ds/symlink/tmux1574.pdf#page=24)、[ELRS 原生 PWM](https://www.expresslrs.org/hardware/pwm-receivers/)：优先读启动、停用、失电、默认输出与恢复条款，而不是只看正常模式性能。
- 16207 原手册首选站点本次未直接访问成功，采用同型号公开镜像交叉核对。未取得本车照片、各视频逐帧原件、授权论文全文全集或实时商家结算信息；不把仓库内标注的“已核实”自动提升为本次独立验证。

## 如果由我从零设计

我会先把原车做成**可测量的基准车**，而不是先把它做成无人车。第一天只回答两个问题：原接收机失联时怎样撤驱动，带着原油门重新连上时会不会自己走；Xbox 恒按时能否证明每次读到的确实是新报告。前一个问题决定原厂链路去留，后一个决定所有路线能不能成立。

若原系统确实满足边界，选择受保护的模拟注入，固有中位、一次明确授权、单一驾驶源，原车端尽量不动。若不能证明恢复锁止，我不会为了复用一块便宜的原板再造一套复杂旁路：近距先试 BLE 直达独立车端控制板，需要更远和明确失联信息才用合适的数字收发对。无论哪条链路，驾驶者给请求，监督电路只拥有否决权，S3 不拥有无限制输出权。

驾驶可靠后，再加可拔除的图传和遥测、S3、BMI270、方向轮速及俯拍标定。最早交付的辅助是能被驾驶员随时覆盖的轻微偏航阻尼，不是主动刹车。用真实记录决定是否需要鲁棒估计，用实际漏检决定是否需要第二种传感器。**如果拿不到独立地速，交付疑似打滑提示；如果证明不了车能在看得见的距离内停住，交付提示，不交付自动避障。** 这比把一个尚未证明能安全停下来的平台做得更复杂，更符合驾驶需求。

### 给架构设计 AI 的下一版交付清单

1. 逐条回应 B1～B9：采用、拒绝或待测；写出依据、责任端、测点、失败动作、最坏时限和复测条件。未知值保留待测，不用其他车型填空。
2. 给出端到端权限图、各端复位与重连状态机、原厂路径淘汰条件；说明哪些异常在现有信号上不可观测。
3. 附带电源域与反灌路径、执行端真实默认态、GPIO/定时器/总线表、三条延迟预算和五项实验记录模板。未通过的功能保持物理禁用。
4. 把“记录、估计、建议、介入”分别标注权限。采购清单只随实验结论升级，不随算法愿景升级。

---

**评审与撰写：ChatGPT（OpenAI）**  
独立技术评审意见 · 基于指定公开提交、外部资料和离线复算 · 不替代实车测试或安全认证。
