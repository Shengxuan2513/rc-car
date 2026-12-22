---
status: active
superseded_by: none
evidence: reference
updated: 2026-12-22
---

# 采购参考｜2026-12-21 项目调研记录

以下为历史展示价，不是下单确认。先完成 P0，未核实 SKU、尺寸、供电和独立保护前不采购。首选单颗近场台架验证；TFmini-S 加 VL53L5CX 约 ¥338–425，不含配件。备用报价 [VL53L5CX](https://item.taobao.com/item.htm?id=1107335744494) · [LD19 系列](https://item.taobao.com/item.htm?id=845060787156)。

## 换控是否增强

| 方案 | 能换来的功能 | 对 Xbox 单输入的代价 |
|---|---|---|
| [T22 实车](https://www.youtube.com/watch?v=B4NmfmkZ4-w) · [安装案例](https://www.bilibili.com/video/BV1WG411t7zt/) | GPS 速度、轨迹、电压等遥测，取决于套件和 App；[搜索展示约 ¥160](https://item.taobao.com/item.htm?id=680877635018) 未确认含 GPS | 鸿蒙原生支持未证实；没有证据表明能直接接 Xbox，不能据此推断车变快 |
| [DumboRC X6 + X6FG](https://m.media-amazon.com/images/I/B1flUoHSAxL.pdf#page=2) · [16207 案例](https://www.bilibili.com/video/BV15d4y1g7Po/) | 六通道、接收端陀螺仪稳向，注意 X6F 与 X6FG 区别；[约 ¥125 的条目](https://item.taobao.com/item.htm?id=770105457939) 不确认含陀螺仪版 | 仍需手柄接入方案，还要核对车端接口、重新标定。不要和自写稳向同时闭环 |

两者都更换链路。现在不建议采购：没有同条件数据证明比现有链路分辨率更高、延迟更低或距离更远。

## 多点测距与采购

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
