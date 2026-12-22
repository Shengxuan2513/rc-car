---
status: active
superseded_by: none
evidence: unverified
updated: 2026-12-22
---

# 车载接线候选｜不是施工图

> 更新：[ADR-0008](../adr/0008-link-gates.md) 优先。下文原厂链路为条件分支，不是采购或放行决定。

车端未拆。[16207 说明书 PDF 5–6 页](https://www.sikhobbieswa.com.au/assets/brochures/4897027279467.pdf#page=5) 示意 R30 CH1 → 舵机，CH2 → E45A，CH3 功能待核；VCC/FAN 5–6 V 与电调可能为动力电池电压的 VCC/BVD 不能混接。先断电拍标签与 S/+/- 方向，不按线色接。测信号幅值、周期、中位、极值、断联、刹车及倒车逻辑，不预设 50 Hz 或 1500 µs。

P1 按已选链路直驱；P2.1–P2.4 保持原供电及信号直通，只经高阻电平适配旁听。P2.5 通过旁路验证后才在 CH1 信号路径加入硬件互斥选择器，原输入和修正输出不可硬并联。CH2 仍原路。参见[故障矩阵](safety.md)。

|[S3-DevKitC-1 候选 GPIO](https://docs.espressif.com/projects/esp-idf/en/v5.2.1/esp32s3/hw-reference/esp32s3/user-guide-devkitc-1.html)|用途|
|---|---|
|4 / 5|CH1 / CH2 输入，经适配|
|6 / 7|方向输出 / 预留油门；P2.1–P2.4 都不接，P2.5–P2.6 只允许 6 进入选择器|
|8 / 9|VL53L5CX SDA / SCL，核对上拉|
|10 / 11 / 12 / 13 / 14|BMI270 候选 SPI：CS / MOSI / SCLK / MISO / INT|
|16 / 17|S3 RX ← TFmini-S TX；S3 TX → 传感器 RX|
|18|轮速脉冲；校准轮周、每圈脉冲数及低速超时|

[电气特性](https://documentation.espressif.com/esp32-s3_datasheet_en.pdf#page=64)：GPIO 不直连 5 V。非隔离接口需可靠共地；不并联 USB、BEC 和独立稳压正极。舵机不经 S3 供电。独立降压 5 V/3 A 仅为初选，核对模块、电池满电、峰值、温升、纹波、反接和掉电反灌。共用动力电池仍有共因失效。看门狗、急停和扫描雷达尚未分配引脚。
