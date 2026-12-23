# 视听导航基准与评测指南

[主线论文](../README.md#papers) · [方法综述](survey.md) · [数据与工具](#resources) · [协议对照](#protocols) · [指标](#metrics) · [实证解读](#evidence) · [多声源对照](#d2avn) · [复现清单](#checklist)

评测一个“听声找物”的系统，首先要写清四件事。目标怎样指定？声音什么时候出现？机器人可以怎样动？谁负责决定停止？这四项中任意一项发生变化，都可能改变成功率。

## Resources

### 从场景到评测回合

| 资源 | 提供什么 | 使用前还要确认什么 |
| --- | --- | --- |
| [Matterport3D](https://github.com/niessner/Matterport) · [Replica](https://github.com/facebookresearch/Replica-Dataset) | 真实室内三维重建，SoundSpaces 早期实验的场景来源 | 网格、语义标注、导航网格版本和数据使用条款 |
| [Habitat-Sim](https://github.com/facebookresearch/habitat-sim) · [Habitat-Lab](https://github.com/facebookresearch/habitat-lab) | 前者提供仿真与传感器，后者组织任务、数据和评测 | 老版本基线与新版模拟器的接口可能不同 |
| [SoundSpaces 1.0 数据说明](https://github.com/facebookresearch/sound-spaces/blob/main/soundspaces/README.md) | 预渲染 RIR、离散导航图、声音片段和回合定义 | 部分双耳 RIR 压缩包标为 867G，只覆盖图上可达节点；准备存储前先选场景与任务 |
| [SoundSpaces 2.0 API](https://github.com/facebookresearch/sound-spaces/blob/main/SoundSpaces2.md) · [示例](https://github.com/facebookresearch/sound-spaces/blob/main/examples/soundspaces2_quick_tutorial.ipynb) | 按声源、听者位姿、声学材质等在线计算响应 | 1.0 与 2.0 的响应有差异。连续渲染也不自动决定策略的动作空间 |
| [Sonicverse](https://github.com/StanfordVL/Sonicverse) | 基于 iGibson 的家庭环境视听仿真与交互 | 物体状态、模拟器版本和交互任务定义 |
| [VXN](https://github.com/HanqingWangAI/VXN) | 在统一环境中对照音频、图像、物体和语言目标 | 目标模态和共享训练任务是否相同 |
| [BeDAViN / ENMuS³](https://github.com/ZhanboShiAI/ENMuS) · [原始录音](https://zenodo.org/records/14486235) | 目标与干扰声素材、多源任务数据、模型和评测流程 | 原始录音、处理后的音频、混音分布和回合划分分别记录 |
| [SAVN-CE](https://github.com/yichenzeng24/SAVN-CE) · [安装与数据](https://github.com/yichenzeng24/SAVN-CE/blob/main/INSTALLATION.md) | 连续位姿下的语义寻声，含干净、干扰和噪声配置 | Habitat-Sim 音频分支、场景资源及时间步长 |
| [OmniEcho](https://github.com/PKU-VaLuE-Lab/OmniEcho) | 第一阶全景声与真实场景资料，覆盖空间问答和导航 | 分开报告问答准确率、导航样本结果与真机执行结果 |
| [STARSS23](https://arxiv.org/abs/2306.09126) · [视听 SELD 基线](https://github.com/sony/audio-visual-seld-dcase2023) | 带事件时空标注的真实视听记录 | 可以检查声事件定位与检测（SELD），没有动作反馈时无法直接测寻路成功率 |
| [ODAS](https://github.com/introlab/odas) · [Pyroomacoustics](https://github.com/LCAV/pyroomacoustics) | 阵列定位、跟踪与可控房间声学仿真 | 麦克风顺序、坐标系、采样率与通道间同步 |

**一个可运行的回合需要多种资产。** 以离散 SoundSpaces 为例，场景网格决定能看到什么，导航图决定可以走到哪里，单声道素材与指定收发位置及朝向的 RIR 卷积后得到双耳信号，回合文件再指定起点与目标。只拿到房间网格或一组音频都不足以复现整套基准。使用和再分发数据前请分别核对[作者列出的许可](https://github.com/facebookresearch/sound-spaces#license)。

**复现旧权重前，先查观测是怎样生成的。** [SoundSpaces 安装说明](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/INSTALLATION.md#L10-L48) 的常规安装使用 Habitat-Lab v0.2.2，但为匹配 1.0 的预训练模型，生成观测缓存时要求临时将 Habitat-Sim 和 Habitat-Lab 都切到 v0.1.7。另一处容易漏记的是声学材质。[SAVN-CE 的默认实现](https://github.com/yichenzeng24/SAVN-CE/blob/c6fc43034d6290f0794c8dd23befe5ad2f97923f/savnce/sims/savnce_simulator.py#L451-L468) 关闭了材质建模。若要比较墙面吸声差异，先按[作者说明](https://github.com/yichenzeng24/SAVN-CE/blob/c6fc43034d6290f0794c8dd23befe5ad2f97923f/INSTALLATION.md#L100-L108)核对开关和材质文件。

## Protocols

### 先比输入，再比停止规则

以下参数来自链接中的具体配置。实验启动时还应核对覆盖参数和实际加载的检查点。

| 任务与配置 | 到底给了什么信息 | 空间或时间设置 | 先检查哪一项 |
| --- | --- | --- | --- |
| [AudioGoal](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/configs/audionav/av_nav/mp3d/audiogoal.yaml) | 以声谱图提供目标线索，视觉输入另选 | MP3D 网格 1 m，最多 500 步 | 基线用 RGB、深度还是无视觉输入 |
| [AudioPointGoal](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/configs/audionav/av_nav/mp3d/audiopointgoal.yaml) | 另给二维极坐标形式的相对目标信息 | 同样可用 MP3D 网格 | 额外的方向和距离显著改变定位难度 |
| [Semantic AudioGoal / SAVi](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/configs/semantic_audionav/savi/mp3d/semantic_audiogoal.yaml) | 语义物体可只短暂发声，策略可学习位置与类别 | 网格 1 m，停止距离阈值 1 m，距离目标为 VIEW_POINTS | 检查哪些信号仅用于训练监督 |
| [SAVN-CE / MAGNet](https://github.com/yichenzeng24/SAVN-CE/blob/c6fc43034d6290f0794c8dd23befe5ad2f97923f/configs/savnce/magnet/mp3d/savnce_clean.yaml) | 连续位姿上的双耳观测与自运动 | 前进 0.25 m，转向 15°，每步 0.25 s，距离目标为 POINT，阈值 1 m | 位置连续仍可使用离散动作，500 步的运动预算与旧任务不同 |
| [DAV-Nav](https://github.com/robot-learning-freiburg/Dav-Nav) | 声源可以移动，还可能有噪声和干扰 | 记录目标与机器人速度、运动轨迹 | 追踪成功时刻与静态目标的最短路径定义能否对应 |
| [多目标导航](https://github.com/yichenzeng24/Multi-SAVN) | 多个发声物体都需要访问，声音可能在时间上重叠 | 记录目标数量、访问顺序和全程预算 | 单个目标到达率与整组完成率不能混用 |

### 离目标恰好 1 米，执行 STOP 算成功吗？

在表中两个语义寻声配置下，**恰好 1 米都算失败**。[Habitat-Lab v0.2.2](https://github.com/facebookresearch/habitat-lab/blob/v0.2.2/habitat/tasks/nav/nav.py#L543-L557) 和 [SAVN-CE 自带的实现](https://github.com/yichenzeng24/SAVN-CE/blob/c6fc43034d6290f0794c8dd23befe5ad2f97923f/habitat/tasks/nav/nav.py#L544-L558) 都要求调用 `STOP` 且距离**严格小于**阈值。再问一句，离哪里还有 1 米？

- **SAVi 按候选视点计。** `VIEW_POINTS` 取出[候选视点的位置](https://github.com/facebookresearch/habitat-lab/blob/v0.2.2/habitat/tasks/nav/nav.py#L979-L1004)，[离散模拟器](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/soundspaces/simulator.py#L703-L712)计算到最近视点的最短路径边数乘以网格间距。在上述 1 米网格上，隔一条边是 1 米，站在视点所在节点上才是 0 米。因此要走到某个合格视点节点再停。成功判断本身没有再检查相机此刻朝向哪里。
- **SAVN-CE 按目标点计。** `POINT` 取出[目标坐标](https://github.com/yichenzeng24/SAVN-CE/blob/c6fc43034d6290f0794c8dd23befe5ad2f97923f/habitat/tasks/nav/nav.py#L1001-L1017)，再求[沿可通行区域的最短距离](https://github.com/yichenzeng24/SAVN-CE/blob/c6fc43034d6290f0794c8dd23befe5ad2f97923f/savnce/sims/savnce_simulator.py#L891-L907)。举例来说，若隔墙直线距离只有 0.6 米，绕门仍需走 2 米，此时停下会失败。穿门后最短距离降到 0.8 米，再停就能成功。

**两边都给 500 步，转弯的代价相同吗？** 假设前方无障碍，先原地转 90°，再直走 1 米，暂不计 `STOP`。[离散模拟器](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/soundspaces/simulator.py#L499-L516)在 1 米网格上用 1 次转向和 1 次前进，共 2 个动作。按表中连续环境的配置，要转 6 次、前进 4 次，共 10 个动作，经过 2.5 秒。在这个连续环境中，若铃声只剩 1 秒，机器人转过 60° 时铃声就停了。

**哪些观测真的进入策略？** 在 [SAVi 的评测循环](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/ss_baselines/savi/ppo/ppo_trainer.py#L845-L860)里，`category` 和 `pointgoal_with_gps_compass` 可用作真值，供记录预测误差。[策略构造目标向量时](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/ss_baselines/savi/ppo/policy.py#L381-L400)按开关读取类别和位置的估计值。再看[拼接输入特征的代码](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/ss_baselines/savi/ppo/policy.py#L439-L450)，只有打开 `_use_category_input` 时，这一步才直接加入类别标签。要判断策略是否拿到了答案，应同时核查任务字段与模型开关。

## Metrics

令 $N$ 为回合数，$S_i$ 表示第 $i$ 个回合是否成功，$L_i$ 为起点到目标的参考最短路，$P_i$ 为实际走过的路程，$A_i^*$ 和 $A_i$ 分别为参考和实际动作数。以下写法假定参考路程与动作数为正。

$$
\mathrm{SR}=\frac{1}{N}\sum_i S_i,\qquad
\mathrm{SPL}=\frac{1}{N}\sum_i S_i\frac{L_i}{\max(L_i,P_i)},\qquad
\mathrm{SNA}=\frac{1}{N}\sum_i S_i\frac{A_i^*}{\max(A_i^*,A_i)}.
$$

| 指标 | 回答的问题 | 容易遗漏的细节 |
| --- | --- | --- |
| SR ↑ | 多少回合按规则成功？ | 是否必须主动 STOP、成功半径、超时和失败分母 |
| SPL ↑ | 成功时走了多少冤枉路？ | 原地转向几乎不增加平移路径；失败回合计零 |
| SNA ↑ | 成功时花了多少动作？ | 参考动作序列、转向粒度和 STOP 计数都影响结果 |
| DTG ↓ | 结束时离目标还有多远？ | 测地距离或欧氏距离，目标点或可观察视点 |
| NA | 平均执行了多少动作？ | 提前误停也会减少动作，需与 SR 合读 |
| SWS ↑ | 成功且停止时目标无声的回合占多少？ | 确认分母和“静音”的判定时刻 |

**算一遍。** 两个回合中，第一个成功，最短路 6 m、实际 9 m，参考 12 步、实际 24 步。第二个失败。于是 SR 为 50%，SPL 为 33.3%，SNA 为 25%。如果第一回合多原地旋转 6 步，其他条件不变，SPL 仍为 33.3%，SNA 降为 20%。因此只看 SPL 可能漏掉机器人原地找方向的代价。

**参考值从哪里来？** [Habitat-Lab 的 SPL 实现](https://github.com/facebookresearch/habitat-lab/blob/v0.2.2/habitat/tasks/nav/nav.py#L588-L622) 在回合开始时读取到目标的距离，随后逐步累加相邻位置间的欧氏距离。[SoundSpaces 的 SNA 实现](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/soundspaces/tasks/nav.py#L185-L201) 从回合元数据读取 `num_action` 作为参考值，每次更新指标都给实际动作计数加一。仅凭路径长度除以前进步长，无法还原转向等动作。另见 [SPL 原始定义](https://arxiv.org/abs/1807.06757)。

### SWS 高就说明记忆好吗？

**先查分母。** [SoundSpaces 的 SWS 实现](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/soundspaces/tasks/semantic_audionav_task.py#L214-L234) 将成功标记与静音标记相乘，[SAVi 评测脚本](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/ss_baselines/savi/ppo/ppo_trainer.py#L993-L1005) 对所有已记录的回合取平均。100 回合中有 40 个在静音时结束，其中 20 个成功，则 SWS 为 20%，而静音结束子集的成功率为 50%。即使导航路线不变，晚几步再停也可能改变 SWS。

**再查时间边界。** [SoundSpaces 模拟器](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/soundspaces/simulator.py#L334-L335) 在步计数严格大于 `duration` 时才标记静音。[SAVN-CE 模拟器](https://github.com/yichenzeng24/SAVN-CE/blob/c6fc43034d6290f0794c8dd23befe5ad2f97923f/savnce/sims/savnce_simulator.py#L641-L662) 按左闭右开的发声区间判断。假设每步 0.25 秒，目标从 0.5 秒响到 1.5 秒，起止步就是 2 和 6。第 0、1 步尚未开始，第 2 至 5 步在发声，第 6 步起已经结束。前后两个无声时段都会触发静音标记。

**最后查实际音频。** SAVN-CE 的[静音指标](https://github.com/yichenzeng24/SAVN-CE/blob/c6fc43034d6290f0794c8dd23befe5ad2f97923f/savnce/tasks/nav.py#L67-L88)读的是发声时间窗标记。[音频合成代码](https://github.com/yichenzeng24/SAVN-CE/blob/c6fc43034d6290f0794c8dd23befe5ad2f97923f/savnce/sims/savnce_simulator.py#L828-L880)会把此前的混响尾音累加到后续片段，还可能叠加噪声。若要测静音记忆，应把从未听到目标的回合单列，再按最后一次辨认出目标声到停止之间的时长分组，说明判定方法。

## Evidence

### 同一项实验，换个指标会怎样？

下列数字来自 Shi 等的 [AAAI 2025 论文](https://ojs.aaai.org/index.php/AAAI/article/view/33608)及[作者附录第 2 页](https://github.com/ZhanboShiAI/ENMuS/blob/2cf856cd4c8c604edee232c1180e299ca96a112c/Appendix.pdf)。数值沿用原表，SR、SPL 和 SNA 以百分制展示。两组实验使用不同数据集，解读限于各自的实验设置。

**先分开看听觉与导航。** 附录表 3 给出了声音事件描述器的方向误差（DE），表 2 给出了完整 ENMuS³ 的导航结果。把 BeDAViN 的各场景类别逐一对齐，可以同时看出“听偏多少度”和“多少次能成功”。

| BeDAViN 场景 | DE（度）↓ | SR ↑ | SPL ↑ |
| --- | ---: | ---: | ---: |
| 单声源 | 15.7 | 79.3 | 44.1 |
| 多声源 | 24.9 | 46.5 | 24.0 |
| 噪声 | 63.2 | 18.0 | 8.8 |

从单声源到多声源，平均方向误差增加 9.2°，成功率下降 32.8 个百分点。前者按音频帧评估，后者按回合评估。仅有这两张汇总表，还无法判断失败的回合是否恰好来自测向误差最大的片段。可进一步按回合关联首次分岔前的方向误差、选门动作和最终结果。

**实验一 · BeDAViN 上的消融，附录表 2。** 在多声源场景中，去掉声音事件描述器（SEDesc）和去掉多尺度场景记忆 Transformer（MSMT）有不同后果。

| 多声源配置 | SR ↑ | SPL ↑ | NA | SNA ↑ | DTG ↓ |
| --- | ---: | ---: | ---: | ---: | ---: |
| 去掉 SEDesc | 42.3 | 22.9 | 131.2 | 30.8 | 6.4 |
| 去掉 MSMT | 47.6 | 25.3 | 124.1 | 34.9 | 5.6 |
| 完整 ENMuS³ | 46.5 | 24.0 | 116.9 | 35.0 | 6.0 |

相对去掉 SEDesc 的配置，完整模型的 SR 高 4.2 个百分点，平均少用 14.3 个动作。相对去掉 MSMT 的配置，完整模型平均少用 7.2 个动作，SR 却低 1.1 个百分点。若只选动作最少的模型，会漏掉另一配置在成功率与路径效率上的优势。原表未给出这些差值的置信区间，不能据此断言统计显著性。

**实验二 · SAVi 数据集上的单目标寻声，附录表 4 和表 5。** 作者在此将干扰声作为背景噪声。

| 方法 | 无背景噪声 SR | 有背景噪声 SR | 无背景噪声 SPL | 有背景噪声 SPL |
| --- | ---: | ---: | ---: | ---: |
| AV-Nav | 18.0 | 4.0 | 13.4 | 2.4 |
| SAVi | 24.8 | 11.8 | 17.2 | 7.4 |
| ENMuS³ | 26.8 | 12.6 | 18.8 | 8.0 |

ENMuS³ 相对 SAVi 的 SR 优势从 2.0 个百分点缩小到 0.8 个百分点。加入背景噪声后，ENMuS³ 自身下降 14.2 个百分点。若目标是在嘈杂家庭中部署，先测目标环境的干扰分布，可能比依据干净场景的排名选模型更有帮助。

**读表自检。** 按[上面的定义](#metrics)，若回合、权重和量纲相同，单回合的路径与动作折扣都不超过 1，因此 SPL 和 SNA 各自都不能超过 SR。附录表 4 的 Random 行列出 SR 1.4、SPL 3.5，值得回查原始日志或评测口径。这里保留原文数字供核对，未将该行用于方法比较。

### D2AVN

**同样用双耳输入，导航成功率提高了多少？** [D2AVN](https://arxiv.org/abs/2612.30171) 先估计指定声音从哪些方向传来，再结合深度图和运动历史选择行动方向。下表摘自[作者的 Navigation Results](https://stephenmao0927.github.io/d2avn/#results)（[表格与实验说明源码](https://github.com/stephenmao0927/d2avn/blob/main/index.html#L61-L77)）。每种方法都跑相同的 500 个回合，覆盖导航训练没有使用的 10 个 Matterport3D 场景。每回合有一个目标声和 2 至 7 个干扰声。这是作者自建的测试集，不能把下表的 ENMuS³ 和上面的 BeDAViN 分数直接相减来衡量方法改进。

| 方法 | 音频输入 | SR ↑ | SPL ↑ | SNA ↑ |
| --- | --- | ---: | ---: | ---: |
| ENMuS³ | 双耳 | 12.4% | 0.0655 | 0.0361 |
| MAGNet | 双耳 | 14.8% | 0.1132 | 0.0596 |
| D2AVN | 双耳 | 26.4% | 0.1748 | 0.1182 |
| D2AVN | 一阶全景声（FOA） | 42.6% | 0.22905 | 0.15950 |

- **百分点和相对增幅。** 只看双耳输入，MAGNet 成功 74 次，D2AVN 成功 132 次。多成功 58 次，意味着 SR 提高 58 ÷ 500 = **11.6 个百分点**。若以原来的 74 次为分母，相对增幅约为 78.4%。论文摘要中的 54.4% 则来自 SPL 的相对增幅，即 (0.1748 − 0.1132) ÷ 0.1132。
- **输入和训练历史。** FOA 行的 SR 比双耳 D2AVN 高 16.2 个百分点，但两种配置的训练历史也不同，方位分箱数分别为 24 和 12。要估计单独改变音频格式的效果，需要进一步控制训练条件和方位分辨率。
- **推理时绕过模块和重新训练。** 在 FOA 设置下，推理时绕过将到达方向转换为行动偏好的 DREAM 模块，SR 从 42.6% 降到 30.2%。去掉它再从头训练，SR 为 31.2%。前一个实验考查已训练策略对该模块的依赖，后一个实验允许其余部分重新适应。

## Checklist

### 复现一组可解释的结果

1. **锁定任务。** 选取[AV-Nav 的深度测试配置](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/ss_baselines/av_nav/config/audionav/mp3d/test_telephone/audiogoal_depth.yaml)或 [SAVi 的训练与评测流程](https://github.com/facebookresearch/sound-spaces/tree/main/ss_baselines/savi)。前者指定 test_telephone、1000 个测试回合和加载检查点配置。核对运行后真正执行的回合数。
2. **固定回合。** 记录场景、起点、目标实例、音频片段、发声时间窗、干扰源与随机种子。在同一组回合上比较模型，分别保留未见房间和未听声音两种划分。
3. **检查观测。** 在已知声源位于右侧时试听双耳样本，转身后检查左右关系。记录音频窗长、动作耗时、传感器延迟与位姿来源，防止使用动作之后才可见的信息。
4. **逐层对照。** 至少比较视觉、音频、完整视听。再根据问题加入左右交换、目标静音、真值方位或理想地图。真值输入作为诊断上界单列。
5. **统一选模与动作选择方式。** 在验证集选择检查点，再固定参数跑测试。[SAVi 的评测循环](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/ss_baselines/savi/ppo/ppo_trainer.py#L801-L820) 虽已调用 `eval()`，仍向策略传入 `deterministic=False`，[按动作分布采样](https://github.com/facebookresearch/sound-spaces/blob/287184fd7067a0385558492716355c54875500ee/ss_baselines/savi/ppo/policy.py#L42-L63)。切换成每步选最大概率动作会改变评测协议。报告多个种子的波动、失败回合和中断原因。若每栋建筑内有很多相似回合，可按建筑重采样估计区间。
6. **保留轨迹。** 记录首次走错门、最后听到声音、首次进入成功范围与最终 STOP 的时刻，区分定位错误、路径错误和停止错误。

建议每个回合至少记录以下字段，按项目补充传感器标定和环境版本。

```csv
run_id,seed,split,scene_id,episode_id,target_id,sound_id,onset_step,offset_step,distractor_ids,success,stop_reason,dtg_m,shortest_m,path_m,reference_actions,actions,silent_at_stop
```

[回到主线论文](../README.md#papers) · [研究问题与实验建议](survey.md#questions)
