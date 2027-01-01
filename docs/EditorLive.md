# 在桌面审阅共享项目

从当前源码构建桌面程序，按[桌面手册](StockDesktop.md)准备锁定字体。只加入自己信任的本机[协作会话](SharedSession.md)。描述文件包含连接凭据，不能提交或转发。

1. 在新的工作目录内放入一份原始 [ClockworkBirdMesh.spx](../examples/ClockworkBirdMesh.spx)，命名为 `Rig.spx`。把[翼部权重批次](../examples/Agent/Wing.batch.json)复制为 `Rig.spx.agent.json`。这个数据测试无需贴图。
2. 在该目录运行 `openspine session-host Rig.spx Published.spx`。等宿主生成相邻的 `Rig.spx.session`。输出文件需未被占用。
3. 用桌面打开 `Rig.spx`，暂停播放并结束编辑。在第二行工具栏点 **Live → Join**。面板显示客户端 ID、最近看到的版本、远端 SPX 摘要和本地规范模型摘要。旧版 SPX 规范化后摘要可能不同。
4. 点 **Review batch**，逐页查看每一项修改。点最后一页的 **Publish** 发布到共享历史，当前窗口也会获得一条可撤销的本地修改。示例把首个顶点的 Wing 权重从 30% 加到 35%。普通 **Agent → Apply** 只应用到本地。
5. 另一窗口点 **Check** 查看游标之后的变更数量，再点 **Pull**。只有已查看的版本和源摘要均匹配时才会接收快照。本地未同步的手工修改、磁盘内容变化或活动编辑都会阻止替换。之前拉取或发布且未经修改的状态可以直接接收下一次更新。每次不同的快照都能在本地撤销。
6. **Close** 或 Esc 只关闭面板，**Leave** 退出会话。关闭窗口也会尝试退出。宿主输出由最后一个客户端按会话协议完成。面板不会自动保存到磁盘。

桌面在点击时请求更新，窗口重绘不会访问网络。本地撤销、拖动、改名等手工操作不会推送给其他人。共享写入需要[摘要绑定的批次](AgentBatch.md)。遇到冲突或发布回执丢失，先点 **Check** 确认版本，再按需拉取。不要自动重放过期批次。更换宿主后需重新加入。

## 增量验收

用 `CWANG=0 wang test tests/EditorLive.test.wang --strict -j 1` 检查拉取保护、磁盘冲突和撤销，原生执行追加 `--native`。需要验证按钮和宿主联动时，从仓库根目录运行 `CWANG=0 wang build tests/EditorLiveProbe.wang -o build/live-probe`。只在上述步骤 1 和 2 准备的独立合成环境运行探针，要求使用原始 LF 文件，工作目录包含 `fonts/NotoSansSC-Regular.ttf`，宿主没有其他客户端。探针会发布样例批次，拉取并撤销，最后调用 `finish` 创建 `Published.spx`。该探针覆盖 840 × 580 内存表面和控件命中。实际窗口、硬件输入及跨平台行为需单独验证。
