# 公开资料及适用范围

以下为独立设计时参考的公开资料。参考了工作方法和目录分工，没有引入外部技能的可执行程序或商业游戏素材。这里的工程规则和数值由 OpenSpine 样例决定。

- [Ark-Models](https://github.com/isHarryh/Ark-Models#readme) 将小人、敌人和动态立绘分开放置，也记录了纹理缩放与图集尺寸同步的问题。暮星借鉴分开取用的方式，用两个独立的原生 SPX 工程。该库说明的 Spine 3.8 运行时不代表 OpenSpine 的兼容范围。
- [Spine-SKILL 动作与绑定](https://github.com/zxzAndyMAC/Spine-SKILL/blob/main/skills/spine-animation/references/motion-and-rig.md) 用于梳理动作意图、接触和关节连续性，选择 FK、IK 或加权网格。
- [img2spine](https://github.com/swqsldz/img2spine/blob/main/skills/img2spine/SKILL.md) 启发了资产规划、关节遮盖、局部放大复核的流程。
- [rig-review](https://github.com/enoch3712/spine-hero-skill/blob/main/skills/rig-review/SKILL.md) 启发了针对换帧和接触瞬间寻找反例的检查方法。
- Spine 官方 [Weights](https://en.esotericsoftware.com/spine-weights) 与 [Metrics](https://en.esotericsoftware.com/spine-metrics) 分别用于查阅网格权重和显示开销的含义。样例工具独立读取 OpenSpine 的 SPX 数据，无法替代真机图形分析。
- [img2spine 首轮规划](https://github.com/swqsldz/img2spine/blob/main/skills/img2spine/references/first-pass.md) 和 [rig-create](https://github.com/enoch3712/spine-hero-skill/blob/main/skills/rig-create/SKILL.md) 用来核对完整基准姿势、关节覆盖与拆件计划。
- [OCS](https://github.com/sleeeppy/OCS) 提供从单张原画到分层、骨骼编辑和预览的参考。此项目没有引入它的推理服务或依赖。
- [Spine 4.3 官方 JSON 读取器](https://github.com/EsotericSoftware/spine-runtimes/blob/4.3/spine-ts/spine-core/src/SkeletonJson.ts) 用于核对权重数据布局和关键帧字段。
