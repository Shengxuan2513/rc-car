---
status: active
superseded_by: none
evidence: calculated
updated: 2026-12-22
---

# 运算位置与延迟预算｜推算，不是跑分

手端负责 Xbox 映射，车端本地闭环，手机仅显示，电脑和 Codex 用于开发与离线分析。图传独立。大型视觉、建图、规划另评估。[S3](https://www.espressif.com/products/socs/esp32-s3) 双核最高 240 MHz、512 KB 内部 SRAM，并非全部可用。200 Hz 每核每周期最多 120 万时钟，不等于指令数。核心 1 尝试 SPI IMU 200–500 Hz 与控制 100–200 Hz；核心 0 异步测距、限长日志和遥测 10–30 Hz。禁止控制任务阻塞等慢帧。

### 示例至输出开始

假定等 5 ms 调度，计算目标 1 ms，再等假设的 50 Hz 输出 20 ms。下表按一次帧间隔 + 传输 + 26 ms。不是平均值或严格上限。

|输入|间隔 ms|传输 ms|示例合计 ms|
|---|---:|---:|---:|
|IMU 500 Hz|2|SPI 暂略|28 + 未计项|
|TFmini-S 100 Hz|10|9×10/115200 秒 ≈ 0.78|36.78|
|VL53L5CX 4×4 60 Hz 单目标精简假设|16.67|124×9/400000 秒 ≈ 2.79|45.46|
|VL53L5CX 8×8 15 Hz 单目标精简假设|66.67|316×9/400000 秒 ≈ 7.11|99.78|

[串口帧](https://ai.benewake.com/en/resources/technical-documents/tfmini-s-user-manual/) · [刷新率](https://www.st.com/resource/en/flyer/vl53l5cx_flyer.pdf) · [ST 包长](https://www.st.com/resource/en/user_manual/um2887-a-software-integration-guide-to-implement-the-ultra-light-driver-of-the-vl53l5cx-timeofflight-8-x-8-multizone-ranging-sensor-with-wide-field-of-view-stmicroelectronics.pdf#page=4) · [S3 I²C](https://docs.espressif.com/projects/esp-idf/en/release-v5.3/esp32s3/api-reference/peripherals/i2c.html)。精简包按单目标距离、状态、目标数。8×8 四目标全量 3360×9×15=453600 bit/s，已超 400 kbit/s。等慢帧融合不能沿用快路数字。

未完整计入积分、滤波、起停、重传、无线、排队、脉宽完成及机械动作。[esp_timer](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/esp_timer.html) 配合同步 GPIO、逻辑分析仪和视频，分测事件、读完、决策、实际脉冲、舵臂首动到位、车速下降。比较空载、传感器全开、无线并发、总线超时；报样本数、P50/P95/P99/最大值、超期、队列溢出、内存低水位。超期未解决前不可接管。


[三条时延分别验收，见 E6](../reviews/60ec9e6/experiments.md)。表内频率与包长组合不是驱动抓包结果。
