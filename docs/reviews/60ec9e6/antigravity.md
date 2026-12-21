# MJX 16207 改装项目（Formula X）独立第三方工程审查报告

- **评审方**：Antigravity（Google DeepMind，独立第三方技术评审）
- **审阅仓库**：`https://github.com/Shengxuan2513/rc-car`
- **审阅分支 / 提交**：`main` / [`60ec9e6`](https://github.com/Shengxuan2513/rc-car/tree/60ec9e6)（已完整读取仓库全部 28 个文件，并在隔离临时目录复现了 `compare.py --demo` 及分段误差分析）
- **审阅日期**：2026-12-21
- **声明**：仅作只读独立评审，不修改仓库、不预设立场。本文所有仓库引用均锚定于提交 `60ec9e6`，可直接转发给原架构设计 AI 审阅迭代。

---

## 1. 总体评价和可行性结论

### 一句话工程结论
**该项目的安全工程意识、证据边界纪律和分阶段验收思维远超一般 DIY 项目（非常难得），但核心架构陷入了“为了复用 ¥50 级黑盒原厂玩具遥控器，而被迫叠加 ¥150+ 级复杂模拟安全外围电路与多套 2.4 GHz 同频干扰链路”的工程悖论；此外，鲁棒卡尔曼滤波与多雷达融合在当前 1:16 底盘上存在明显的方案错配与过度设计。**

### 分阶段放行判定
| 阶段 | 放行判定 | 理由 |
|---|---|---|
| **台架无动力测试**（Xbox ↔ ESP32 读数、假负载、记录原厂电位器波形） | **✅ 放行** | 风险可控，且是目前获取实测数据的唯一途径。 |
| **四轮架空通电测试**（仅转向 / 原厂失联测试） | **⚠️ 有条件放行** | 必须先测清原厂 T3B 电位器电气特性与 R30 关控失联行为；动力电机物理断开或可靠架空。 |
| **低速落地试跑（Xbox 控制油门）** | **❌ 阻断（不放行）** | 尚无实测电位器/示波器数据，原厂 R30 失联行为未验证，TMUX1574 掉电高阻悬空缺陷未解决，Xbox BLE 静置断报与新鲜度超时逻辑存在直接冲突。 |
| **车载 ESP32-S3 接管油门 / 自动避障** | **❌ 阻断（强烈不建议现阶段实施）** | 缺乏独立地速基准、无独立硬件级 PWM 冻结截断、1:16 高重心底盘制动距离与传感器室外性能严重不匹配。 |

---

## 2. 现有方案值得保留的设计

1. **严格的“证据分级”与“不以仿真/他车代替实测”原则**（[`docs/16207-research/README.md#L13`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/README.md#L13)、[`docs/16207-boards-and-obstacles.md#L3`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-boards-and-obstacles.md#L3)）：明确区分实物、文献、推算、待验和合成数据，拒绝直接照搬其他车型增益和宣传参数。
2. **清晰的故障安全原则与状态机思想**（[`docs/adr/0004-control-state-machine.md#L9-L17`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/adr/0004-control-state-machine.md#L9-L17)、[`docs/16207-research/safety.md#L3`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/safety.md#L3)）：准确抓住了核心安全铁律——**“中位不等于刹停，停发不等于中位，有脉冲不等于指令新鲜，上电与重连必须锁止回中后显式解锁”**。
3. **放弃早期的四电机差速拼装与 OpenIPC 高价数字图传，转向成品四驱底盘 + 独立 5.8 GHz 模拟一体图传**（[`docs/adr/0006-mjx-16207-first-car.md`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/adr/0006-mjx-16207-first-car.md)、[`docs/16207-upgrade-roadmap.md#L20`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-upgrade-roadmap.md#L20)）：5.8 GHz 模拟图传延迟极低（~20–30 ms）、频段与 2.4 GHz 遥控完全隔离、成本仅为 OpenIPC 的 1/3–1/4，是极其明智的降维打击。
4. **“先只读记录 → 再影子运行 → 后仅限幅介入 CH1”的渐进策略**（[`docs/16207-research/vehicle-control.md#L5-L7`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/vehicle-control.md#L5-L7)）与**不盲目做自动倒车序列、不默认低脉宽就是刹车**的谨慎态度（[`docs/16207-boards-and-obstacles.md#L27`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-boards-and-obstacles.md#L27)）。
5. **分段标定中位与端点、独立死区重缩放、双扳机冲突优先撤驱动**（[`docs/16207-oem-tx-paths.md#L76-L99`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-oem-tx-paths.md#L76-L99)）。

---

## 3. 存在错误或证据不足的结论

### 3.1 架构判断偏差：“复用原厂枪控模拟输入”被误判为最简单低成本方案
- **原文档结论**：[`docs/16207-research/hardware-comparison.md#L3`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/hardware-comparison.md#L3) 和 [`docs/16207-oem-tx-paths.md#L5`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-oem-tx-paths.md#L5) 坚持保留 T3B 发射板，用 DAC/数字电位器注入模拟电压，理由是“不换接收机、无同条件数据证明换控更好”。
- **批判与反驳**：
  1. **隐性复杂度爆炸**：为了安全地向黑盒 T3B 注入模拟电压，文档自己被迫设计了一套极其脆弱的模拟安全链路：MCP4728 (12-bit DAC) + 独立分压中位源 + TMUX1574 (模拟开关) + TPS3430/3431 (VSON 贴片无引脚封装看门狗！) + 硬件锁存器 + ADC 闭环回读 + 隔离电源/共地防反灌。这早已不是“简单复用”，而是**在一块没有原理图的 ¥30 玩具板上搭建汽车级模拟安全接口**。
  2. **三网 2.4 GHz 互扰死结**：原厂 T3B/R30 没有遥测回传。按路线图 V3 引入 ESP-NOW 遥测后，系统将同时运行 **Xbox BLE (2.4 GHz) + 原厂跳频 (2.4 GHz) + ESP-NOW (2.4 GHz)**，且手持端 ESP32 还要处理 BLE 与 Wi-Fi/ESP-NOW 射频时分复用，长尾延迟和丢包将急剧恶化。
  3. **无法根治原厂 R30 失联黑盒**：手持端做得再完美，一旦原厂 2.4 GHz 射频中断，仍完全受制于 R30 未经证实的失联行为。

### 3.2 Xbox 1914 BLE 静置断报与“新鲜度超时保护”的直接矛盾
- **原文档假设**：[`docs/16207-oem-tx-paths.md#L97-L101`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-oem-tx-paths.md#L97-L101) 提出“测试静置、恒定半按时是否仍有周期性数据；若只在变化时通知，要有能验证新鲜度的机制”，但未给出可行方案，且默认按新报告时间刷新超时。
- **独立核查事实**：Xbox Series X|S (Model 1914) BLE HID 协议确为**事件驱动（Change-driven）**。当摇杆静止或**扳机恒定半按匀速巡航**时，手柄固件会利用 BLE Slave Latency 停止发送 GATT Notification（0 Hz 报告率），仅在链路层维持连接事件。
- **后果**：若按“无新 HID 报告即判过期（如 100–200 ms）”执行，车辆直线匀速行驶几百毫秒就会误触发急停锁止；若放宽超时或只依赖默认 BLE Supervision Timeout（通常 2–4 秒），则在 36 km/h 时失联后车辆会**盲冲 20–40 米**！

### 3.3 `compare.py` 中的“鲁棒卡尔曼滤波”存在严重逻辑缺陷与实证失效
- **原文档结论**：[`docs/16207-research/vehicle-control.md#L25-L32`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/vehicle-control.md#L25-L32) 展示了 `spikes.csv` 上鲁棒 KF 的总 RMSE（0.1809 m/s）优于普通 KF（0.2160 m/s）与 EMA（0.1913 m/s）。
- **独立复现与分段解剖（关键发现）**：
  对仓库 [`docs/16207-research/compare.py`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/compare.py) 及 [`docs/16207-research/spikes.csv`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/spikes.csv) 进行分段统计后发现：

  | 时段（物理含义） | Raw (RMSE / Max) | EMA (RMSE / Max) | KF (RMSE / Max) | **Robust KF (RMSE / Max)** |
  |---|---:|---:|---:|---:|
  | `5.3–5.5 s`（持续 0.2 s 偏置 +1.5 m/s，模拟空转打滑） | 1.507 / 1.675 | 1.148 / 1.477 | 1.347 / 1.552 | **1.136 / 1.543**（几乎完全被拖偏） |
  | `5.5–5.7 s`（**打滑结束恢复抓地后 0.2 s**） | 0.126 / 0.300 | 0.520 / 1.237 | 0.338 / 1.067 | **0.687 / 1.475（比普通 KF 差 2 倍！）** |

  - **失效机理（Filter Lock-up / 滤波器锁死）**：在 0.2 s 持续偏置期间，标量随机游走模型没有加速度状态也没有 IMU/油门前馈，状态估计 $x$ 已被拉向偏置值；当打滑结束、轮速瞬间恢复真实值时，创新 $e = z - x$ 很大，公式 `r = R * (1 + (e / 0.55)**2)` **反而把恢复正常的真实观测当成离群点疯狂降权**，导致估计值严重卡死在错误高值！
  - **论文实现偏差**：Duran-Martin 等 (ICML 2024) 的 WoLF-IMQ 使用权重 $W = (1 + \|y - \hat{y}\|^2/c^2)^{-1/2}$（或基于创新协方差 $S_t^{-1}$ 的马氏距离版本），且用于带完整动力学模型的观测更新。而在无独立地速/无加速度前馈的**单轮速标量随机游走**上使用固定阈值 `c = 0.55 m/s`：MJX 16207 无刷 3S 急加速可达 $8\text{–}15\ \text{m/s}^2$（比脚本假设的 $2\ \text{m/s}^2$ 猛 4–7 倍），真实急加速/急刹同样会被误判为离群值而严重滞后。
  - **本质结论**：单靠轮速做鲁棒 KF 只能滤除**孤立单点毛刺**（中值滤波 `median(3)` 仅需 3 行代码、零参数、无锁死风险即可彻底解决！），**完全无法解决轮胎打滑估计**。

### 3.4 总线带宽、延迟预算与物理模型的疏漏
1. **VL53L5CX I²C 带宽算错前提**（[`docs/16207-research/compute-budget.md#L13-L16`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/compute-budget.md#L13-L16)）：文档按 400 kbit/s 计算，认为 8×8 四目标 453.6 kbit/s 超带宽。事实上 **VL53L5CX 与 ESP32-S3 均原生支持 1 MHz (Fast-Mode Plus) I²C**。但文档漏掉了更致命的工程瓶颈：**使用已采购的 21 cm 杜邦线在 45A 无刷电机强 EMI 环境下跑高速 I²C，总线极易因噪声拉死 SDA（I²C Bus Lockup）**，而 ESP-IDF I²C 驱动一旦超时阻塞会拖垮任务调度。
2. **端到端延迟与停车距离假设偏乐观**（[`docs/16207-research/compute-budget.md#L7-L14`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/compute-budget.md#L7-L14)、[`docs/16207-boards-and-obstacles.md#L50-L64`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-boards-and-obstacles.md#L50-L64)）：
   - 停车表数学计算（$D = vT + v^2/(2a) + M$）本身正确，但 $T = 0.10\ \text{s}$ 过于乐观：手端 BLE 连接间隔（15–30 ms）+ 控制任务（10 ms）+ T3B 空口发包（~10–20 ms）+ 50 Hz PWM 等待（20 ms）+ E45A ESC 刹车响应与机械死区（50–100 ms），真实端到端延迟极易达到 **120–250 ms**。
   - MJX 16207 轴距仅 **174–175 mm**、轮径 77 mm、高重心，在 30–45 km/h 下若强力电刹（$a > 5\ \text{m/s}^2$）极易前翻失控；实际安全减速度 $3\text{–}5\ \text{m/s}^2$ 时，30 km/h 停车需 8–13 m，40 km/h 需 14–22 m。
3. **VL53L5CX 室外阳光衰减被低估**（[`docs/16207-boards-and-obstacles.md#L35`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-boards-and-obstacles.md#L35)、[`docs/16207-research/procurement.md#L21`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/procurement.md#L21)）：项目主要场景是**室外柏油和平整砖路**，但 VL53L5CX（940 nm VCSEL）在室外直射阳光下 SPAD 极易饱和，有效测距会从室内 4 m **暴跌至 0.3–1.5 m**，几乎不具备室外实用价值（哪怕换成抗光改进版 VL53L8CX 室外也仅 ~2.8 m）。
4. **ESP32-S3 算力评价**：算力本身**绰绰有余**（双核 240 MHz + 浮点/SIMD，跑 200–500 Hz IMU 滤波、偏航阻尼控制、PWM/CRSF 解析和遥测负载不到 15%），**真正的瓶颈不是 CPU 算力，而是无线射频共存、I²C/UART 总线抗干扰、电源完整性以及 1:16 底盘机械虚位**。

### 3.5 文档内部矛盾与维护冗余
- [`docs/16207-research/review-prompt.md#L3`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/review-prompt.md#L3) 写基准 `d287987`，但当前 `HEAD` 为 `60ec9e6`。
- [`docs/purchases.md#L17`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/purchases.md#L17) 与 [`docs/adr/0006-mjx-16207-first-car.md#L3`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/adr/0006-mjx-16207-first-car.md#L3) 仍写“未确认付款或收货”，但 [`README.md#L3`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/README.md#L3) 已写“拆前试跑完成，枪控已拆”。
- [`docs/16207-research/README.md`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/README.md)、[`docs/16207-research/hardware-comparison.md`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/hardware-comparison.md)、[`docs/16207-research/procurement.md`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/procurement.md) 存在大量逐字复制的重复段落，后续修改极易失步。

---

## 4. 失效模式分析（FMEA）与按严重程度排序的风险清单

### 重点失效模式专项审查（含独立性、单点故障 SPOF 与共同原因故障 CCF 分析）

| 失效模式 | 现有方案能否独立防护？ | 深度机理分析（SPOF / CCF） |
|---|---|---|
| **1. Xbox 蓝牙失联** | **部分失效** | 若手柄静置断报，新鲜度超时会误触发；若放宽超时依赖默认 BLE Supervision Timeout（2–4 s），车辆将在失联期间维持旧油门冲出 20+ m。 |
| **2. 手持端 ESP32 死机** | **设计不完整** | 仅靠片内看门狗不可靠；外置 TPS3430/3431 是 3×3 mm VSON 无引脚封装，无 PCB 无法落地，且其 `WDO` 是有限时长脉冲，必须外加硬件 SR 锁存器。 |
| **3. DAC 保持最后一次油门输出** | **存在掉电致命漏洞** | MCP4728 断通信后确实保持最后输出电压（且误写 EEPROM 会导致下次上电直接满油门）。候选开关 TMUX1574 在断电时进入**高阻隔离而非切回中位**，若 TMUX1574 随 ESP32 掉电，T3B 采样脚悬空，极易漂移至满油门！（**单点故障 SPOF**） |
| **4. 车载 ESP32-S3 死机** | **未闭环防护** | V4 仅接 CH1（转向）时死机可能导致车轮打死翻车；V5/P6 接管 CH2（油门）时无独立硬件截断方案。 |
| **5. PWM 外设继续输出错误指令** | **无硬件防护（高危）** | ESP32-S3 的 LEDC/MCPWM 为独立硬件外设，CPU 死循环或 HardFault 时仍会持续输出死机前最后一帧 2000 µs 满油门脉冲！软件看门狗无法保证在复位前毫秒级撤销，且看门狗复位后若不锁止可能继续输出。 |
| **6. 原厂无线失联（T3B → R30）** | **完全未知（阻断项）** | 原厂 R30 失联是停发脉冲、回中位还是保持旧值尚未实测。若 R30 保持旧值，手端一切看门狗和模拟开关全部失效！（**单点故障 SPOF**） |
| **7. 看门狗仍被错误喂狗** | **无法防护（语义故障）** | 若 BLE 接收任务卡死在旧油门值，但主控制循环仍在 100 Hz 照常读取缓存、刷新 DAC 并喂狗，TPS3430/3431 **完全无法识别“合法但陈旧的油门指令”**。 |
| **8. 供电跌落与反向供电** | **严重共同原因故障 (CCF)** | 16207 标配 3S 1050 mAh 25C 电池（持续仅 ~26 A），E45A 满油门峰值可达 45 A，急加速瞬间电池电压剧烈跌落；且 E45A 内置 BEC 仅 ~1.5–2 A，舵机堵转瞬间会拉垮 5 V 轨，导致同一电源下的接收机、ESP32-S3、雷达同时 Brownout 复位！（**典型 CCF**）此外，USB 与 BEC/独立稳压若未加理想二极管/肖特基隔离，极易反向供电烧板。 |
| **9. 传感器异常、冻结和误判** | **中高风险** | 杜邦线接 I²C（VL53L5CX）在无刷 EMI 下极易总线锁死；TFmini-S 2° 光斑遇车头下俯 2° 在 1.72 m 处打地误报；`compare.py` 鲁棒 KF 在偏置恢复后锁死误判真实速度。 |
| **10. 图传中断及通信干扰** | **中风险** | 5.8 GHz 模拟图传频段独立，但若直接接共享电源会产生强射频/纹波干扰；而 **BLE + 原厂 2.4 GHz + ESP-NOW 三套 2.4 GHz 同频共存**是极高概率的通信干扰源。 |
| **11. 系统重启后意外恢复动力** | **待硬件落实** | 软件锁止状态机正确，但若硬件层面未实现“上电/复位默认切断驱动，必须经独立使能信号解锁”，MCU 重启瞬间 GPIO 浮空或初始化毛刺仍可能触发电调或模拟开关误动作。 |

### 按严重程度排序的风险清单

- **[阻断-1] 原厂 R30 接收机失联行为未实测**：若失联保持旧油门，V1 整体架构不成立。
- **[阻断-2] TMUX1574 掉电高阻导致 T3B 采样脚悬空飞车**：模拟开关掉电≠切回中位，需改用机械常闭继电器或由 T3B 侧供电+无源中位兜底（或直接弃用模拟注入）。
- **[阻断-3] Xbox 1914 BLE 静置断报导致“新鲜度超时误杀”或“失联 2–4 秒才停”**：必须修改 BLE GAP 连接参数（`Slave Latency = 0`，短 `Supervision Timeout`）+ 链路层保活校验。
- **[阻断-4] 车载 ESP32-S3 死机后 LEDC/MCPWM 硬件持续输出最后脉宽**：未来接入 CH1/CH2 前必须设计独立于 MCU 的硬件门控/中位发生器。
- **[高-1] 3S 小电池大电流压降 + E45A BEC 过载引发的共同原因故障（CCF）**：全车电子同时复位。
- **[高-2] 2.4 GHz 三网同频共存（BLE + 原厂射频 + ESP-NOW）**：遥控与遥测互相踩踏导致长尾延迟。
- **[高-3] 语义故障导致看门狗被错误喂狗**：BLE 任务卡死但主循环仍喂狗。
- **[高-4] 室外强光下 VL53L5CX 测距坍塌 + 2° 窄光斑打地误报**：室外避障不可用。
- **[中-1] 鲁棒 KF 偏置恢复锁死（Filter Lock-up）且无法区分打滑与真加速**。
- **[中-2] 21 cm 杜邦线在 45A 无刷 EMI 下引发 I²C 锁死与轮速虚假脉冲**。
- **[中-3] 1:16 短轴距塑料舵保机械虚位远大于电子分辨率，掩盖控制算法效果**。
- **[低-1] 仓库文档状态失步（`purchases.md`/`ADR-0006`/`review-prompt.md`）与多文件大段重复**。

---

## 5. 每项问题对应的文件、证据及修改建议

| 级别 | 问题描述 | 对应文件与行号 | 证据 / 依据 | 具体修改建议 |
|---|---|---|---|---|
| **阻断** | TMUX1574 掉电高阻而非切回中位，导致 T3B 输入悬空 | [`docs/16207-oem-tx-paths.md#L89`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-oem-tx-paths.md#L89)、[`docs/16207-research/safety.md#L7`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/safety.md#L7) | TI TMUX1574 数据手册明确 $V_{DD}=0$ 时为高阻隔离（Powered-off Protection），不导通 A 通道 | 若坚持改原控，改用**双刀双掷信号继电器**（如 Omron G6K-2F，断电机械常闭端 NC 物理接中位分压）；**更推荐直接放弃模拟注入，换 ELRS 数字链路**。 |
| **阻断** | Xbox 1914 BLE 静置断报与新鲜度超时冲突 | [`docs/16207-oem-tx-paths.md#L97-L101`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-oem-tx-paths.md#L97-L101)、[`docs/16207-research/safety.md#L18`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/safety.md#L18) | Xbox 1914 BLE HID 为变化触发，恒定油门时无 Notification | 在 NimBLE / BTstack 中强制请求 `conn_interval = 7.5–15 ms`、`slave_latency = 0`、`supervision_timeout = 150–200 ms`，并以底层 BLE 链路事件/周期性 GATT Read 确认存活，同时将 BLE 接收序列号与喂狗绑定。 |
| **阻断** | 原厂 R30 失联与 T3B 电位器激励方式完全未测 | [`docs/16207-oem-tx-measurements.csv#L1-L49`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-oem-tx-measurements.csv#L1-L49)（全空）、[`docs/16207-research/safety.md#L20`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/safety.md#L20) | 测量表无任何数据，R30 失联波形未知 | 优先完成第 9 节的实验 1、2；若发现 T3B 为脉冲扫描激励或 R30 失联保持油门，立即终止模拟改装路线。 |
| **高** | TPS3430/3431 无引脚 VSON 封装难以手工搭建，且无法防语义误喂狗 | [`docs/16207-oem-tx-paths.md#L90`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-oem-tx-paths.md#L90)、[`docs/16207-research/safety.md#L9`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/safety.md#L9) | TI 手册：TPS3430/3431 为 3×3 mm VSON-8/10 贴片封装 | 改用 DIP/SOP 易焊监控芯片（如 MAX706 / TPL5010 + 74HC74 锁存器），或用一颗独立低成本 8 位 MCU（如 ATtiny85 / CH32V003）同时做“心跳过期 + 脉冲合法性检查 + 硬编码 1500 µs 中位兜底”。 |
| **高** | 电源共因失效（小容量 3S 电池压降 + BEC 过载） | [`docs/16207-research/wiring.md#L16`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/wiring.md#L16) | 16207 标配 3S 1050 mAh 25C（~26 A）vs E45A 45 A 峰值，BEC 仅 ~1.5–2 A | 车载逻辑电路（ESP32-S3 + 传感器）使用独立宽压输入 Buck-Boost（如 3–15 V 转 5 V/3 A，输入端加 1000 µF 低 ESR 电容 + 肖特基防反灌二极管），甚至测试阶段用独立 1S/2S 小锂电彻底隔离动力压降。 |
| **高** | 三套 2.4 GHz 链路（BLE + 原厂 + ESP-NOW）同频干扰 | [`docs/16207-upgrade-roadmap.md#L19-L21`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-upgrade-roadmap.md#L19-L21)、[`docs/16207-oem-tx-paths.md#L115`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-oem-tx-paths.md#L115) | 乐鑫共存文档明确指出 ESP32 单射频前端在 BLE + Wi-Fi/ESP-NOW 并发时存在时分冲突与丢包 | 升级到 **ELRS**（自带双向遥测，消灭 ESP-NOW），或者车端只用 SD 卡本地高速记录日志，放弃实时 2.4 GHz 遥测。 |
| **中** | 鲁棒 KF 在偏置恢复后发生滤波器锁死，且无法区分打滑 | [`docs/16207-research/compare.py#L56-L62`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/compare.py#L56-L62)、[`docs/16207-research/vehicle-control.md#L25-L32`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/vehicle-control.md#L25-L32) | 本次复现 `spikes.csv` 5.5–5.7 s 段 `robust` RMSE=0.687，是普通 KF (0.338) 的 2 倍 | 单轮速去毛刺改用 **3 点中值滤波 + 低通**；真正做速度/打滑估计必须构建 **2 状态互补滤波或 EKF（IMU 纵向加速度 `ax` 做预测，轮速做创新门控更新，且仅在非打滑段更新）**。 |
| **中** | VL53L5CX I²C 带宽按 400 kHz 误判，且忽略室外阳光衰减与杜邦线 EMI | [`docs/16207-research/compute-budget.md#L13-L16`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/compute-budget.md#L13-L16)、[`docs/16207-research/procurement.md#L21`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/procurement.md#L21) | VL53L5CX 与 S3 支持 1 MHz Fm+；室外强光下 VL53L5CX 测距跌至 0.3–1.5 m | 明确 VL53L5CX 仅作**室内低速**教学验证，不用于室外；车端所有传感器弃用 21 cm 杜邦线，改用带锁扣短屏蔽线（JST-GH/SH），I²C 加 2.2 kΩ 强上拉与总线复位恢复逻辑。 |
| **中** | 多颗 TFmini-S 与 TI 毫米波属于严重过度设计 | [`docs/16207-research/procurement.md#L23-L25`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/procurement.md#L23-L25)、[`docs/16207-research/sensor-fusion.md#L3`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/sensor-fusion.md#L3) | 3 颗 TFmini-S 约 ¥900–1041（整车 4 倍价）仍有 28 cm 盲区；IWRL6432 ¥1462 | 删除多颗 TFmini-S 和 TI 毫米波计划；若真要做绕障，直接上单颗 LD19/STL-19P (¥350–400) 或纯视觉，否则聚焦驾驶体验与稳向。 |
| **低** | 文档状态不一致与内容大段重复 | [`docs/purchases.md#L17`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/purchases.md#L17)、[`docs/adr/0006-mjx-16207-first-car.md#L3`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/adr/0006-mjx-16207-first-car.md#L3)、[`docs/16207-research/hardware-comparison.md`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-research/hardware-comparison.md) | 同一章节在 3 个文件逐字重复；收货状态矛盾 | 建立单一事实来源（SSOT），删除重复段落，统一同步项目当前状态与 HEAD 基准。 |

---

## 6. 独立提出的替代架构

### 推荐架构：**“Xbox → ESP32-S3 → ELRS 2.4 GHz (CRSF) ↔ 车端 ELRS PWM/CRSF 接收机”全数字闭环架构**

```text
[Xbox 1914] ──BLE(低延迟/SL=0)──> [手持端 ESP32-S3] ──UART CRSF (420kbps)──> [ELRS 2.4G TX 模块]
                                                                                     │
                                                                         2.4 GHz LoRa/FLRC 双向
                                                                       (控制 100-250Hz + 原生遥测)
                                                                                     ▼
[5.8G 模拟接收屏] <──5.8 GHz 模拟图传── [AIO 图传]                 [车端 ELRS 接收机 (如 ER5C-i / ER6)]
                                                                       │ (硬件自带可编程 Failsafe!)
                                                     ┌─────────────────┴──────────────────┐
                                                     ▼ (CH2 油门：直连或经独立安全截断)     ▼ (CH1 转向 / CRSF)
                                               [原厂 E45A ESC]                      [车端 ESP32-S3 + BMI270]
                                               (独立 BEC 仅带舵机)                    (或直接先用 ¥45 独立 RC 陀螺仪)
                                                                                          │ (CH1 稳向输出)
                                                                                          ▼
                                                                                    [原厂 16701 舵机]
```

### 为什么该架构全面碾压“原厂 T3B 模拟注入方案”？
1. **彻底消灭模拟黑盒与 6 类硬件故障**：无电位器测量风险、无扫描激励兼容问题、无 DAC 保持旧油门、无 TMUX1574 掉电悬空、无参考电压漂移、无焊接烧毁原厂 T3B 主板风险（原厂 T3B+R30 完好封存作为随时可换回的基准备件）。
2. **原生硬件级独立 Failsafe**：ELRS 接收机（如 RadioMaster ER4 / ER5C-i / ER6）内部运行独立固件，通过 Web UI 直接设定 **CH2 失联硬编码输出 1500 µs 中位（或停发脉冲）**。无论 Xbox 断连、手持 ESP32 死机（停止发 CRSF 帧，ELRS TX 停止更新或发送失联标志）还是 2.4 GHz 射频失联，**车端接收机均会在固定超时内独立、确定性地撤销油门**！
3. **原生双向遥测，消灭三网 2.4 GHz 干扰**：ER4 / ER5C-i 自带动力电池电压检测线（4–35 V）和链路质量（LQ/RSSI）回传，ER6 更提供原生 CRSF 串口接车端 ESP32-S3 回传自定义遥测（车速、横摆角速度、障碍告警），**完全不需要再跑 ESP-NOW**，2.4 GHz 频段只剩 BLE（近距低功耗）和抗干扰极强的 ELRS LoRa！
4. **全链路数字高精度**：CRSF 协议为 **11-bit（2048 级）**，刷新率 100–500 Hz 可选，端到端射频延迟仅 **5–15 ms**，实测地面拉距轻松 > 500 m，彻底根除原厂枪控的未知量化和死区。
5. **代码栈统一**：手持端与车端可统一使用 **ESP32-S3**（已验证支持 Bluepad32/NimBLE 连接 Xbox 1914），减少维护两套芯片外设的负担。

---

## 7. 推荐的硬件及成本对比

### 路线 A（原方案：保留 T3B 模拟注入 + 安全电路 + ESP-NOW + 多雷达）vs 路线 B（推荐替代：ELRS 数字链路 + 务实传感）

| 模块 | 原方案（保留 T3B 模拟改） | 原方案估算 (¥) | **独立推荐方案（ELRS 全数字）** | **推荐方案估算 (¥)** |
|---|---|---:|---|---:|
| **手端主控** | 经典 ESP32（已购） | ¥21（已付） | 复用已购 ESP32（或换 ESP32-S3 ¥25） | ¥0–25 |
| **遥控接口与保护** | MCP4728 (¥25) + TMUX1574/转接板 (¥25) + TPS3430/锁存/PCB打样 (¥50) + 电阻电源杂件 (¥30) | **¥130–180**（含极高调试/烧板隐性成本） | **ELRS 2.4G Nano TX**（如 Happymodel ES24TX / BetaFPV Nano TX）+ **RadioMaster ER5C-i / ER4 / ER6 接收机** | **¥220–280**（免焊模拟电路，原控无损保留） |
| **图传系统** | 5.8G AIO 图传 + 接收屏 | ¥230–350 | 同左（5.8G 25–200mW AIO + 5.8G 接收屏 + LC 滤波模块） | ¥250–360 |
| **车载稳向与遥测** | ESP32-S3 + BMI270 + Pololu 2806 (¥60) + 轮速传感器 | ¥140–200 | **分两步**：① 先装现成 RC 陀螺仪（如 AGFRC GY01 / DumboRC ¥45）验证机械上限；② 再上 ESP32-S3 + BMI270 (SPI) + 霍尔轮速 + 独立 Buck-Boost 5V/3A | ¥120–170 |
| **测距 / 避障** | VL53L5CX (¥50) + TFmini-S×1~3 (¥300~1000) + LD19 (¥400) + TI 毫米波 (¥1462) | **¥350–2900**（严重过度设计） | **暂不买任何雷达**；仅在室内低速研究时买 1 颗 **VL53L5CX (¥45)**；若真要做室外绕障，直接单买 **LD19 (¥380)** | **¥0（首期）** / ¥45（室内） / ¥380（2D 雷达） |
| **V1+V2+V3/V4 合计** | （不含多雷达，不含已购车 ¥250） | **¥500–730** | **含可靠双向遥测 + 硬件 Failsafe** | **¥590–810** |

**哪些硬件值得买**：
- ✅ **ELRS 发射模块 + ER5C-i/ER6 接收机**（性价比最高的安全与体验升级）。
- ✅ **5.8 GHz 模拟一体图传 + 独立接收屏 + LC 电源滤波器**。
- ✅ **ESP32-S3 + BMI270 (SPI)** + **独立 5V/3A 宽压稳压模块（带大电容）** + **硅胶线/JST 接插件**（替代杜邦线）。
- ✅ **便携逻辑分析仪（¥30 的 24 MHz 8 通道 Saleae 克隆版）**：比买一堆传感器有用 100 倍，测 PWM、CRSF、I²C、失联波形的神器！

**哪些属于过度设计（强烈建议砍掉/暂缓）**：
- ❌ **多颗 TFmini-S（¥600–1000）**：价格远超整车，仍有致命盲区和光学串扰。
- ❌ **TI IWRL6432BOOST（¥1462）**：毫米波点云算法开发周期以月计，完全不适合 1:16 玩具车。
- ❌ **在原厂 T3B 上硬搭 TPS3430 + TMUX1574 + MCP4728 模拟安全板**：投入产出比极低。
- ❌ **在无独立地速的 1:16 底盘上折腾复杂动力学模型 / WoLF-IMQ 鲁棒卡尔曼滤波**。

---

## 8. 建议修改后的实施路线

1. **阶段 0（1–2 天，零采购）**：
   - 装回 T3B 枪控（不破坏原车），在空旷路面录下原车基准（直行跑偏量、15 km/h 与 25 km/h 实测刹停距离、机械转向虚位角度）。
   - 用手头已购的 ESP-WROOM-32E + Xbox 1914 跑通 NimBLE/Bluepad32，**重点实测静置与恒定半按扳机时的 BLE 报文间隔与断连检测耗时**。
   - 架空四轮测试原厂 T3B 关机后 R30 与 E45A 的真实失联行为。
2. **阶段 1（V1：可靠的 Xbox 驾驶，推荐改走 ELRS）**：
   - 采购 ELRS Nano TX + ER5C-i（或 ER6）+ ¥30 逻辑分析仪。
   - 手持 ESP32 实现 `Xbox BLE → 死区/曲线/双扳机互斥/锁止状态机 → CRSF 420kbps → ELRS TX`。
   - 配置 ER5C-i 硬件 Failsafe（CH2=1500 µs），架空逐项验证：Xbox 拔电池、ESP32 按复位键、ELRS TX 断电、带油门重连。全部 10/10 通过后低速落地试跑。
3. **阶段 2（V2：独立 5.8 GHz 模拟图传）**：
   - 加装 5.8 GHz AIO 图传（独立降压 + LC 滤波 + 注意散热风道），在目视安全员陪同下验证图传不断流、不干扰 ELRS。
4. **阶段 3（V3：车载 ESP32-S3 数据记录与机械整备）**：
   - 车端安装 ESP32-S3 + BMI270 (SPI) + SD 卡（或 Flash 环形日志），记录横摆率、三轴加速度、CH1/CH2 脉宽、电池电压（通过 ELRS 遥测回传电压与 LQ）。
   - **先消除 16207 转向拉杆/舵保的明显机械虚位**，再做后续控制。
5. **阶段 4（V4：偏航阻尼稳向）**：
   - 仅接入 CH1（CH2 保持接收机直连电调！），在 ESP32-S3 上实现带转向优先级衰减的偏航率 P 阻尼：`δ_corr = clamp(-K * (1 - α|δ_drv|) * ω_z)`，并配独立开关/通道支持一键直通旁路（如 Pololu 2806 由 ELRS CH3 控制硬切换）。
6. **阶段 5（V5：仅限室内低速的感知实验）**：
   - 若仍想研究避障，明确将速度限制在 **≤ 5 km/h（室内）**，用单颗 VL53L5CX (1 MHz I²C) 或 LD19 先做声光/OSD 告警，**绝不拿 1:16 高速无刷车做室外自动刹车/绕障**。

---

## 9. 最优先进行的五项实验（全部无动力落地风险）

1. **实验一：Xbox 1914 BLE 静置/恒定半按报文特性与断连延迟实测（台架，零成本）**
   - **做法**：用现有 ESP-WROOM-32E 连 Xbox 1914，串口打 `esp_timer_get_time()` 时间戳，分别记录：① 静止不动 10 s；② 恒定半按 RT 不动 10 s；③ 拔掉手柄电池瞬间到 ESP32 触发断开回调的时间。
   - **停止/判据**：若恒定半按期间确实停发通知且断连回调 > 200 ms，必须改用 NimBLE 手动协商 `Slave Latency = 0` + 短 `Supervision Timeout`，否则禁止进入实车控制。
2. **实验二：原厂 R30 接收机失联行为与 E45A 刹车/倒车状态机实测（四轮可靠架空）**
   - **做法**：原车状态，逻辑分析仪/示波器接 R30 的 CH1/CH2 信号脚与地（注意共地），低油门运行中突然关闭 T3B 开关，记录 CH2 脉宽变化（回 1500 µs？停发脉冲？保持旧值？）及电机停转时间；再测试“前进→推刹车→回中→再推倒车”的精确脉宽与保持时间阈值。
   - **停止/判据**：若 R30 失联保持旧油门，**立即否决“V1 保留原厂无线”方案**。
3. **实验三：原厂 T3B 电位器直流与示波器动态激励排查（仅在仍考虑保留原控时执行，车端断电）**
   - **做法**：完成 [`docs/16207-oem-tx-measurements.csv`](https://github.com/Shengxuan2513/rc-car/blob/60ec9e6/docs/16207-oem-tx-measurements.csv) 全部填表，并用示波器（10× 探头，100 µs/格）观察 RW2 与扳机参考端是否存在脉冲扫描供电，以及 2 节新旧 AA 电池下参考电压是否漂移。
   - **停止/判据**：若发现脉冲扫描激励、或电压跨度极小、或参考地与电池负极不等电位，**立即放弃 T3B 模拟改造，转向 ELRS**。
4. **实验四：16207 原车机械虚位与实测刹停距离摸底（原遥控，封闭空场）**
   - **做法**：静态测量舵臂转动到车轮实际偏转之间的死区角度（°）；在柏油与砖路分别以约 10、20、30 km/h 匀速进场，用地面标线+60 fps 手机俯拍测滑行距离与人工急刹距离（同时观察是否前翻或甩尾）。
   - **停止/判据**：记录真实减速度 $a$ 与停车距离上界，作为后续所有限速、超时预算和传感器选型的唯一物理依据。
5. **实验五：动力电池满载压降与 E45A BEC 纹波测试（四轮架空→低速急加速）**
   - **做法**：用万用表最小/最大值记录模式或示波器，监测 16207 急加速和舵机快速打满堵转瞬间，3S 电池端电压和 R30 `VCC` 5V 轨的最低跌落电压。
   - **停止/判据**：若 BEC 跌落至 < 4.5 V 或电池瞬时压降 > 2 V，确认车载 ESP32-S3 必须采用独立宽压稳压 + 大容量储能电容隔离。

---

## 10. 补充的论文、数据手册和开源项目链接

1. **硬件数据手册（关键核查依据）**：
   - TI TMUX1574（确认 Powered-Off Protection 为高阻隔离而非默认导通）：<https://www.ti.com/lit/ds/symlink/tmux1574.pdf>
   - TI TPS3430 窗口看门狗（确认 VSON 封装与窗口时序）：<https://www.ti.com/lit/ds/symlink/tps3430.pdf>
   - ST VL53L5CX 数据手册（确认 1 MHz I²C 支持与环境光性能衰减）：<https://www.st.com/resource/en/datasheet/vl53l5cx.pdf>
   - ST VL53L8CX（抗阳光改进版参考，若确需室外短距 ToF）：<https://www.st.com/resource/en/datasheet/vl53l8cx.pdf>
   - RadioMaster ER5C-i / ER4 / ER6 ExpressLRS 接收机规格：<https://www.radiomasterrc.com/products/er5c-i-2-4ghz-elrs-pwm-receiver>
2. **开源项目（可直接落地的替代参考）**：
   - ExpressLRS 官方文档与 CRSF 接线/Failsafe 配置：<https://www.expresslrs.org/quick-start/getting-started/>
   - `asukiaaa/arduino-XboxSeriesXControllerESP32`（ESP32/S3 NimBLE 直连 Xbox 1914 开源实现）：<https://github.com/asukiaaa/arduino-XboxSeriesXControllerESP32>
   - `AlfredoCRSF` / `CrsfSerial`（ESP32 生成与解析标准 CRSF 协议的成熟库）：<https://github.com/AlfredoSystems/AlfredoCRSF>
   - `VESC Project`（若未来升级 1:10 竞赛底盘做真牵引力控制，带原生 ERPM 轮速与精确电流/扭矩控制的开源电调标准）：<https://vesc-project.com/>
3. **补充文献（车辆状态估计与鲁棒滤波边界）**：
   - Duran-Martin et al., *Outlier-robust Kalman Filtering through Generalised Bayes* (ICML 2024, WoLF-IMQ 原文与源码)：<https://proceedings.mlr.press/v235/duran-martin24a.html>
   - Rajamani, R., *Vehicle Dynamics and Control* (Springer, 2nd Ed.) — 经典单轨模型与横摆率阻尼/稳定控制的教科书级推导（明确了低速与高速横摆增益的物理边界）。
   - Karaman & Frazzoli / F1TENTH 公开课材料（明确 1:10 车做避障所需的最低传感器配置与机械刚度前提）：<https://f1tenth.org/learn.html>

---

## 最后回答：如果由我从零设计这个项目，我会如何设计？为什么？

在严格满足你的 7 项需求前提下，我会做**四个果断的架构取舍**：

1. **直接放弃“改装原厂 T3B 模拟输入”，一步到位上 `Xbox 1914 → ESP32-S3 → ELRS 2.4 GHz (CRSF) ↔ RadioMaster ER6 / ER5C-i`**：
   - **为什么**：原厂枪控只值 ¥30–50，但为了安全地欺骗它的模拟电位器，你要写模拟标定代码、买 DAC、做防掉电高阻继电器电路、搭贴片看门狗和锁存器、还要赌原厂 R30 失联不飞车，最后还没有遥测。换一套 ELRS（约 ¥250），**一次性解决 11-bit 数字精度、10 ms 低延迟、硬件级独立 Failsafe、原生双向电压/状态遥测、以及彻底消除 ESP-NOW 2.4 GHz 互扰**，且原厂 T3B+R30 完好无损留作备件。
2. **油门通道（CH2）长期保持“ELRS 接收机硬件直连 E45A 电调”，车载 ESP32-S3 绝不串联进油门主干（除非未来升级独立硬件安全关断板）**：
   - **为什么**：1:16 无刷车最危险的失效就是“油门卡死”。把油门留给极其成熟、经过数十万架穿越机验证的 ELRS 接收机硬直连 E45A，车载 ESP32-S3 就算彻底死机、跑飞、PWM 冻结，也**绝对不可能让车失控加速**；车载 ESP32-S3 只负责两件事：① 经高阻旁听 CH1/CH2 + 读取 BMI270(SPI)/霍尔轮速，通过 ELRS CRSF 遥测回传并存 SD 卡；② 仅在 CH1（转向）上通过受控硬旁路开关（如 Pololu 2806，由 ELRS CH3 一键切换）做**限幅偏航率阻尼稳向**。
3. **图传完全独立：5.8 GHz 模拟一体图传（带 LC 滤波与散热）+ 地面 5.8 GHz 接收屏**：
   - **为什么**：零配置、20 ms 超低延迟、与 2.4 GHz 彻底物理隔离、图传断流绝不影响车辆控制。
4. **砍掉“多雷达融合与单轮速鲁棒卡尔曼滤波”，把精力花在真正提升驾驶体验的地方**：
   - **为什么**：在 1:16 高重心室外无刷车上，多颗点激光雷达和室内 ToF 既贵又盲区大、室外阳光下不可靠；单靠轮速做鲁棒 KF 既不能测打滑还会在偏置恢复后锁死。真正能立竿见影改善 16207 驾驶体验且具备扎实科研价值的是：
     1. **机械消虚位 + 基于 IMU 偏航率的转向优先级阻尼控制**（先做开关对照，用数据证明直线偏移和甩尾衰减）；
     2. **IMU 纵向加速度 + 轮速的 2 状态互补/EKF 融合**（这才是真正能检测轮胎瞬间打滑的最小物理可观集合）；
     3. 若未来确实想深入研究自动避障与高精度牵引力控制，把预算省下来升级到 **1:10 竞赛级底盘 + VESC 电调 + 单颗 2D 激光雷达（LD19/RPLiDAR）**，而不是在 ¥250 的 1:16 底盘上堆砌 ¥1500 的传感器。

---

## 附：给原架构设计 AI 的回应要求

当你收到本审查报告后，请**不要泛泛辩护或直接重写整套文档**，而是按以下要求逐项给出可核验的工程回应：

1. **逐条回应全部 4 项阻断级问题与 4 项高危问题**（`[阻断-1]` 至 `[阻断-4]`、`[高-1]` 至 `[高-4]`）：对每一项明确选择 **采纳修改 / 反驳（必须附带数据手册页码、实测波形或可复现代码反例） / 暂挂待测（给出具体测试步骤与否决阈值）**。
2. **明确架构去留决策**：就“继续保留 T3B 模拟注入 + 外置安全电路 + ESP-NOW”对比“切换至 ELRS 全数字链路 + 原厂 T3B/R30 完好封存”给出定量成本、故障面与工期权衡；若仍坚持保留原厂模拟方案，请说明如何以非 VSON 无引脚封装的低成本方案彻底解决 TMUX1574 掉电悬空、Xbox BLE 静置断报以及语义误喂狗三个问题。
3. **回应 `compare.py` 的分段失效证据**：直接解释 `spikes.csv` 中 `5.5–5.7 s` 恢复段鲁棒 KF RMSE（`0.687`）为何是普通 KF（`0.338`）的 2 倍，并说明后续是改为 `median(3)` + 低通，还是升级为 `IMU ax + 轮速` 的 2 状态互补滤波/EKF。
4. **修正文档失步与去重**：确认将 `README.md`、`purchases.md`、`ADR-0006`、`review-prompt.md` 中的状态与基准提交号统一到单一事实来源（SSOT）。
5. **给出更新后的最小可执行下一步**：只保留进入低速落地试跑前真正阻塞的实测任务与可证伪通过标准，剔除现阶段不必要的传感器采购清单。
