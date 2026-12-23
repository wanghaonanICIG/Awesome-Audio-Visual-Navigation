# Awesome Audio-Visual Navigation

[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
[![Papers](https://img.shields.io/badge/papers-151-006b68)](#papers)
[![Contributions welcome](https://img.shields.io/badge/contributions-welcome-23568a)](#contributions)
[![Last commit](https://img.shields.io/github/last-commit/wanghaonanICIG/Awesome-Audio-Visual-Navigation)](https://github.com/wanghaonanICIG/Awesome-Audio-Visual-Navigation/commits/main/)

**视听导航综述与论文库** · 从双耳定位、地图与记忆，到连续环境、语言交互与真实机器人。

A curated reading list on embodied audio-visual navigation, with Chinese research notes, benchmark comparisons, code and BibTeX.

## Contents

[导读](#overview) · [入门核心知识](#入门核心知识) · [动手实验](docs/practice.md) · [原理图解](#visual-guide) · [专题综述](docs/survey.md) · [任务与评测](docs/benchmarks.md) · [相关综述](#surveys) · [主线论文](#papers) · [支撑研究](docs/related.md) · [项目](#projects) · [引用](#citation) · [贡献](#contributions)

**按年份读主线**　[2026](#2026) · [2025](#2025) · [2024](#2024) · [2023](#2023) · [2022](#2022) · [2021](#2021) · [2020](#2020) · [2014](#2014)

**按研究问题读**　[声源在哪里](docs/survey.md#localization) · [怎样绕路](docs/survey.md#planning) · [如何融合视听特征](docs/survey.md#fusion) · [声音消失怎么办](docs/survey.md#memory) · [多个声音听谁的](docs/survey.md#mixtures) · [语言能补什么](docs/survey.md#language) · [如何迁移到真机](docs/survey.md#transfer)

## Overview

电话在墙的另一侧响了三秒。机器人能听出电话在右前方，可眼前是一堵墙，最近的门反而在身后。它需要先远离电话，穿过门洞，再根据已经走过的路线，找到不再响铃的那一部电话。

![视听导航示例：从听声辨位到选择门洞，铃声停止后更新目标位置，最后确认目标并停下](assets/episode.svg)

**视听导航（Audio-Visual Navigation，AVN）** 研究智能体怎样利用听觉和视觉决定下一步动作。声音能提示视野外发生了什么，视觉能揭示哪里可以走。移动又会改变下一次听到的声场、看到的物体和两者的相对方向。上图虚线仅表示目标方位，实际声音可能经门洞和墙面反射到达。

## 入门核心知识

先试着回答一个问题。**电话在右前方，机器人为什么应该先向后转？** 要解释这个动作，需要分清三个量。声波从哪个方向传来，电话可能在哪个位置，机器人下一步能走到哪里。下面沿用上图的例子，从传感器读数一步步推到动作。

[任务与观测](#任务与观测) · [从波形听出方向](#从波形听出方向) · [从图像找到通路](#从图像找到通路) · [转身后更新记忆](#转身后更新记忆) · [融合与决策](#融合与决策) · [读懂实验结果](#读懂实验结果) · [选论文读](#reading-paths)

> **想边读边试？** 在仓库根目录运行 `python3 examples/listen.py`，只需 Python 3.8+ 标准库。把采样率从 16 kHz 提到 32 kHz，机器人反而停在了错误的格子。为什么再向南走一米就能找回电话？[动手实验](docs/practice.md)用两段合成脉冲演示这个反例，并列出地图、计算步骤和预期输出。

### 任务与观测

一次从起点出发、寻找目标、直到停止或耗尽预算的尝试叫作一个**回合（episode）**。每一步，机器人接收观测，更新对环境的判断，选一个动作，再从新位置观察。比如转身虽然没有缩短距离，却可能让门洞进入视野，也能让机器人从另一个朝向听同一段铃声。

| 读论文时先找什么 | 找电话时的例子 | 容易混淆的地方 |
| --- | --- | --- |
| 目标（goal） | 找到刚才响过的那部电话 | 同一房间里另一部电话可能长得一样 |
| 观测（observation） | 左右耳录音、彩色图像，部分任务还给深度和自身运动信息 | 论文插图里的俯视地图和目标坐标可能只有模拟器知道 |
| 动作（action） | 前进、左转、右转、停止（STOP） | 连续空间中也可以每次只前进固定距离或转固定角度 |
| 成功条件 | 在规定步数内到达允许的位置并按要求停止 | 有的任务按声源点判定，有的按能观察到物体的一组位置判定 |

很多论文将这个过程写成**部分可观测马尔可夫决策过程（POMDP）**。房间布局、电话位置和机器人位姿构成环境状态的一部分。摄像头看不穿墙，麦克风也未必能分清回声，因此当前观测只能揭示部分状态。两台机器人眼前都是一面墙，其中一台刚经过门洞，另一台还没见过门，它们合理的下一步就可能不同。这也是模型需要记忆的原因。

在 **AudioGoal** 中，机器人靠声音寻找目标。**AudioPointGoal** 额外告知目标的相对方向和距离。到了 **Semantic AudioGoal**，发声物体可能很快安静下来，机器人要把先前听到的声音和后来看到的物体联系起来。读结果表前先核对[具体任务给了哪些信息](docs/benchmarks.md#protocols)。

### 从波形听出方向

**先读懂一张声谱图。** 麦克风把随时间变化的声压转换成电信号，再按固定频率采样。采样率 16 kHz 表示每个通道每秒有 16,000 个采样点。取 25 毫秒就得到 400 个点，每隔 10 毫秒向前滑动 160 个点，相邻两段会重叠。给每段加窗以减轻边界突变的影响，再做傅里叶变换，就得到短时傅里叶变换（STFT）。每个频率分量都有幅度和相位，幅度反映该分量有多强，相位描述它在振动周期中的位置。把每段的频谱按时间排起来，横轴是时间，纵轴是频率，颜色通常表示幅度或功率的大小。

把左右耳分开看，同一声铃响会留下几种空间线索。

| 线索 | 怎样理解 | 使用时的限制 |
| --- | --- | --- |
| 双耳时间差（ITD） | 同一个起音先到右耳，再到左耳，支持声音从右侧传来的判断 | 两个对称的麦克风可能给前后两个方向测出相同的时差 |
| 双耳声级差（ILD） | 头部遮挡会让远侧耳朵收到的某些频段更弱，高频通常更明显 | 受频率、设备形状和两路增益影响 |
| 双耳相位差（IPD） | 在同一时刻、同一频率比较左右声波各自振动到周期中的哪一步 | 相差一整圈会得到相同相位。只保存幅度谱也会丢掉显式相位信息 |

**算一次时差。** 假设两只麦克风相距 18 厘米，声速约为 343 米/秒。忽略头部影响，直达声到两只麦克风的路程差最多为 18 厘米，所以时差上限约为 0.18 ÷ 343 ≈ 0.525 毫秒，在 16 kHz 下约为 8.4 个采样间隔。若右耳早收到 4 个采样间隔，路程差约为 343 × 4 ÷ 16,000 ≈ 8.6 厘米。这个数只告诉我们两条传播路径相差多远，电话本身可能在几米以外。

**能数声谱图的列来测时差吗？** 上例相邻两列相隔 10 毫秒，约为最大双耳时差的 19 倍。同一声铃响很可能落在左右两张图的同一列，直接数列分不出谁先听见。可以回到原始波形，用互相关比较左右声道在不同偏移下有多相似，再用[两次时差估计电话的位置](docs/practice.md#2-两条射线在哪里相交)。

**隔着墙会怎样？** 想象在电话处发出一次极短的脉冲，记录每只耳朵随后收到的直达声、反射声和逐渐衰减的尾音。这份记录叫房间脉冲响应（RIR）。固定收发位置和朝向时，把干净铃声与左右耳各自的 RIR 做卷积，相当于把许多延迟和强弱不同的铃声副本叠加起来。墙挡住直达声时，最强的声波可能从门洞传来。此时应保留多个可能的目标位置，移动后再听一次。试试[给同一声铃响叠加不同强度的回声](docs/practice.md#回声会把方向带偏吗)，观察估计方向何时翻转。

[进一步了解声源定位](docs/survey.md#localization)

### 从图像找到通路

彩色图像（RGB）能帮助识别电话、墙和门框。深度图（Depth）给出各像素对应的距离信息。两者配合，机器人可以检查门框内是可穿过的空隙，还是一扇关着的门。

1. **把像素放回空间。** 相机内参描述像素与观察方向的关系。以沿光轴的深度为例，若焦距为 500 像素，某点在图像主点右侧 100 像素，深度为 2 米，那么它在相机坐标系中向右偏了 100 ÷ 500 × 2 = 0.4 米。再根据相机的安装位置和朝向，把这个点换算到机器人坐标系。
2. **画出能走的区域。** 结合相机高度和地面位置，筛出会挡住机器人身体的障碍。将多条深度射线的观测投到俯视网格，区分空闲、占据和未知。射线到达墙面前的空间有通行证据，墙后的空间仍然未知。还要给机器人身体留出宽度，例如直径 60 厘米的底盘无法穿过 50 厘米的缝隙。
3. **选一个能到达的中间点。** 若地图已知，可以把可走的格子连成图，用 A* 搜索路线。它同时考虑从起点走到当前格子的代价和从这里到终点的估计代价。若地图只画了一半，可以先去已知空地与未知区域的交界处观察，这种交界叫作探索前沿（frontier）。

回到开头，右前方的墙排除了直行。转身发现门洞后，机器人可以把门前的空地选作**航点（waypoint）**，穿门后再规划下一段。电话是最终目标，门前空地是当前航点，转身是眼下要执行的动作。[进一步了解地图与规划](docs/survey.md#planning)

### 转身后更新记忆

**位姿（pose）** 同时包含位置和朝向。描述目标时，机器人坐标系随身体一起转，地图坐标系则固定在环境中。这个坐标练习先忽略障碍物，假设电话静止，机器人已经通过多次观测估出了距离和方向。下面用向东和向北的距离记录地图位置，单位为米。

| 时刻 | 机器人在地图中的位置和朝向 | 电话在地图中的估计位置 | 从机器人看电话 |
| --- | --- | --- | --- |
| 铃声响起 | (0, 0)，面北 | (2, 3) | 右 2 米、前 3 米 |
| 铃声停止，原地右转 90° | (0, 0)，面东 | (2, 3) | 左 3 米、前 2 米 |
| 假设前方可走，再向东走 1 米 | (1, 0)，面东 | (2, 3) | 左 3 米、前 1 米 |

自己算最后一行时，先用电话位置减去机器人位置，得到向东 1 米、向北 3 米。此时面朝东，北方就在左手边。若始终照着第一行的“右前方”走，转弯后就会追错方向。

实际中，轮子打滑会让累计位移有误差，听到的方向也有误差。可以在地图上给每个格子分配一个“电话在这里”的概率。只听到方位时，一片扇形区域都有可能。换位置后再听，两个方向都支持的格子会更可信。铃声停止后，机器人仍能用自己的移动更新相对方位，看到电话时再核对候选位置。[进一步了解静音记忆](docs/survey.md#memory)

### 融合与决策

读模型结构图时，沿着箭头找出**输入、记忆、动作**。以铃声停下、机器人刚转身看到门洞的那一帧为例。

- **编码器（encoder）提取线索。** 音频编码器把双耳声谱图压缩成一组数，视觉编码器处理 RGB 或深度图。每组数叫特征向量。训练时可以让模型额外预测声音类别和相对方向，检查特征是否保留了这两类信息。
- **融合（fusion）关联线索。** 最简单的做法是把两组向量拼起来交给下一层。交叉注意力（cross-attention）还可以让声音特征对图像不同区域分配权重。例如用先前的铃声特征去匹配桌上的电话。要验证模型是否用到了声音的方向，可以固定相机和画面中两部相同的电话，让同一段铃声先后从不同电话发出，比较模型选中的目标是否随之改变。再固定发声位置、只换铃声音色，就能单独考查它对陌生声音的适应能力。
- **记忆（memory）保留过去的证据。** 循环神经网络如 GRU 用上一时刻的内部状态和当前输入更新记忆。Transformer 可以从保留的历史观测中挑出与当前决策相关的片段。显式地图则能直接记录候选目标和走过的区域。转身后需要把历史方向与当前朝向对齐。
- **策略（policy）选择动作。** 有的模型直接输出前进、转向、停止各自的概率。有的先预测航点，再由规划器生成动作。读 [AV-WaN](https://arxiv.org/abs/2008.09622) 时，可以沿着“预测门前的空地 → 规划到门口的路线 → 执行第一步”理解两层决策。

**模型怎么学会绕路？** 模仿学习用专家示范作为标签，例如在墙前示范转身。强化学习让机器人自己尝试，根据整段经历获得的累计奖励调整策略。假如奖励只看机器人和电话之间的直线距离，走向身后的门会暂时受罚。若训练时有完整地图，可以改用沿可通行路线的最短距离来计算进展。这样即使直线距离变长，绕向门口也可能获得正奖励。

论文里常见的 **PPO（近端策略优化）** 是一种强化学习算法。它把实际获得的回报与模型原先的预期比较，倾向于提高表现超出预期的动作的概率，并通过裁剪目标函数抑制过大的策略更新。读训练配置时，分开记录哪些量用来算奖励、哪些量会送进策略。模拟器能算出最短路，并不意味着测试时机器人也拿到了地图。

### 读懂实验结果

**成功率（SR）** 衡量多少回合成功。**按路径长度加权的成功率（SPL）** 还考虑绕了多少路。每个失败回合记 0 分，成功回合用最短可行路径长度除以它和实际行走长度中的较大值，最后对所有回合取平均。

| 回合 | 最短可行路径 | 实际行走 | 结果 | 对 SPL 的单回合得分 |
| --- | --- | --- | --- | --- |
| A | 6 米 | 6 米 | 成功停止 | 1 |
| B | 6 米 | 12 米 | 成功停止 | 0.5 |
| C | 6 米 | 8 米 | 走过目标却未按要求停止 | 0 |

三次尝试的 SR 为 2 ÷ 3 ≈ 66.7%，SPL 为 (1 + 0.5 + 0) ÷ 3 = 50%。如果机器人原地转了很多圈，行走长度可能几乎不变。这时还要看动作数或耗时。跨论文比较时，先确认测试房间、声音素材、传感器、步数预算和停止规则一致。[查看指标公式与评测清单](docs/benchmarks.md#metrics)

**读完可以做三个小实验。** 先写下预测，再设计只改变一个条件的对照，观察哪一步开始出错。

| 改变的条件 | 先预测会发生什么 | 用什么证据检查 |
| --- | --- | --- |
| 把同一段双耳录音的左右通道互换 | 左右方向线索翻转，铃声类别保持不变 | 比较预测方位和类别，避开正前方等左右对称样本 |
| 铃声结束后在同一位置转身 | 静止目标的地图位置应保持稳定，相对方位应随转身变化 | 对照上面的位姿表，逐步记录目标估计 |
| 房间不变，换成训练中没听过的铃声 | 若模型依赖特定录音，定位可能变差 | 固定起点和目标，控制音量与时长，分别对比角度误差和导航成功率 |

带着这三个问题读 [SoundSpaces](https://arxiv.org/abs/1912.11474) 的观测设置、[AV-WaN](https://arxiv.org/abs/2008.09622) 的航点预测和 [SAVi](https://arxiv.org/abs/2012.11583) 的目标记忆，再回看[五张原理图](#visual-guide)。

### Reading paths

| 想解决的问题 | 建议依次精读 | 读完应能解释 |
| --- | --- | --- |
| 如何从零搭建寻声智能体？ | [Look, Listen, and Act](https://arxiv.org/abs/1912.11684) → [SoundSpaces](https://arxiv.org/abs/1912.11474) → [AV-WaN](https://arxiv.org/abs/2008.09622) | 声源坐标、可达航点和底层动作的区别 |
| 如何记住已经沉默的目标？ | [SAVi](https://arxiv.org/abs/2012.11583) → [SAVN-CE](https://arxiv.org/abs/2603.19660) → [Soundless but Not Lost](https://doi.org/10.1145/3767308.3836109) | 机器人转弯后如何更新旧观测 |
| 如何区分干扰声、移动声源与多个任务目标？ | [SAAVN](https://arxiv.org/abs/2202.10910) → [DAV-Nav](https://arxiv.org/abs/2111.14843) → [Sound Direction Map](https://arxiv.org/abs/2308.00219) → [ENMuS³](https://ojs.aaai.org/index.php/AAAI/article/view/33608) | 何时应忽略、追踪或依次访问声源 |
| 如何让机器人听懂求助或指令？ | [AVLEN](https://arxiv.org/abs/2210.07940) → [AVLMaps](https://arxiv.org/abs/2303.07522) → [RILA](https://rila-savn.github.io/RILA/) → [RAO-Nav](https://arxiv.org/abs/2609.32224) | 人类回答、地图先验与在线感知各提供了什么 |
| 如何规划部署实验？ | [SoundSpaces 2.0](https://arxiv.org/abs/2206.08312) → [频带自适应迁移](https://arxiv.org/abs/2405.02821) → [BCNav](https://arxiv.org/abs/2609.37084) | 声学误差与运动控制误差应怎样分别测量 |

**想先看实验？** 从[同一数据集上的单源、混合声与噪声对照](docs/benchmarks.md#evidence)开始，试着[用 500 个回合区分百分点和相对增幅](docs/benchmarks.md#d2avn)，再看[为什么相同的 1 米阈值可能代表不同任务](docs/benchmarks.md#protocols)。

## Visual guide

**五张图读懂视听导航**　[任务演变](#任务演变) · [双耳定位](#双耳定位) · [静音记忆](#静音记忆) · [多声源干扰](#多声源干扰) · [多模态地图](#多模态地图)　｜　[跳到论文年表 ↓](#papers)

### 任务演变

**当目标不再持续发声，机器人还剩下哪些线索？** 先看黄线和蓝线的交界，再看红色网格点是否还在。

![三种任务的俯视路线对照。AVN 沿网格持续听声，SAVN 在静音后沿网格寻找目标，SAVN-CE 允许连续空间移动。](assets/figures/tasks.jpg)

从左到右，紫色起点和绿色终点之间的约束发生了两次变化。图 a 中机器人全程能听见目标。图 b 中铃声提前停止，剩下的蓝色路段需要靠记忆和视觉完成。图 c 中机器人还可以在网格点之间移动，需要随着自身位姿变化更新目标估计。

*图源 · Yichen Zeng 等，[SAVN-CE](https://arxiv.org/abs/2603.19660)，CVPR 2026。[作者原图](https://github.com/yichenzeng24/SAVN-CE/blob/c6fc43034d6290f0794c8dd23befe5ad2f97923f/assets/figs/fig0.png)转为白底 JPEG，便于深色模式阅读。[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)*

### 双耳定位

**换一段从未听过的铃声，模型还能找到电话吗？** SA2GVAN 让两个辅助任务分别控制模型应该保留和弱化的信息。

![SA2GVAN 网络结构。深度图与双耳声谱图经过编码和时序建模，位置预测与带梯度反转的音频分类分支共同约束导航策略。](assets/figures/sa2gvan.png)

看**绿色分支**的反向箭头。分类器努力识别声音类别，梯度反转让音频编码器朝相反方向学习，降低特征对类别的依赖。**红色分支**同时要求模型预测声源位置。这样即使换了音色，右侧策略网络仍有空间线索可用。若任务要求从多个声源中认出电话，类别信息就又有了价值。

*图源 · Hongcheng Wang 等，[SA2GVAN](https://arxiv.org/abs/2304.10773)，IEEE RA-L 2023。[作者网络图 PDF](https://github.com/wwwwwyyyyyxxxxx/SA2GVAN/blob/4e7ed4f6cba4ae266a0bf2e64564a447e9f7cd0e/assets/Network16.pdf)整页转为 PNG。[项目许可](https://github.com/wwwwwyyyyyxxxxx/SA2GVAN/blob/4e7ed4f6cba4ae266a0bf2e64564a447e9f7cd0e/LICENSE)*

### 静音记忆

**铃声停止后，机器人又转了一个弯。刚才在右边的目标现在在哪儿？** MAGNet 将估计目标和选择动作分成两条相互连接的路径。

![MAGNet 下方的目标描述网络整合历史声音、动作和位姿，上方的策略网络将目标描述与场景记忆结合后选择动作。](assets/figures/magnet.png)

从**下方的 Episodic Memory** 开始读。模型结合双耳音频、动作和位姿，推断目标的类别、方向和距离。沿向上的箭头看，目标描述进入 **Scene Memory**，与视觉等观测一起供策略选择下一步。这样，听到铃声时记录的方向就能随机器人转身而更新。[用一次 90° 转弯手算位置变化 →](docs/survey.md#memory)

*图源 · Yichen Zeng 等，[SAVN-CE / MAGNet](https://arxiv.org/abs/2603.19660)，CVPR 2026。[作者原图](https://github.com/yichenzeng24/SAVN-CE/blob/c6fc43034d6290f0794c8dd23befe5ad2f97923f/assets/figs/fig2.png) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)*

### 多声源干扰

**走到声音附近，就算找对目标了吗？** 同一行的四个智能体面对相同的场景。绿色方块是起点，红色方块是目标，黄色方块是背景噪声源，黄色圆形箭头标出最终位置与朝向。

![ENMuS³ 论文附录的噪声场景轨迹对照。两行分别展示四种方法在同一组起点、目标和干扰声条件下的行走路线。](assets/figures/enmus.png)

看第二行。前三种方法的终点都在下方的绿色起点附近。最右列的蓝色轨迹先向上延伸，再沿横向走廊向右，经过一处黄色噪声源后抵达红色目标附近。轨迹能显示策略在哪里走出了不同的路线，但两个示例无法代表总体表现。[对照同一论文的成功率、路程和动作数 →](docs/benchmarks.md#evidence)

*图源 · Zhanbo Shi 等，[ENMuS³](https://ojs.aaai.org/index.php/AAAI/article/view/33608)，AAAI 2025。截取自[论文附录](https://github.com/ZhanboShiAI/ENMuS/blob/2cf856cd4c8c604edee232c1180e299ca96a112c/Appendix.pdf)第 4 页图 2 的列标题和前两行。*

### 多模态地图

**“走到玻璃破碎声和这张照片所示位置的中间。”** 这条指令给了两个参照物，目的地本身可以完全无声。

![AVLMaps 实机场景。机器人在地图中检索玻璃破碎声和参考图像的位置，再沿蓝色路线前往二者之间的绿色目标点。](assets/figures/avlmaps.png)

看右上角的小地图。AVLMaps 把声音和图像关联到同一组三维坐标，分别找出红、蓝两个参照点，再根据语言中的“中间”确定绿色目标。即使房间里还有敲门声和婴儿哭声，规划器也有明确的目的地。[进一步了解语言如何指定目标 →](docs/survey.md#language)

*图源 · Chenguang Huang 等，[AVLMaps](https://arxiv.org/abs/2303.07522)，ISER 2023。[作者原图](https://github.com/avlmaps/AVLMaps/blob/66097b99465b1e448f03fd452d1bcc83aa58d87a/media/cover_lady_cropped.png) · [MIT 许可](assets/figures/AVLMaps-LICENSE.txt)*

[回到目录 ↑](#contents) · [继续阅读专题综述 →](docs/survey.md)

## Surveys

以下综述分别覆盖目标导航、机器人听觉、空间音频与跨模态学习。聚焦 AVN 方法演进的中文综述见[从声源方位到行动决策](docs/survey.md)。

- **arXiv 2025** · [Multimodal Perception for Goal-oriented Navigation: A Survey](https://arxiv.org/abs/2504.15643) · I-Tak Ieong<br>
  从目标信息与推理方式比较视觉、语言和听觉导航，适合先弄清 AudioGoal 在导航任务中的位置。
- **Applied Sciences 2025** · [A Review on Sound Source Localization in Robotics: Focusing on Deep Learning Methods](https://arxiv.org/abs/2507.01143) · Reza Jalayer<br>
  从移动机器人的约束出发，对照传统阵列算法和深度学习声源定位方法。
- **IJCNLP–AACL 2025** · [ASAudio: A Survey of Advanced Spatial Audio Research](https://arxiv.org/abs/2508.10924) · Zhiyuan Zhu · [项目](https://github.com/dieKarotte/ASAudio)<br>
  覆盖空间音频的感知与生成，便于追查双耳音频、全景声和空间推理数据集。
- **arXiv 2025** · [A Survey on World Models Grounded in Acoustic Physical Information](https://arxiv.org/abs/2506.13833) · Xiaoliang Chen · [项目](https://github.com/soundai2016/survey_acoustic_world_models)<br>
  从物理传播到动态预测，梳理声学信息怎样约束智能体对环境的建模。
- **arXiv 2026** · [Spatial Speech Perception Systems: A Survey of Sound Source Localization, Directional Enhancement, and Speech Recognition](https://arxiv.org/abs/2607.02296) · Pengyuan Shao<br>
  把定位、定向增强与识别放在同一条处理流程中，适合研究多人说话环境中的语音目标。
- **arXiv 2024** · [Steered Response Power for Sound Source Localization: A Tutorial Review](https://arxiv.org/abs/2405.02991) · Eric Grinstein<br>
  详细解释可控响应功率法（SRP）的计算、多源扩展与混响鲁棒性，适合构建可解释的测向基线。
- **arXiv 2024** · [A Survey of Recent Advances and Challenges in Deep Audio-Visual Correlation Learning](https://arxiv.org/abs/2412.00049) · Luis Vilaca<br>
  从视听对应学习入手，理解时间同步和语义相关性能够提供哪些训练信号。
- **arXiv 2022** · [Learning in Audio-visual Context: A Review, Analysis, and New Perspective](https://arxiv.org/abs/2208.09579) · Yake Wei<br>
  按任务归纳视听联合学习，便于比较定位、分离和跨模态迁移的目标。

## Papers

主线按会议举办年或期刊出版年倒序排列。仅列预印本时采用首次提交年。部分会议的论文集次年出版，引用年份以出版记录为准。每条保留英文原题，附第一作者、主题与中文导读。**项目**可能提供代码、数据、演示或说明，具体以作者页面为准。

另见 [82 篇支撑研究](docs/related.md)，涵盖机器人听觉、主动感知、声学建图、生成与评测基础。

### 2026

- **CVPR 2026** · [Semantic Audio-Visual Navigation in Continuous Environments](https://arxiv.org/abs/2603.19660) · Yichen Zeng · `连续环境` · [项目](https://github.com/yichenzeng24/SAVN-CE)<br>
  SAVN-CE 让智能体连续移动并接收连贯的视听流。MAGNet 结合历史观测与自身运动，在目标静音后继续推断其类别和位置。
- **NeurIPS 2026** · [RAO-Nav: Probing Omni-Language Models for Zero-shot Semantic Audio-Visual Navigation](https://arxiv.org/abs/2609.32224) · Qilang Ye · `语言推理` · [项目](https://github.com/rikeilong/OmniAV_Nav)<br>
  RAO-Nav 用全模态语言模型执行零样本语义视听导航，在解码阶段检索与当前目标相关的历史观测。
- **AAAI 2026** · [NaVLA²: A Vision-Language-Audio-Action Model for Multimodal Instruction Navigation](https://doi.org/10.1609/aaai.v40i22.38886) · Jugang Fan · `多模态指令` · [项目](https://github.com/felixfjg/NaVLA)<br>
  提出多模态指令导航基准 MINav，用 NaVLA² 联合处理视觉、语言与音频并预测动作。
- **ACM MM 2026** · [Soundless but Not Lost: Persistent Audio-Spatial Memory for Semantic Audio-Visual Navigation](https://doi.org/10.1145/3767308.3836109) · Hao Zheng · `语义记忆`<br>
  MGN 从双耳声级差提取方向线索，在声源沉默后用持久化的空间记忆继续搜索语义目标。
- **IEEE RO-MAN 2026** · [BCNav: Bearing-Conditioned Depth Policies for Sound Source Navigation](https://arxiv.org/abs/2609.37084) · Yaozhong Kang · `真机迁移`<br>
  BCNav 将声源方位估计与控制解耦，用深度图和带噪方位角训练连续速度策略，并在地面机器人上验证。
- **IEEE TASLP 2026** · [Two-Stage Multi-modal Learning for Dynamic Audio-Visual Navigation: From Physical Alignment to Scene Aggregation](https://arxiv.org/abs/2610.14077) · Jia Li · `动态目标`<br>
  针对移动声源，先把声强与视觉几何对齐，再用 Transformer 汇总跨模态场景信息，测试未听过的声音。
- **Multimedia Systems 2026** · [DSSNav: dual-stream slot-based fusion via Soft Actor-Critic for audio-visual navigation](https://doi.org/10.1007/s00530-026-02363-1) · Lei Li · `视听融合`<br>
  DSSNav 用双流槽位表示融合双耳频谱和视觉特征，再以离散 Soft Actor-Critic 学习导航策略。
- **IJCNN 2026** · [Audio Spatially-Guided Fusion for Audio-Visual Navigation](https://arxiv.org/abs/2604.02389) · Xinyu Zhou · `视听融合`<br>
  ASGF 从声强注意力中提取空间状态，用它指导视听对齐，并在未听过的目标声音上检验泛化。
- **IJCNN 2026** · [Spatial-Aware Conditioned Fusion for Audio-Visual Navigation](https://arxiv.org/abs/2604.02390) · Shaohang Wu · `视听融合`<br>
  SACF 将相对方向和距离离散化，以预测分布和音频嵌入逐通道调节视觉特征。
- **IJCNN 2026** · [Reliability-Aware Geometric Fusion for Robust Audio-Visual Navigation](https://arxiv.org/abs/2604.02391) · Teng Liu · `可靠性`<br>
  RAVN 估计每次声音观测的几何不确定性，据此调节音频对视觉特征的影响。
- **IJCNN 2026** · [Generalizable Audio-Visual Navigation via Binaural Difference Attention and Action Transition Prediction](https://arxiv.org/abs/2604.05007) · Jia Li · `泛化` · [项目](https://github.com/ICIG/BDATP)<br>
  BDATP 显式关注双耳差异，并加入动作转移预测辅助任务，减少策略对训练场景和声源类别的依赖。
- **IEEE SMC 2026** · [A Hybrid Mamba for Audio-Visual Navigation](https://arxiv.org/abs/2607.13110) · Yi Wang · `时序记忆` · [项目](https://github.com/wangyi5156/Samba)<br>
  Samba 分别用状态空间模型编码频谱中的长程关系和跨步历史，考查未见场景与未听声音下的泛化。
- **IEEE SMC 2026** · [CTAN: Cycle-Temporal Attention Network for Embodied Audio-Visual Navigation](https://arxiv.org/abs/2609.17420) · Teng Liu · `时序记忆` · [项目](https://github.com/ICIG/CTAN)<br>
  CTAN 用双向重建约束视听对齐，再用跨模态时序记忆补充当前观测中缺失的听觉线索。
- **IEEE SMC 2026** · [Transformer-Based Token Fusion and Dynamic Graph Planning for Audio-Visual Navigation](https://arxiv.org/abs/2609.17421) · Shaohang Wu · `图规划` · [项目](https://github.com/ICIG/TDGP)<br>
  TDGP 先融合视听特征规划局部路径，发生碰撞后从图中删除不可通行的边并重新规划。
- **arXiv 2026** · [D2AVN: Efficient Direction-Decoupled Audio-Visual Navigation in Multi-Source and Reverberant Soundscapes](https://arxiv.org/abs/2612.30171) · Kaimin Mao · `多声源` · [项目](https://github.com/stephenmao0927/d2avn)<br>
  D2AVN 先按文本指定的目标估计混合声中的到达方向分布，再结合深度和运动历史判断应该往哪走，区分反射声来向与可通行方向。
- **arXiv 2026** · [BioAVNav: Emulating Biological Multisensory Integration in a Hierarchical Framework for Audio-Visual Navigation](https://arxiv.org/abs/2612.01439) · Hanyu Liu · `多声源`<br>
  BioAVNav 根据目标身份、空间一致性和任务相关性筛除干扰声，再从多尺度空间记忆中选择有用的历史信息。
- **arXiv 2026** · [Audio-Visual Rearrangement](https://arxiv.org/abs/2611.30171) · Ruohao Guo · `移动操作`<br>
  AVR 要求智能体听懂口头请求、取物并送达，移动时还要更新说话人的相对方位。
- **arXiv 2026** · [MuSTMM: Learning Sound-Triggered Mobile Manipulation across Multiple Scenes](https://arxiv.org/abs/2610.21429) · Hao Ju · `移动操作`<br>
  MuSTMM 在 31 个场景中评估声音触发的移动操作，累积深度观测生成俯视占据图，辅助导航至可交互位置。
- **arXiv 2026** · [ADAPT: Audio-Depth Action Planning with Transition-Aware Rewards for Lights-Out Industrial Navigation](https://arxiv.org/abs/2610.15956) · Wenjun Huang · `工业场景`<br>
  ADAPT 在无照明工业环境中用空间音频定位、深度图避障，按包含原地转向的最短动作序列设计奖励。
- **arXiv 2026** · [OmniEcho: Audio-Visual Spatial Understanding for Omni-Modal Embodied Agents](https://arxiv.org/abs/2609.23407) · Ruixun Liu · `空间推理` · [项目](https://github.com/PKU-VaLuE-Lab/OmniEcho)<br>
  OmniEchoBench 用真实室内环境录制的一阶全景声评测空间问答与导航，可在相同场景和目标下比较声音与语言引导。
- **arXiv 2026** · [LH-AVLN: A Benchmark for Long-Horizon Audio-Visual-Language Navigation](https://arxiv.org/abs/2607.03920) · Rufeng Chen · `长程任务`<br>
  LH-AVLN 将类别、文本或图像指定的多个目标组成有序或无序任务。PAG-Nav 用声音引导搜索，用视觉语义验证到达。
- **arXiv 2026** · [Cross-Modal Navigation with Multi-Agent Reinforcement Learning](https://arxiv.org/abs/2605.06595) · Shuo Liu · `多智能体`<br>
  CRONA 用集中式多模态价值网络训练各自擅长不同感官的智能体，比较同构与异构团队的视觉和声学导航表现。
- **arXiv 2026** · [From Instruction to Event: Sound-Triggered Mobile Manipulation](https://arxiv.org/abs/2601.21667) · Hao Ju · `移动操作`<br>
  在 Habitat-Echo 中让机器人响应声音事件，自主规划技能序列，找到发声物体并执行相应操作。
- **arXiv 2026** · [Residual Cross-Modal Fusion Networks for Audio-Visual Navigation](https://arxiv.org/abs/2601.08868) · Yi Wang · `视听融合` · [项目](https://github.com/wangyi5156/CRFN)<br>
  CRFN 以双向残差连接交换视听信息，同时保留各模态的独立表示，并对比跨场景时的模态依赖。

[回到目录 ↑](#contents)

### 2025

- **AAAI 2025** · [Towards Audio-Visual Navigation in Noisy Environments: A Large-Scale Benchmark Dataset and an Architecture Considering Multiple Sound-Sources](https://ojs.aaai.org/index.php/AAAI/article/view/33608) · Zhanbo Shi · `多声源` · [项目](https://github.com/ZhanboShiAI/ENMuS)<br>
  发布 BeDAViN 数据集，提出 ENMuS³，在目标声和干扰声同时出现时评估智能体能否找到指定声源。
- **ICCV 2025** · [Embodied Navigation with Auxiliary Task of Action Description Prediction](https://arxiv.org/abs/2510.21809) · Haru Kondoh · `辅助监督` · [项目](https://github.com/ak-lab-titech/DescRL)<br>
  DescRL 从预训练模型蒸馏动作描述，作为强化学习的辅助监督，在语义视听导航中检验策略能否边走边解释。
- **IEEE RA-L 2025** · [HomeEmergency - Using Audio to Find and Respond to Emergencies in the Home](https://arxiv.org/abs/2504.01089) · James F. Mullen Jr. · `家庭机器人`<br>
  HomeEmergency 让机器人循声查找跌倒或火灾等事件，用概率动态场景图推断位置，再借助视觉语言模型核实险情。
- **ECAI 2025** · [Dynamic Multi-Target Fusion for Efficient Audio-Visual Navigation](https://arxiv.org/abs/2509.21377) · Yinfeng Yu · `视听融合`<br>
  DMTF-AVN 用多组查询筛选并融合视听特征，研究如何保留与当前寻声目标相关的信息。
- **ICONIP 2025** · [Advancing Audio-Visual Navigation Through Multi-Agent Collaboration in 3D Environments](https://arxiv.org/abs/2509.22698) · Hailong Zhang · `多智能体`<br>
  MASTAVN 让两个智能体共享视听信息、协作定位同一声源，同时考察成功率和任务耗时。
- **ICONIP 2025** · [Audio-Guided Dynamic Modality Fusion with Stereo-Aware Attention for Audio-Visual Navigation](https://arxiv.org/abs/2509.16924) · Jia Li · `视听融合` · [项目](https://github.com/ICIG/AGSA)<br>
  AGSA 以立体声感知注意力模块 提取左右声道间的差异，AGDF 根据当前声音调整视觉与听觉特征的融合权重。
- **IEEE SMC 2025** · [Iterative Residual Cross-Attention Mechanism: An Integrated Approach for Audio-Visual Navigation Tasks](https://arxiv.org/abs/2509.25652) · Hailong Zhang · `时序记忆`<br>
  IRCAM-AVN 以迭代残差交叉注意力统一跨模态融合和时序建模，替代先融合、再经 GRU 记忆的两步设计。
- **ICVRV 2025** · [Audio-Guided Visual Perception for Audio-Visual Navigation](https://arxiv.org/abs/2510.11760) · Yi Wang · `视听融合` · [项目](https://github.com/ICIG/AGVP)<br>
  AGVP 用音频上下文查询视觉特征，让策略关注可能发声的区域，降低对训练音色的依赖。
- **arXiv 2025** · [Audio-Visual World Models: Learning Physically Grounded Multisensory Dynamics](https://arxiv.org/abs/2512.00883) · Jiahua Wang · `世界模型` · [项目](https://github.com/WayneWang23/AVWMs)<br>
  构建含 30 小时双耳视听观测与动作标注的 AVW-4k 轨迹集，用 AV-CDiT 预测动作后的画面与双耳音频，并在连续视听导航中评估预测价值。
- **CIAC 2025** · [Dual-Stream Gated Fusion for Audio-Visual Navigation](https://doi.org/10.1007/978-981-95-4045-7_22) · Jia Li · `视听融合` · [项目](https://github.com/ICIG/DSGF)<br>
  DSGF 用门控动态调节视觉与听觉特征的权重，再通过残差结构融合多个尺度的线索。
- **IJRR 2025** · [Multimodal Spatial Language Maps for Robot Navigation and Manipulation](https://arxiv.org/abs/2506.06862) · Chenguang Huang · `开放词汇` · [项目](https://mslmaps.github.io/)<br>
  将 VLMaps 和 AVLMaps 纳入统一的三维地图框架，比较声音片段、图像和文本查询在相似目标间的消歧能力。

[回到目录 ↑](#contents)

### 2024

- **AAAI 2024** · [CAVEN: An Embodied Conversational Agent for Efficient Audio-Visual Navigation in Noisy Environments](https://arxiv.org/abs/2306.04047) · Xiulong Liu · `对话求助`<br>
  CAVEN 在有限求助预算下学习何时提问，并结合视听线索把对方可能含噪的自由回答转成导航指令。
- **CVPR 2024** · [RILA: Reflective and Imaginative Language Agent for Zero-Shot Semantic Audio-Visual Navigation](https://openaccess.thecvf.com/content/CVPR2024/html/Yang_RILA_Reflective_and_Imaginative_Language_Agent_for_Zero-Shot_Semantic_Audio-Visual_CVPR_2024_paper.html) · Zeyuan Yang · `语言推理` · [项目](https://rila-savn.github.io/RILA/)<br>
  RILA 用语言模型剔除不可靠的感知描述，再根据推测的房间布局规划零样本搜索。
- **IROS 2024** · [Sim2Real Transfer for Audio-Visual Navigation with Frequency-Adaptive Acoustic Field Prediction](https://arxiv.org/abs/2405.02821) · Changan Chen · `真机迁移` · [项目](https://vision.cs.utexas.edu/projects/sim2real/)<br>
  将声场预测与航点规划分开，依据实测仿真偏差和当前音频能量选择频带，并在真实机器人上验证。
- **IROS 2024** · [Disentangled Acoustic Fields For Multimodal Physical Scene Understanding](https://arxiv.org/abs/2407.11333) · Jie Yin · `物体搜索` · [项目](https://github.com/sjtuyinjie/DAF)<br>
  DAF 分解碰撞声的生成和传播过程，用空间不确定性地图引导智能体逐一检查候选落点。

[回到目录 ↑](#contents)

### 2023

- **IEEE RA-L 2023** · [Catch Me If You Hear Me: Audio-Visual Navigation in Complex Unmapped Environments with Moving Sounds](https://arxiv.org/abs/2111.14843) · Abdelrahman Younes · `动态目标` · [项目](https://github.com/robot-learning-freiburg/Dav-Nav)<br>
  DAV-Nav 将静态寻声扩展到移动声源，考察环境中的干扰声如何影响追踪。
- **IEEE RA-L 2023** · [Learning Semantic-Agnostic and Spatial-Aware Representation for Generalizable Visual-Audio Navigation](https://arxiv.org/abs/2304.10773) · Hongcheng Wang · `泛化` · [项目](https://github.com/wwwwwyyyyyxxxxx/SA2GVAN)<br>
  SA2GVAN 用两个辅助任务保留空间线索、弱化对声音类别的依赖，并测试新地图和未听过的声音。
- **IROS 2023** · [Multi-Goal Audio-Visual Navigation Using Sound Direction Map](https://arxiv.org/abs/2308.00219) · Haru Kondoh · `多目标`<br>
  将不同位置听到的声源方向累积到地图上，支持智能体依次寻找多个发声目标。
- **IROS Learning Robot Super Autonomy Workshop 2023** · [Multi-Sense-Rescuer: Multi-Target Audio-Visual Learning and Navigation in Search and Rescue Scenarios](https://kksinghal.github.io/multi-sense-rescuer/) · Kartik Singhal · `多目标` · [项目](https://github.com/softsys4ai/Multi-Sense-Rescuer)<br>
  Multi-Sense-Rescuer 将单目标寻声策略迁移到多个声源同时发声的搜救任务，在 Matterport3D 上比较预训练后微调与从头训练的学习速度。
- **ICCV 2023** · [Omnidirectional Information Gathering for Knowledge Transfer-Based Audio-Visual Navigation](https://arxiv.org/abs/2308.10306) · Jinyu Chen · `知识迁移`<br>
  ORAN 根据教师策略的置信度迁移 PointGoal 寻路能力，并在决策前收集多个方向的视听观测。
- **ISER 2023** · [Audio Visual Language Maps for Robot Navigation](https://arxiv.org/abs/2303.07522) · Chenguang Huang · `开放词汇` · [项目](https://github.com/avlmaps/AVLMaps)<br>
  AVLMaps 将声音、图像与语言关联到同一张三维地图，用多模态提示消解目标歧义并开展零样本导航。
- **ACM PETRA 2023** · [Sporadic Audio-Visual Embodied Assistive Robot Navigation For Human Tracking](https://doi.org/10.1145/3594806.3594845) · Gaurav Singh · `人员追踪`<br>
  研究辅助机器人如何利用时断时续的视听观测追踪人，目标位置随人的移动不断改变。
- **ICRA 2023** · [Sonicverse: A Multisensory Simulation Platform for Embodied Household Agents that See and Hear](https://arxiv.org/abs/2306.00923) · Ruohan Gao · `仿真平台` · [项目](https://github.com/StanfordVL/Sonicverse)<br>
  在 iGibson 中集成实时连续声学渲染与视听 VR 接口，并将仿真训练的寻声策略部署到真实机器人。

[回到目录 ↑](#contents)

### 2022

- **NeurIPS Datasets and Benchmarks 2022** · [SoundSpaces 2.0: A Simulation Platform for Visual-Acoustic Learning](https://arxiv.org/abs/2206.08312) · Changan Chen · `仿真平台` · [项目](https://github.com/facebookresearch/sound-spaces)<br>
  支持在任意连续位姿渲染声音并配置声学参数，缓解预计算网格对声源和接收者位置的限制。
- **NeurIPS 2022** · [AVLEN: Audio-Visual-Language Embodied Navigation in 3D Environments](https://arxiv.org/abs/2210.07940) · Sudipta Paul · `对话求助` · [项目](https://github.com/merlresearch/avlen)<br>
  让智能体在寻声途中决定何时请求语言指引，并把回答与自身的视听观测结合起来。
- **ICLR 2022** · [Sound Adversarial Audio-Visual Navigation](https://arxiv.org/abs/2202.10910) · Yinfeng Yu · `对抗干扰` · [项目](https://github.com/yyf17/SAAVN)<br>
  SAAVN 把导航者与可移动、可变音量及声音类别的干扰者建模为零和博弈，训练抗干扰策略。
- **BMVC 2022** · [Pay Self-Attention to Audio-Visual Navigation](https://arxiv.org/abs/2210.01353) · Yinfeng Yu · `视听融合` · [项目](https://yyf17.github.io/FSAAVN/)<br>
  FSAAVN 用自注意力融合视听特征，比较视觉输入、编码器和融合方式对追逐移动声源的影响。
- **CVPR Embodied AI Workshop 2022** · [Towards Generalisable Audio Representations for Audio-Visual Navigation](https://arxiv.org/abs/2206.00393) · Shunqi Mao · `泛化` · [项目](https://github.com/ShunqiM/AV-GeN)<br>
  在 AV-Nav 与 AV-WaN 中用对比学习约束音频编码器，检验声源类别改变后寻路能力能否保留。
- **arXiv 2022** · [Knowledge-driven Scene Priors for Semantic Audio-Visual Embodied Navigation](https://arxiv.org/abs/2212.11345) · Gyan Tatiya · `场景先验`<br>
  用知识图谱编码物体与区域的关系，区分已知物体的新录音和全新发声物体两种泛化测试。
- **ICRA 2022** · [Learning to Listen and Move: An Implementation of Audio-Aware Mobile Robot Navigation in Complex Indoor Environment](https://doi.org/10.1109/ICRA46639.2022.9812193) · Pratyaksh P. Rao · `机器人`<br>
  用自编码器提取麦克风阵列特征，将声源估计投影到室内几何地图，再规划机器人到目标的路径。
- **CVPR 2022** · [Finding Fallen Objects Via Asynchronous Audio-Visual Integration](https://doi.org/10.1109/CVPR52688.2022.01027) · Chuang Gan · `物体搜索` · [项目](https://github.com/chuangg/find_fallen_objects)<br>
  先听物体落地的短暂声音，再移动观察、寻找掉落物，分离了听见事件和看见目标的时刻。
- **NeurIPS 2022** · [Towards Versatile Embodied Navigation](https://arxiv.org/abs/2210.16822) · Hanqing Wang · `多任务` · [项目](https://github.com/HanqingWangAI/VXN)<br>
  VXN 将声音、图像、物体和语言导航置于统一环境，Vienna 用目标查询从历史观测中提取决策线索。

[回到目录 ↑](#contents)

### 2021

- **ICLR 2021** · [Learning to Set Waypoints for Audio-Visual Navigation](https://arxiv.org/abs/2008.09622) · Changan Chen · `航点规划` · [项目](https://github.com/facebookresearch/sound-spaces/tree/main/ss_baselines/av_wan)<br>
  AV-WaN 在声学地图与几何地图上选择中间航点，由局部规划器负责绕开障碍并执行动作。
- **CVPR 2021** · [Semantic Audio-Visual Navigation](https://arxiv.org/abs/2012.11583) · Changan Chen · `语义记忆` · [项目](https://github.com/facebookresearch/sound-spaces/tree/main/ss_baselines/savi)<br>
  SAVi 估计发声物体的类别与位置，将历史视听线索保存在记忆中，使智能体能在声音停止后继续寻找目标。

[回到目录 ↑](#contents)

### 2020

- **ECCV 2020** · [SoundSpaces: Audio-Visual Navigation in 3D Environments](https://arxiv.org/abs/1912.11474) · Changan Chen · `任务基准` · [项目](https://github.com/facebookresearch/sound-spaces)<br>
  在 Replica 和 Matterport3D 场景预计算房间脉冲响应，为 Habitat 提供双耳听觉与 AudioGoal 导航基线。
- **ICRA 2020** · [Look, Listen, and Act: Towards Audio-Visual Embodied Navigation](https://arxiv.org/abs/1912.11684) · Chuang Gan · `地图规划`<br>
  把听觉估计的声源位置与视觉构建的空间地图结合起来，据此规划通往发声目标的路径。

[回到目录 ↑](#contents)

### 2014

- **IEEE SMC 2014** · [Auditory-aware navigation for mobile robots based on reflection-robust sound source localization and visual SLAM](https://doi.org/10.1109/SMC.2014.6974560) · Gautam Narang · `机器人`<br>
  把抗反射声源定位与视觉 SLAM 结合，让机器人借助视觉地图处理室内声反射造成的方向歧义。

[回到目录 ↑](#contents)

## Projects

以下为补充项目，未计入论文总数。请以项目页面公布的代码和数据状态为准。

- [SoundSpaces AudioGoal 组件对照实验](https://github.com/ty3482/soundspaces-avnav) · 比较视听编码器、记忆和规划器。适合对照同一检查点在接入地图规划前后的表现。读结果时留意它与原论文在训练步数、声音划分上的差异。
- [Multi-SAVN: Multi-Goal Semantic Audio-Visual Navigation in Continuous Environments](https://github.com/yichenzeng24/Multi-SAVN) · 多个目标在不同时间发声或沉默，Multi-MAGNet 把目标估计和场景布局写入同一张地图，以决定连续环境中的访问顺序。
- [SPARK-AVN: Task-Free Continual Audio-Visual Navigation](https://github.com/SheldonWongww/SPARK-AVN) · 提供 C-AVN 的单声源和多声源回合、预训练权重与训练脚本，可研究没有显式任务边界的持续学习。
- [ACCESSWAY: Audio-Visual Corner Cases for Accessible Wayfinding](https://github.com/InSAI-Lab/AccessWay) · 面向无障碍出行的纯测试基准，覆盖 12 类特殊情境，除到达目标外还考查风险识别与预警延迟。
- [Generative Survivor Search](https://github.com/Kwon-Junhyeong/generative-survivor-search) · 搜救机器人从激光雷达局部地图生成未见区域的多种布局，结合麦克风阵列方向观测推断墙后呼救者的位置。
- [audio-engine-echolocation](https://github.com/adityakaduskar/audio-engine-echolocation) · 用解析声学参考值检验 Steam Audio 和 SoundSpaces 2.0 的渲染结果，并提供回声测距和导航实验。
- [Acoustic-JEPA and EchoRL](https://github.com/adityakaduskar/acoustic-jepa) · 基于模拟双耳回声训练自监督世界模型，并比较强化学习与基于模型的导航控制器。
- [Playing Marco Polo with a Robot Dog](https://github.com/offroad-robotics/sst_as_a_heuristic_for_frontier_exploration) · IROS 2023 海报及实现。用人声跟踪结果为探索前沿排序，让四足机器人在未知环境中寻找求救者。

## Citation

- [论文索引 CSV](papers.csv) 可按年份、主题、来源、第一作者和项目链接筛选。每行的 `key` 对应 [BibTeX](references.bib) 中的同名条目。
- 请引用实际采用的论文、场景数据、音频素材与代码。BibTeX 为精简记录，投稿前请核对出版方的最终作者顺序、卷期和页码。引用本资源时可使用下列条目，建议另附所用的提交版本。

```bibtex
@misc{awesomeAVNavigation,
  title = {Awesome Audio-Visual Navigation},
  author = {{Awesome Audio-Visual Navigation contributors}},
  year = {2026},
  url = {https://github.com/wanghaonanICIG/Awesome-Audio-Visual-Navigation}
}
```

## Scope and sources

本版整理于 **2026-12-23**，共 **151 篇**，其中 61 篇主线、8 篇综述、82 篇支撑研究。条目按工作去重，独立项目另列。92 篇附有作者项目或配套资源入口。主线包括把听觉和视觉用于移动决策的工作、直接支撑这些实验的平台，以及需要到达目标的移动操作。仅评测听觉定位、回声测距、静态视频理解或语音指令跟随的工作列在[支撑研究](docs/related.md)。

检索词包括 *audio-visual navigation*、*semantic AudioGoal*、*sound source navigation*、*robot audition*、*active listening*、*acoustic mapping*。结合作者仓库、公开摘要、会议目录和引文索引筛选。这是按问题组织的选读，不保证穷尽文献。部分条目仅核对了题录、摘要或项目页，论文链接未全部逐页访问。文中的实验数值均注明出处，未自行复现实验。

- 组织形式参考 [Awesome Causal Reinforcement Learning](https://github.com/libo-huang/Awesome-Causal-Reinforcement-Learning)。
- 本次按 arXiv 编号核对论文题名和作者顺序，使用 [ArxivDB 的数据快照](https://github.com/guanqun-yang/ArxivDB/tree/13112ff44afb98b80eda34bde8e157936d49453f/data)（数据日期 2026-12-22）。会议、期刊和页码另查出版记录或作者提供的引用信息。部分书目、DOI 和资源线索整理自 [xiaoxu819 的 AVN 文献库](https://github.com/xiaoxu819/Awesome-Audio-Visual-Navigation)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）。本库重新筛选、分组并撰写中文解读，统一了链接和引用格式。
- 交叉查找还参考了 [Audio-visual navigation papers](https://github.com/zhibinQiu/audio-visual-navigation-papers)、[Awesome Audio-Visual Embodied Navigation](https://github.com/983632847/Awesome-Audio-Visual-Navigation)、[Embodied Audio](https://github.com/wentaoL86/Embodied-Audio) 和 [AV-EAI Survey](https://github.com/Cj1hao/Awesome_AVEI)。

## Contributions

欢迎提交 Issue 或 Pull Request。请附英文原题、年份与出处、论文稳定链接、作者项目或数据地址，并用一句话说明**声音如何改变动作或评测结果**。若工作已有预印本，请更新原记录。新增论文时请同步更新对应的 Markdown 列表、CSV 与 BibTeX。

**提交前可离线检查。** 在仓库根目录运行 `python3 scripts/check_catalog.py`（Python 3.8+ 和 [Pandoc](https://github.com/jgm/pandoc)，已用 Pandoc 3.1.11.1 验证）。脚本检查重复条目、CSV 与 BibTeX 的题录、Markdown 列表与篇数，以及本地文件和锚点。它不会访问外部网站，论文和项目链接仍需人工核对。

- 新增论文时沿用相邻条目的两行格式。CSV 的 `section` 填主线、综述或支撑。主线按年份放进本页，支撑研究放入 [related.md](docs/related.md) 的对应主题。没有项目链接时，`project_url` 留空。
- 如果会议论文集次年出版，CSV 和列表用会议年，BibTeX 的 `booktitle` 写明会议年，`year` 用出版年。可参考 `jain2025anavi`。最后同步页首徽章和[收录统计](#scope-and-sources)。

[回到目录 ↑](#contents)
