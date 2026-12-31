# 武器、关节与倒地

先读 [单图流程](battle.md)。只对自动分层模板启用这些选项。下面命令均从仓库根运行，使用同一原画和新目录，便于对照。复现用户角色时必须换成用户输入。

```sh
export CWANG=0
sh tools/BuildBattle.sh docs/VesperMaster.png build/base
sh tools/BuildBattle.sh docs/VesperMaster.png build/empty --weapon none
sh tools/BuildBattle.sh docs/VesperMaster.png build/ice --weapon frost --ragdoll
sh tools/BuildBattle.sh docs/VesperMaster.png build/restored --weapon build/base/Weapon.png
cmp build/base/Field.spx build/restored/Field.spx
cmp build/base/Field.png build/restored/Field.png
```

## 换装不改握姿

- Weapon.png 是当前武器模板，172 × 124，直通 alpha。左侧是刃尖，握点约在 (158,69)，坐标从左上角计。保留空白和透明边。用 `--weapon 文件.png` 装备，要求精确尺寸且编码不超过 1 MiB。大盾、弓和双手武器通常需要新手势和骨架，不能压扁到同一个槽。
- 在 Field.png 里，武器占 (526,530) 起的 172 × 124 子矩形。sabre 网格刚性绑定到 Blade，父级是 Grip。剑尖 Point 是动作参考，换成长短不同的武器时要重新标定游戏伤害范围。空手只去掉武器，仍沿用持械手势。
- 游戏集成可在换装时调用 runtime/src/BattleWeapon.wang 的 Extract 与 Equip。输入为 704 × 704 RGBA8 页和槽位原始 RGBA8 字节。只更新脏矩形，按装备组合缓存。多个角色共用一页时，直接写入会同时改变所有引用者。单独装备需隔离页或在渲染端按实例重映射槽位。记录额外纹理和批次。
- 对比空手与持械图。检查原护手残留、断指、袖口、握柄漂移、遮脸和反射后的手别。换装不应更改骨骼 GUID。程序按最终页像素生成资源标识，换装后重新绑定纹理。

## 布娃娃与手工死亡轨道

- `--ragdoll` 只替换 DeathLeft、DeathRight。runtime/src/BattleDynamics.wang 的 Launch 接受 0.5 至 1.5 的冲量系数，生成器取 1.0。每次 Step 前进 10 毫秒。重力、转动、地面反弹和阻尼共同作用，胸、头、持械肩、肘、另一侧肩膀、两段后发和衣摆各有角度限制。躯体触地用简化支撑面计算，不检测武器、衣摆和任意场景碰撞。
- tools/BattleMotion.wang 的 Polish 以 90 毫秒间隔采样本地关键帧。模拟至 1.26 秒，末姿维持到 1.44 秒。右向反转根骨角度和水平位移，子关节保持局部角。普通播放器只读关键帧。该接口没有把布娃娃接到编辑器实时拖拽或游戏世界碰撞系统。
- 复核落地瞬间、回弹和末姿。先核对支撑面高度与下肢，再看发梢是否插入地面、肩肘是否折返。用不同冲量检查幅度变化，重复同一冲量应得到相同结果。需要精确手绘死亡姿势时省略物理选项。

## 运行时换装与碰撞

1. 依照[星落手册](../../../../examples/Starfall/README.md)构建 704 页角色和 Live.json 预览。为每个实例分别调用 Live.Create。先检查网格 ID 和预加载纹理，再以当前 Revision 一次提交武器和服装，过期或失败时整批保持原状。
2. 先在换装前后各取一帧，检查握点、服装遮挡、透明边和共享原页。用同一武器及同一服装再跑一遍排除动作因素。退回原装用 Handle 0，隐藏用 -1。
3. 用同一初始条件跑有障碍与无障碍两种场地。核对角度、骨长、脚底、毛发和衣尾，比较按相同总时长切分的回放。检查 100 毫秒追帧上限。CONTACTS 是求解修正次数，不直接作为伤害事件。
4. 统计独立服装、武器和批次成本。只对活动实例模拟。真实场景另测同屏数量、低端机掉帧和休眠策略。九圆代理沿用持械骨架，换成长兵器或新角色时重新标定。

## 回归

```sh
CWANG=0 wang test tests/Battle.test.wang --strict -j 1
CWANG=0 wang test tests/Battle.test.wang --strict --native -j 1
```

同时执行 [性能审查](review.md)。对照原剑、冰蓝短枪和空手的图集页数、每点影响骨数及峰值三角形数。按角色数测批次、GPU 内存和帧时间，单角色离线报告无法证明满场性能。
