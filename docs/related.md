# 视听导航的支撑研究

[返回主线](../README.md#papers) · [方法综述](survey.md) · [评测指南](benchmarks.md) · [CSV](../papers.csv) · [BibTeX](../references.bib)

这里收录 82 篇可用于构建或诊断导航系统的研究。阅读时注意每项工作的**输出和评测单位**。测向误差、分离质量、重建精度和到达率分别回答不同问题。

[机器人听觉](#机器人听觉) · [听觉导航](#听觉导航) · [主动感知](#主动感知) · [视听建图](#视听建图) · [回声几何](#回声几何) · [空间听觉](#空间听觉) · [视听定位](#视听定位) · [声场建模](#声场建模) · [声学约束](#声学约束) · [语音指令](#语音指令) · [环境评测](#环境评测)

## 机器人听觉

**机器人在哪儿，声源又在哪儿？从趋声控制到声学 SLAM**

- **Applied Sciences 2023** · [Audio-Visual Sound Source Localization and Tracking Based on Mobile Robot for The Cocktail Party Problem](https://doi.org/10.3390/app13106056) · Zhanbo Shi · [项目](https://github.com/ZhanboShiAI/AV-SSLT)<br>
  在多人同时说话的情况下，融合移动机器人的视听信息，定位并追踪不同声源。
- **IEEE TIM 2023** · [Multiple Sound Source Localization Exploiting Robot Motion and Approaching Control](https://doi.org/10.1109/TIM.2023.3298406) · Zhiqing Wang<br>
  把机器人的运动用于多声源定位，进一步考虑如何控制机器人接近声源。
- **IROS 2022** · [Audio-Visual Depth and Material Estimation for Robot Navigation](https://doi.org/10.1109/IROS47612.2022.9981549) · Justin Wilson<br>
  联合估计深度与表面材质，考察听觉在机器人感知周围障碍物时能提供哪些补充信息。
- **IROS 2021** · [AcousticFusion: Fusing Sound Source Localization to Visual SLAM in Dynamic Environments](https://arxiv.org/abs/2108.01246) · Tianwei Zhang<br>
  把声源定位引入视觉 SLAM，辅助识别动态场景中可能干扰位姿估计的运动区域。
- **IROS 2020** · [3D Localization of a Sound Source Using Mobile Microphone Arrays Referenced by SLAM](https://arxiv.org/abs/2007.11079) · Simon Michaud<br>
  以 SLAM 估计的位姿为参照，把移动麦克风阵列的多次观测对齐到三维空间。
- **CCDC 2020** · [An end-to-end sound source navigation method of indoor mobile robot](https://doi.org/10.1109/CCDC49329.2020.9164238) · Honglong Jin<br>
  研究室内移动机器人如何从听觉输入端到端地学习朝声源移动。
- **IROS 2019** · [Audio-Visual Sensing from a Quadcopter: Dataset and Baselines for Source Localization and Sound Enhancement](https://doi.org/10.1109/IROS40897.2019.8968183) · Lin Wang<br>
  用四旋翼平台采集视听数据，评测机载噪声条件下的声源定位与音频增强。
- **Journal of Intelligent & Robotic Systems 2019** · [Real-Time Active Sound Source Localization for Unmanned Ground Robots Using a Self-Rotational Bi-Microphone Array](https://arxiv.org/abs/1804.03372) · Deepak Gala<br>
  用可自转的双麦克风阵列主动改变听音方向，实现地面机器人实时定位。
- **IEEE/ACM TASLP 2018** · [Acoustic SLAM](https://doi.org/10.1109/TASLP.2018.2828321) · Christine Evers<br>
  将移动接收器的自身定位和周围声源的建图视作耦合的估计问题。
- **IEEE T-RO 2018** · [Aural Servo: Sensor-Based Control From Robot Audition](https://doi.org/10.1109/TRO.2018.2805310) · Aly Magassouba<br>
  用听觉特征的误差直接反馈控制机器人运动，提供显式声源定位之外的控制思路。
- **ICASSP 2018** · [Potential-Field-Based Active Exploration for Acoustic Simultaneous Localization and Mapping](https://doi.org/10.1109/ICASSP.2018.8461655) · Christopher Schymura<br>
  借助势场选择接收器的探索动作，让采样轨迹服务于声学定位与建图。
- **IROS 2016** · [Localizing an intermittent and moving sound source using a mobile robot](https://doi.org/10.1109/IROS.2016.7759313) · Quan V. Nguyen<br>
  同时考虑声源移动与间歇发声，研究机器人在听觉观测不连续时的持续定位问题。
- **Robotica 2010** · [Sound source tracking considering obstacle avoidance for a mobile robot](https://doi.org/10.1017/S0263574709990919) · Naoki Uchiyama<br>
  把声源跟踪与避障联合考虑，处理听到的目标方向与可行驶方向不一致的情形。
- **IECON 2010** · [Human tracking and following using sound source localization for multisensor based mobile assistive companion robot](https://doi.org/10.1109/IECON.2010.5675451) · Ren C. Luo<br>
  在辅助陪伴机器人上引入声源定位，使多传感器系统能够跟踪并跟随人。
- **ICRA 2004** · [Robot phonotaxis with dynamic sound-source localization](https://doi.org/10.1109/ROBOT.2004.1302483) · Sean B. Andersson<br>
  在机器人朝声源运动的过程中持续更新位置估计，构成听觉感知与趋声运动的闭环。
- **Journal of the Robotics Society of Japan 1997** · [A Mobile Robot With Active Localization and Discrimination of a Sound Source](https://doi.org/10.7210/jrsj.15.223) · Fuming Wang<br>
  利用机器人的主动移动获取新的听觉观测，同时解决声源位置与辨别问题。

[返回专题目录 ↑](#视听导航的支撑研究)

## 听觉导航

**移除视觉之后，纯听觉能完成哪些动作？**

- **arXiv 2026** · [AcousticDiffusion: Semantically Conditioned Audio-Guided Diffusion Policy for Search-and-Rescue Assistance](https://arxiv.org/abs/2609.21792) · Iana Zhura<br>
  搜救场景中的听觉导航对照。AcousticDiffusion 将呼救优先级和麦克风阵列方位写入俯视概率图，用扩散模型生成路点。
- **arXiv 2024** · [Audio-Driven Reinforcement Learning for Head-Orientation in Naturalistic Environments](https://arxiv.org/abs/2409.10048) · Wessel Ledder<br>
  给定双声道语音，用强化学习控制头部朝向，分离转向能力与完整寻路能力。
- **arXiv 2021** · [A Deep Reinforcement Learning Approach to Audio-Based Navigation in a Multi-Speaker Environment](https://arxiv.org/abs/2105.04488) · Petros Giannakopoulos<br>
  在二维多说话人环境仅凭音频选择并接近指定说话者，测试音高变化下的泛化。
- **arXiv 2021** · [A Deep Reinforcement Learning Approach for Audio-based Navigation and Audio Source Localization in Multi-speaker Environments](https://arxiv.org/abs/2110.12778) · Petros Giannakopoulos<br>
  在 Unity 三维环境分别学习纯听觉导航和声源定位，检验两个任务间的迁移。

[返回专题目录 ↑](#视听导航的支撑研究)

## 主动感知

**改变位置，能否听得更清楚或获得更多信息？**

- **arXiv 2026** · [Active Listening: Learning to Move for Embodied Target Speech Extraction](https://arxiv.org/abs/2612.18140) · Yuanhang Qian<br>
  让移动阵列选择更有利于提取目标语音的位姿，以固定波束形成器研究主动聆听。
- **arXiv 2026** · [ActListen: Acoustic World Models for 3D LiDAR Sound-Source Segmentation](https://arxiv.org/abs/2611.38645) · Haozhuang Chi · [项目](https://empactlab.github.io/ActListen/)<br>
  ActListen 预测不同位置可能听到的声音，主动选择下一处聆听点，利用新录音在原始激光雷达点云上分割发声物体。评测关注分割精度。
- **IROS 2024** · [ActiveRIR: Active Audio-Visual Exploration for Acoustic Environment Modeling](https://arxiv.org/abs/2404.16216) · Arjun Somayazulu · [项目](https://github.com/arjunrs1/active-rir)<br>
  主动选择视听采样位置，用有限的探索预算估计环境中其他位置的房间脉冲响应。
- **ECCV 2022** · [Active Audio-Visual Separation of Dynamic Sound Sources](https://arxiv.org/abs/2202.00850) · Sagnik Majumder · [项目](https://github.com/SAGNIKMJR/active-AV-dynamic-separation)<br>
  在多个时变信号混合时持续提取目标声，用新观测修正先前时刻的分离结果。
- **ICCV 2021** · [Move2Hear: Active Audio-Visual Source Separation](https://arxiv.org/abs/2105.07142) · Sagnik Majumder · [项目](https://github.com/SAGNIKMJR/move2hear-active-AV-separation)<br>
  以目标分离质量的改善指导移动，让智能体在有限时间内找到更适合聆听的位置。
- **NeurIPS 2020** · [See, Hear, Explore: Curiosity via Audio-Visual Association](https://arxiv.org/abs/2007.03669) · Victoria Dean · [项目](https://vdean.github.io/audio-curiosity.html)<br>
  把新颖的视听关联转化为内在奖励，研究没有指定发声目标时智能体如何探索。

[返回专题目录 ↑](#视听导航的支撑研究)

## 视听建图

**怎样把多次听到的声音注册到一张地图？**

- **ECCV 2026** · [Audio-Visual Camera Pose Estimation with Passive Scene Sounds and In-the-Wild Video](https://arxiv.org/abs/2512.12165) · Daniel Adebi · [项目](https://github.com/danieladebi/audio-visual-camera-pose-estimator)<br>
  结合自然视频与被动环境声估计相机位姿，研究声音能否帮助定位观察者自身。
- **ICASSP 2026** · [Manifold-Optimization-Based 3D Sound Source Mapping with Unknown Camera-Microphone Array Relative Pose](https://doi.org/10.1109/ICASSP55912.2026.11462576) · Jiang Wang · [项目](https://github.com/JiangWAV/3D-SoundSourceMapping)<br>
  在相机与麦克风阵列的相对位姿未知时，通过流形优化构建三维声源地图。
- **CVPR 2023** · [Chat2Map: Efficient Scene Mapping from Multi-Ego Conversations](https://arxiv.org/abs/2301.02184) · Sagnik Majumder · [项目](https://github.com/facebookresearch/chat2map-official)<br>
  利用交谈者的多视角音视频重建场景地图，在视觉处理预算有限时选择开启哪台相机。
- **ICCV 2021** · [Audio-Visual Floorplan Reconstruction](https://arxiv.org/abs/2012.15470) · Senthil Purushwalkam · [项目](https://github.com/senthilps8/avmap)<br>
  从沿途的视听观测重建平面图，利用声音补充相机未直接看到的空间信息。

[返回专题目录 ↑](#视听导航的支撑研究)

## 回声几何

**由自己发声，能否推断障碍和视野外结构？**

- **IROS 2023** · [The Audio-Visual BatVision Dataset for Research on Sight and Sound](https://arxiv.org/abs/2303.07257) · Amandine Brunetto · [项目](https://github.com/AmandineBtto/Batvision-Dataset)<br>
  同步采集双耳回声与 RGB-D 图像，可检验基于仿真训练的回声测距方法对真实材质的适应性。
- **IEEE RA-L 2023** · [Blind as a Bat: Audible Echolocation on Small Robots](https://doi.org/10.1109/LRA.2022.3194669) · Frederike Dümbgen · [项目](https://github.com/LCAV/audio-localization-dataset)<br>
  在微型无人机和轮式机器人上研究可听声回声定位，公开靠墙、避障和测向实验数据。
- **arXiv 2022** · [Beyond Visual Field of View: Perceiving 3D Environment with Echoes and Vision](https://arxiv.org/abs/2207.01136) · Lingyu Zhu<br>
  从多朝向回声和单幅 RGB 推断视野外深度，并在 Replica 和 Matterport3D 中考察导航用途。
- **CVPR 2021** · [Beyond Image to Depth: Improving Depth Prediction using Echoes](https://arxiv.org/abs/2103.08468) · Kranti Kumar Parida · [项目](https://github.com/krantiparida/beyond-image-to-depth)<br>
  融合单目图像、双耳回声与材质估计，利用反射声和表面属性缓解深度歧义。
- **ECCV 2020** · [VisualEchoes: Spatial Image Representation Learning through Echolocation](https://arxiv.org/abs/2005.01616) · Ruohan Gao · [项目](https://github.com/facebookresearch/VisualEchoes)<br>
  用图像与回声的对应关系训练视觉空间表征，提供 RGB、深度与回声配对数据。

[返回专题目录 ↑](#视听导航的支撑研究)

## 空间听觉

**怎样估计声源方向、分离干扰并考察空间推理？**

- **arXiv 2026** · [MovingListenerBench: Spatial Audio Reasoning When the Source, the Listener, or Both Move](https://arxiv.org/abs/2612.19604) · Zhengding Luo · [项目](https://github.com/Luo-Zhengding/MovingListenerBench)<br>
  对照直达声和混响、双耳与一阶全景声，检验模型能否区分听者自身运动与声源运动。
- **arXiv 2026** · [BL3SS: Binaural Localization Beyond Geometric Limitations and Room Reverberation](https://arxiv.org/abs/2612.03887) · Hongju Jeong · [项目](https://github.com/kaistss/BL3SS)<br>
  BL3SS 结合单耳频谱与双耳差异，在混响中同时定位多个声源。评测单列前后混淆率和俯仰角误差，便于区分测向失败的原因。
- **arXiv 2026** · [Supervising Sound Localization by In-the-wild Egomotion](https://arxiv.org/abs/2610.01388) · Anna Min<br>
  用视频估计相机运动，要求不同时间预测的声源方向与相机运动相符，给真实双耳录音提供弱监督。
- **IROS 2025** · [Single-Microphone-Based Sound Source Localization for Mobile Robots in Reverberant Environments](https://doi.org/10.1109/IROS60139.2025.11246992) · Jiang Wang · [项目](https://github.com/JiangWAV/single-mic-SSL)<br>
  移动机器人用单麦克风估计混响环境中的声源距离，再用扩展卡尔曼滤波融合多次观测。
- **ICASSP 2024** · [Fusion of Audio and Visual Embeddings for Sound Event Localization and Detection](https://arxiv.org/abs/2312.09034) · Davide Berghi · [项目](https://github.com/dberghi/AV-SELD)<br>
  在 STARSS23 上融合音频与视觉嵌入，同时预测发生了什么声事件和声音来自哪个方向。
- **IPIN 2024** · [wav2pos: Sound Source Localization using Masked Autoencoders](https://arxiv.org/abs/2408.15771) · Axel Berg · [项目](https://github.com/axeber01/wav2pos)<br>
  利用掩码自编码器从多通道声音预测三维声源位置，适合作为阵列定位基线。
- **ICML 2024** · [BAT: Learning to Reason about Spatial Sounds with Large Language Models](https://arxiv.org/abs/2402.01591) · Zhisheng Zheng · [项目](https://github.com/zszheng147/Spatial-AST)<br>
  用 SoundSpaces 2.0 构建 SpatialSoundQA，通过空间问答分开考查听觉感知与语言推理。
- **ICASSP 2023** · [Learning Audio-Visual Dereverberation](https://arxiv.org/abs/2106.07732) · Changan Chen · [项目](https://github.com/facebookresearch/learning-audio-visual-dereverberation)<br>
  利用场景几何与材质的视觉线索去除语音混响，为嘈杂房间中的语音目标识别提供前端。
- **NeurIPS 2023** · [STARSS23: An Audio-Visual Dataset of Spatial Recordings of Real Scenes with Spatiotemporal Annotations of Sound Events](https://arxiv.org/abs/2306.09126) · Kazuki Shimada · [项目](https://github.com/sony/audio-visual-seld-dcase2023)<br>
  提供真实场景空间音频、同步视频和声事件时空标注，可单独检验导航系统的事件检测与测向能力。
- **Interspeech 2023** · [Spatial LibriSpeech: An Augmented Dataset for Spatial Audio Learning](https://doi.org/10.21437/Interspeech.2023-2117) · Miguel Sarabia · [项目](https://github.com/apple-aiml-research/ml-spatial-librispeech)<br>
  在大量模拟房间中生成带声源位置、说话朝向和几何标签的空间语音，用于控制干扰与混响的测向实验。
- **ECCV 2022** · [Sound Localization by Self-Supervised Time Delay Estimation](https://arxiv.org/abs/2204.12489) · Ziyang Chen · [项目](https://github.com/IFICL/stereocrw)<br>
  用左右声道之间的往返匹配学习时差。多人同时说话时，再给定一张人脸，估计对应说话者的双耳时差。
- **Frontiers in Robotics and AI 2022** · [ODAS: Open embeddeD Audition System](https://doi.org/10.3389/frobt.2022.854444) · François Grondin · [项目](https://github.com/introlab/odas)<br>
  提供适配嵌入式硬件的声源定位、跟踪、分离和后滤波工具，便于搭建机器人听觉前端。
- **Robotics and Autonomous Systems 2019** · [Lightweight and Optimized Sound Source Localization and Tracking Methods for Open and Closed Microphone Array Configurations](https://arxiv.org/abs/1812.00115) · François Grondin · [项目](https://github.com/introlab/odas)<br>
  针对开放和封闭阵列设计轻量定位跟踪算法，关注机器人机身改变声音传播时的测向问题。

[返回专题目录 ↑](#视听导航的支撑研究)

## 视听定位

**画面中的哪个物体正在发声？**

- **CVPR 2024** · [Learning Spatial Features from Audio-Visual Correspondence in Egocentric Videos](https://arxiv.org/abs/2307.04760) · Sagnik Majumder · [项目](https://vision.cs.utexas.edu/projects/ego_av_corr/)<br>
  通过恢复被遮蔽的多通道音频学习视听空间关系，在说话者检测和空间降噪上检验表征。
- **CVPR 2023** · [Egocentric Audio-Visual Object Localization](https://openaccess.thecvf.com/content/CVPR2023/papers/Huang_Egocentric_Audio-Visual_Object_Localization_CVPR_2023_paper.pdf) · Chao Huang · [项目](https://github.com/WikiChao/Ego-AV-Loc)<br>
  研究第一人称视频中画外声音与视角变化如何影响发声物体的跨帧关联。
- **ECCV 2022** · [Audio-Visual Segmentation](https://arxiv.org/abs/2207.05042) · Jinxing Zhou · [项目](https://github.com/OpenNLPLab/AVSBench)<br>
  提出像素级发声物体分割任务与 AVSBench 数据集，区分单声源和多声源场景。
- **CVPR 2021** · [Localizing Visual Sounds the Hard Way](https://arxiv.org/abs/2104.02691) · Honglie Chen · [项目](https://github.com/hche11/Localizing-Visual-Sounds-the-Hard-Way)<br>
  用难负样本训练画面内的发声区域定位，适合研究多个视觉候选物同时出现时的误匹配。
- **CVPR 2019** · [2.5D Visual Sound](https://arxiv.org/abs/1812.04204) · Ruohan Gao · [项目](https://github.com/facebookresearch/FAIR-Play)<br>
  从视频和单声道录音预测双耳声音，提供 FAIR-Play 真实双耳视听数据。
- **CVPR 2018** · [Learning to Localize Sound Source in Visual Scenes](https://openaccess.thecvf.com/content_cvpr_2018/papers/Senocak_Learning_to_Localize_CVPR_2018_paper.pdf) · Arda Senocak · [项目](https://github.com/ardasnck/learning_to_localize_sound_source)<br>
  学习声音与画面区域之间的对应关系，为目标进入视野后的声源确认提供基线。

[返回专题目录 ↑](#视听导航的支撑研究)

## 声场建模

**换一处位置会听到什么？**

- **arXiv 2026** · [AcouSplat: Feed-Forward Acoustic Gaussian Fields for Novel-View Binaural Synthesis](https://arxiv.org/abs/2612.03694) · Hakan Çapuk · [项目](https://cyberiada.github.io/AcouSplat/)<br>
  AcouSplat 在深度观测提供的空间位置上建立声学高斯场，用少量已有录音合成新位姿的双耳声音。可对照有无显式几何时左右声级的重建误差。
- **arXiv 2026** · [AudioWorldSim: Realistic Binaural Audio Datasets For World Models](https://arxiv.org/abs/2608.21075) · Luis Vitor Zerkowski · [项目](https://github.com/Luizerko/AudioWorldSim)<br>
  在 SoundSpaces 2.0 上自动采样随机导航轨迹并合成连续双耳音频，为听觉世界模型提供训练数据。
- **NeurIPS 2025** · [Resounding Acoustic Fields with Reciprocity](https://arxiv.org/abs/2510.20602) · Zitong Lan · [项目](https://github.com/penn-waves-lab/AVR)<br>
  将声源与接收点之间的互易性引入声场重建，约束交换两端位置后的预测。
- **ICCV 2025** · [Differentiable Room Acoustic Rendering with Multi-View Vision Priors](https://arxiv.org/abs/2504.21847) · Derong Jin · [项目](https://github.com/HuMathe/av-dar)<br>
  AV-DAR 从多视角图像提取表面材质线索，结合声束追踪模拟反射，用少量实测脉冲响应预测其他位置的房间脉冲响应。
- **ICLR 2025** · [NeRAF: 3D Scene Infused Neural Radiance and Acoustic Fields](https://arxiv.org/abs/2405.18213) · Amandine Brunetto · [项目](https://amandinebtto.github.io/NeRAF/)<br>
  借助辐射场中的几何和外观信息，同时预测新视点图像和新位置的空间脉冲响应。
- **CVPR 2024** · [Real Acoustic Fields: An Audio-Visual Room Acoustics Dataset and Benchmark](https://arxiv.org/abs/2403.18821) · Ziyang Chen · [项目](https://github.com/facebookresearch/real-acoustic-fields)<br>
  Real Acoustic Fields 将多视角图像和收发位置与真实房间内密集测得的脉冲响应配对。接收端使用全向麦克风，适合检验声场模型在未测位置的预测误差。
- **CVPR 2024** · [AV-RIR: Audio-Visual Room Impulse Response Estimation](https://arxiv.org/abs/2312.00834) · Anton Ratnarajah · [项目](https://github.com/anton-jeran/AV-RIR)<br>
  联合声音与图像估计房间脉冲响应，研究如何从已有录音中恢复房间对声音的影响。
- **IEEE VR 2024** · [Listen2Scene: Interactive Material-Aware Binaural Sound Propagation for Reconstructed 3D Scenes](https://arxiv.org/abs/2302.02809) · Anton Ratnarajah · [项目](https://github.com/anton-jeran/L2S)<br>
  在重建场景中显式考虑表面材质，为移动听者渲染双耳声音。
- **NeurIPS 2024** · [Acoustic Volume Rendering for Neural Impulse Response Fields](https://arxiv.org/abs/2411.06307) · Zitong Lan · [项目](https://github.com/penn-waves-lab/AVR)<br>
  利用频域体渲染和球面积分拟合脉冲响应场，预测新位姿下的声传播结果。
- **arXiv 2024** · [SOAF: Scene Occlusion-aware Neural Acoustic Field](https://arxiv.org/abs/2407.02264) · Huiyu Gao<br>
  在多房间场景中显式建模墙体遮挡，检验听者绕墙行走时声场怎样随轨迹改变。
- **CVPR 2023** · [Novel-View Acoustic Synthesis](https://openaccess.thecvf.com/content/CVPR2023/papers/Chen_Novel-View_Acoustic_Synthesis_CVPR_2023_paper.pdf) · Changan Chen · [项目](https://github.com/facebookresearch/novel-view-acoustic-synthesis)<br>
  用一个视点的图像与声音合成另一视点的听觉观测，并提供仿真和真实多视角数据。
- **NeurIPS 2023** · [AV-NeRF: Learning Neural Fields for Real-World Audio-Visual Scene Synthesis](https://arxiv.org/abs/2302.02088) · Susan Liang · [项目](https://github.com/liangsusan-git/AV-NeRF)<br>
  给定视频，在新轨迹上联合合成画面与空间音频，提供真实场景数据 RWAVS。
- **NeurIPS 2022** · [Few-Shot Audio-Visual Learning of Environment Acoustics](https://arxiv.org/abs/2206.04006) · Sagnik Majumder · [项目](https://github.com/SAGNIKMJR/few-shot-rir)<br>
  从少量图像与回声预测新环境中任意声源和接收点之间的房间脉冲响应。
- **NeurIPS 2022** · [Learning Neural Acoustic Fields](https://arxiv.org/abs/2204.00628) · Andrew Luo · [项目](https://github.com/aluo-x/Learning_Neural_Acoustic_Fields)<br>
  把声源和听者的空间关系映射到声学响应，用连续声场表示插值未采样的听音位置。
- **ACM MM 2022** · [MESH2IR: Neural Acoustic Impulse Response Generator for Complex 3D Scenes](https://arxiv.org/abs/2205.09248) · Anton Ratnarajah · [项目](https://github.com/anton-jeran/MESH2IR)<br>
  从室内场景三角网格预测脉冲响应，便于在复杂几何环境中生成声学观测。
- **CVPR 2022** · [Visual Acoustic Matching](https://openaccess.thecvf.com/content/CVPR2022/papers/Chen_Visual_Acoustic_Matching_CVPR_2022_paper.pdf) · Changan Chen · [项目](https://github.com/facebookresearch/visual-acoustic-matching)<br>
  依据目标房间的图像重合成声音，为同一音频在不同房间中的数据增强提供方法。
- **ICASSP 2018** · [Pyroomacoustics: A Python Package for Audio Room Simulations and Array Processing Algorithms](https://arxiv.org/abs/1710.04196) · Robin Scheibler · [项目](https://github.com/LCAV/pyroomacoustics)<br>
  支持房间声学仿真与麦克风阵列处理，便于控制墙面、阵列几何和声源位置来检验测向算法。

[返回专题目录 ↑](#视听导航的支撑研究)

## 声学约束

**听见风险或担心打扰他人时，路线怎样改变？**

- **arXiv 2026** · [Control Barrier Functions with Audio Risk Awareness for Robot Safe Navigation on Construction Sites](https://arxiv.org/abs/2602.12416) · Johannes Mootz<br>
  用施工声检测结果动态调整避障安全裕量，研究声音作为风险提示时如何改变控制。
- **arXiv 2026** · [TACET: Context-Appropriate Acoustic-Social Navigation for Quadrupeds](https://arxiv.org/abs/2610.03828) · Sungsan Park<br>
  四足机器人根据视觉观察推断社交情境，联合选择路径和步态以降低自身脚步噪声。
- **CoRL 2024** · [ANAVI: Audio Noise Awareness using Visuals of Indoor environments for NAVIgation](https://arxiv.org/abs/2410.18932) · Vidhi Jain · [项目](https://github.com/vidhiJain/anavi)<br>
  ANAVI 结合室内视觉预测和机器人动作噪声，评估不同路线对听者的干扰，以规划更安静的路径。

[返回专题目录 ↑](#视听导航的支撑研究)

## 语音指令

**说话语气怎样影响指令可信度？**

- **IROS 2024** · [TrustNavGPT: Modeling Uncertainty to Improve Trustworthiness of Audio-Guided LLM-Based Robot Navigation](https://arxiv.org/abs/2408.01867) · Xingpeng Sun · [项目](https://xingpengsun0.github.io/trustnav/)<br>
  TrustNavGPT 从语气和语调判断口头指令的可信度，研究的是语音指令中的不确定性。

[返回专题目录 ↑](#视听导航的支撑研究)

## 环境评测

**场景来自哪里，怎样定义到达？**

- **CVPR 2023** · [Habitat-Matterport 3D Semantics Dataset](https://arxiv.org/abs/2210.05633) · Karmesh Yadav · [项目](https://aihabitat.org/datasets/hm3d-semantics/)<br>
  提供 HM3D 的实例和类别标注，便于把物体与合理的发声事件、候选观察位置对应起来。
- **NeurIPS Datasets and Benchmarks 2021** · [Habitat-Matterport 3D Dataset (HM3D): 1000 Large-scale 3D Environments for Embodied AI](https://arxiv.org/abs/2109.08238) · Santhosh K. Ramakrishnan · [项目](https://aihabitat.org/datasets/hm3d/)<br>
  HM3D 扩展了可用场景的规模与多样性，在构造新测试集时还需单独定义声源和传播模型。
- **arXiv 2020** · [ObjectNav Revisited: On Evaluation of Embodied Agents Navigating to Objects](https://arxiv.org/abs/2006.13171) · Dhruv Batra<br>
  细化物体导航中的目标定义、成功判据和可见性，帮助理解语义寻声中的目标视点。
- **arXiv 2019** · [The Replica Dataset: A Digital Replica of Indoor Spaces](https://arxiv.org/abs/1906.05797) · Julian Straub · [项目](https://github.com/facebookresearch/Replica-Dataset)<br>
  Replica 提供带纹理的室内重建，可与声学渲染配对；单独下载网格不包含导航回合。
- **ICCV 2019** · [Habitat: A Platform for Embodied AI Research](https://arxiv.org/abs/1904.01201) · Manolis Savva · [项目](https://github.com/facebookresearch/habitat-sim)<br>
  Habitat 把三维模拟、传感器和任务评测组织起来，支持可重复的具身导航实验。
- **arXiv 2018** · [On Evaluation of Embodied Navigation Agents](https://arxiv.org/abs/1807.06757) · Peter Anderson<br>
  提出 SPL 等具身导航评测建议，讨论停止动作、最短路与跨环境泛化。
- **3DV 2017** · [Matterport3D: Learning from RGB-D Data in Indoor Environments](https://arxiv.org/abs/1709.06158) · Angel Chang · [项目](https://github.com/niessner/Matterport)<br>
  Matterport3D 提供真实室内扫描与语义标注，是 SoundSpaces 和语义寻声任务的重要场景来源。

[返回专题目录 ↑](#视听导航的支撑研究)
