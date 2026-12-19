# 视听导航基准与评测指南

[主线论文](../README.md#papers) · [方法综述](survey.md) · [数据与工具](#resources) · [协议对照](#protocols) · [指标](#metrics) · [实证解读](#evidence) · [复现清单](#checklist)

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

## Protocols

### 先比输入，再比停止规则

以下参数来自链接中的具体配置。实验启动时还应核对覆盖参数和实际加载的检查点。

| 任务与配置 | 到底给了什么信息 | 空间或时间设置 | 先检查哪一项 |
| --- | --- | --- | --- |
| [AudioGoal](https://github.com/facebookresearch/sound-spaces/blob/main/configs/audionav/av_nav/mp3d/audiogoal.yaml) | 以声谱图提供目标线索，视觉输入另选 | MP3D 网格 1 m，最多 500 步 | 基线用 RGB、深度还是无视觉输入 |
| [AudioPointGoal](https://github.com/facebookresearch/sound-spaces/blob/main/configs/audionav/av_nav/mp3d/audiopointgoal.yaml) | 另给二维极坐标形式的相对目标信息 | 同样可用 MP3D 网格 | 额外的方向和距离显著改变定位难度 |
| [Semantic AudioGoal / SAVi](https://github.com/facebookresearch/sound-spaces/blob/main/configs/semantic_audionav/savi/mp3d/semantic_audiogoal.yaml) | 语义物体可只短暂发声，策略可学习位置与类别 | 网格 1 m，停止距离阈值 1 m，距离目标为 VIEW_POINTS | 检查哪些信号仅用于训练监督 |
| [SAVN-CE / MAGNet](https://github.com/yichenzeng24/SAVN-CE/blob/main/configs/savnce/magnet/mp3d/savnce_clean.yaml) | 连续位姿上的双耳观测与自运动 | 前进 0.25 m，转向 15°，每步 0.25 s，距离目标为 POINT，阈值 1 m | 位置连续仍可使用离散动作，500 步的运动预算与旧任务不同 |
| [DAV-Nav](https://github.com/robot-learning-freiburg/Dav-Nav) | 声源可以移动，还可能有噪声和干扰 | 记录目标与机器人速度、运动轨迹 | 追踪成功时刻与静态目标的最短路径定义能否对应 |
| [多目标导航](https://github.com/yichenzeng24/Multi-SAVN) | 多个发声物体都需要访问，声音可能在时间上重叠 | 记录目标数量、访问顺序和全程预算 | 单个目标到达率与整组完成率不能混用 |

**同为 1 米，终点集合可以不同。** SAVi 的上述配置计算到候选视点的距离，SAVN-CE 的上述配置计算到目标点的距离。设一台机器人停在柜子前，到最近合格视点为 0.4 m，到目标点为 1.2 m。假定其他条件均满足，按前一种口径可以成功，后一种则失败。这个例子是示意数值。

**传感器清单也不等同于推理输入。** 任务配置可能同时登记训练标签、评测信息和实际观测。可从 [SAVi 的策略实现](https://github.com/facebookresearch/sound-spaces/blob/main/ss_baselines/savi/ppo/policy.py#L383-L399) 追踪类别与位置估计如何进入模型，再检查训练器是否在测试时提供了真值。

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

**SWS 的分母。** [SoundSpaces 的 SWS 实现](https://github.com/facebookresearch/sound-spaces/blob/main/soundspaces/tasks/semantic_audionav_task.py#L214-L234) 将当前成功标记与模拟器的静音标记相乘。若按全部回合取平均，100 回合中有 40 个在静音时结束、其中 20 个成功，则 SWS 为 20%，而静音结束子集的条件成功率为 50%。前者还受策略何时停止的影响。对照 [SoundSpaces 的静音条件](https://github.com/facebookresearch/sound-spaces/blob/main/soundspaces/simulator.py#L334-L335) 与 [SAVN-CE 的起止时间窗](https://github.com/yichenzeng24/SAVN-CE/blob/main/savnce/sims/savnce_simulator.py#L642-L643) 可以看到，某些设定下尚未开始发声也属于无声。研究静音记忆时应另报最后一次听到目标后经过的步数。

进一步核查可读 [SPL 定义](https://arxiv.org/abs/1807.06757)、[Habitat-Lab v0.1.7 的成功判断](https://github.com/facebookresearch/habitat-lab/blob/v0.1.7/habitat/tasks/nav/nav.py#L500-L540) 和 [SoundSpaces 的 SNA 计数](https://github.com/facebookresearch/sound-spaces/blob/main/soundspaces/tasks/nav.py#L165-L202)。

## Evidence

### 同一项实验，换个指标会怎样？

下列两组数字均来自 Shi 等的 [AAAI 2025 论文](https://ojs.aaai.org/index.php/AAAI/article/view/33608)及[作者附录第 2 页](https://github.com/ZhanboShiAI/ENMuS/blob/main/Appendix.pdf)。数值沿用原表，SR、SPL 和 SNA 以百分制展示。两组使用不同数据集，解读限于各自表内。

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

## Checklist

### 复现一组可解释的结果

1. **锁定任务。** 选取[AV-Nav 的深度测试配置](https://github.com/facebookresearch/sound-spaces/blob/main/ss_baselines/av_nav/config/audionav/mp3d/test_telephone/audiogoal_depth.yaml)或 [SAVi 的训练与评测流程](https://github.com/facebookresearch/sound-spaces/tree/main/ss_baselines/savi)。前者指定 test_telephone、1000 个测试回合和加载检查点配置。核对运行后真正执行的回合数。
2. **固定回合。** 记录场景、起点、目标实例、音频片段、发声时间窗、干扰源与随机种子。在同一组回合上比较模型，分别保留未见房间和未听声音两种划分。
3. **检查观测。** 在已知声源位于右侧时试听双耳样本，转身后检查左右关系。记录音频窗长、动作耗时、传感器延迟与位姿来源，防止使用动作之后才可见的信息。
4. **逐层对照。** 至少比较视觉、音频、完整视听。再根据问题加入左右交换、目标静音、真值方位或理想地图。真值输入作为诊断上界单列。
5. **统一选模。** 在验证集选择检查点，再固定参数跑测试。报告多个种子的波动、失败回合和中断原因。若每栋建筑内有很多相似回合，可按建筑重采样估计区间。
6. **保留轨迹。** 记录首次走错门、最后听到声音、首次进入成功范围与最终 STOP 的时刻，区分定位错误、路径错误和停止错误。

建议每个回合至少记录以下字段，按项目补充传感器标定和环境版本。

```csv
run_id,seed,split,scene_id,episode_id,target_id,sound_id,onset_step,offset_step,distractor_ids,success,stop_reason,dtg_m,shortest_m,path_m,reference_actions,actions,silent_at_stop
```

[回到主线论文](../README.md#papers) · [研究问题与实验建议](survey.md#questions)
