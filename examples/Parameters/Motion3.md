# 从 Cubism 参数曲线生成 SPX 片段

`Bird.motion3.json` 是合成的一秒钟挥翼曲线。和 `Bird.rig.json` 配合时，`Angle` 驱动翼根和羽毛，缺省的 `Lift` 保持 0。用仓库根目录的 [Wang 构建环境](../../docs/AgentGuide.md) 运行，选择新的输出文件。

```sh
export CWANG=0
wang build src/Main.wang -o build/motion-tool
cli=build/motion-tool/openspine
"$cli" import-motion3 examples/Parameters/Bird.motion3.json build/gesture.json Gesture 30
"$cli" apply-parameters examples/ClockworkBird.spx examples/Parameters/Bird.rig.json build/gesture.json build/gesture.spx
"$cli" evaluate build/gesture.spx Gesture 0.5
```

保留原曲线和映射表。第一步只生成参数采样帧。第二步把参数映射成新 SPX 片段，使用已有骨架，无需 Cubism Core。样例在 30 fps 下得到 31 个采样帧，包括首尾。0.5 秒时 Wing 局部旋转为 55 度。

## 兼容边界

- 根据 [Live2D 的 motion3 格式说明](https://github.com/Live2D/CubismSpecs/blob/master/FileFormats/motion3.json.md) 和 [Web Framework 的采样语义](https://github.com/Live2D/CubismWebFramework/blob/develop/src/motion/cubismmotion.ts)，接收版本 3 的 Parameter 曲线。每条曲线从 0 秒开始，分段时间递增且覆盖整个 Duration，参数 ID 唯一并和映射表对应。
- 线性段直接插值。受限三次贝塞尔按段内归一化时间求值。非受限三次贝塞尔要求控制点时间非递减，通过二分反求曲线参数。正向阶梯在段内保持起值，反向阶梯从段首保持终值。
- 转换存在采样损失。输出保留分段端点和指定帧率的采样点。阶梯跳变前 1 微秒加一帧，转为线性插值后跳变仍有最多 1 微秒过渡。贝塞尔在采样点之间会变为折线。输入、输出均使用秒，数值采用最多六位小数的普通十进制表示。
- 输出帧率为 1 到 120 的整数。每份 JSON 最多 64 KiB，最多 32 个参数、128 帧，输入最多 16384 个词元，输出最多 8192 个词元。超限时尝试降低帧率或拆成短动作。校验失败和目标冲突均不会覆盖已有文件。
- 拒绝循环、非零淡入淡出、Model、PartOpacity、非空事件、声音字段和未知扩展。没有加载 `.moc3`、`.model3.json` 或专有运行库。此路径只导入曲线，不转换完整 Cubism 模型。
