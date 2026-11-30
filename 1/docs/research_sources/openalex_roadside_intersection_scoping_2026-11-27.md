# OpenAlex 文献范围检索记录（2026-11-27）

数据库：OpenAlex Works API；检索日期：2026-11-27；时间过滤：2024-01-01 至 2026-11-27。

说明：每个检索式取相关性排序前 50 条；此为 scoping search，不是穷尽性系统综述。记录总匹配数与实际返回数，后续需要去重、筛选和全文核对。

## 检索式与结果数

| 检索式 | 日期范围内匹配数 | 返回数 |
|---|---:|---:|
| roadside camera BEV 3D object detection | 719 | 50 |
| roadside camera calibration vehicle trajectories vanishing point | 112 | 50 |
| multi-camera vehicle tracking cross-camera re-identification traffic intersection | 3643 | 50 |
| roadside cooperative perception camera lidar radar | 981 | 50 |
| lane topology mapping signalized intersection aerial imagery | 27 | 27 |
| traffic signal timing optimization camera queue estimation intersection | 882 | 50 |
| traffic digital twin roadside perception world model | 1166 | 50 |
| 3D occupancy world model autonomous driving BEV | 1806 | 50 |

去重后记录数：370

## 初步高相关记录（按各检索式返回顺序，需人工筛选）

### DriveVLA-W0: World Models Amplify Data Scaling Law in Autonomous Driving
- 年份：2026；日期：2026-04-20；引用数（OpenAlex）：184；类型：conference-paper
- 作者：Yingyan Li, Shuyao Shang, Weiwei Liu, Bing Zhan, Haochen Wang, Wang, Yuqi, Yuntao Chen, Xiaoman Wang
- 来源：International Conference on Learning Representations；链接：https://proceedings.iclr.cc/paper_files/paper/2026/hash/0d70423f59c5fdd24f0dd3fa52e34623-Abstract-Conference.html
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Scaling Vision-Language-Action (VLA) models on large-scale data offers a promising path to achieving a more generalized driving intelligence. However, VLA models are limited by a ``supervision deficit'': the vast model capacity is supervised by sparse, low-dimensional actions, leaving much of their representational power underutilized. To remedy this, we propose \textbf{DriveVLA-W0}, a training paradigm that employs world modeling to predict future images. This task generates a dense, self-supervised signal that compels the model to learn the underlying dynamics of the driving environment. We showcase the paradigm's versatility by instantiating it for two dominant VLA archetypes: an autoregr

### OccSora: 4D Occupancy Generation Models as World Simulators for Autonomous Driving
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：102；类型：article
- 作者：Lening Wang, Wenzhao Zheng, Yilong Ren, Han Jiang, Zhiyong Cui, Hou–Yong Yu, Jiwen Lu
- 来源：IEEE Transactions on Image Processing；链接：https://doi.org/10.1109/tip.2026.3687468
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Understanding the evolution of 3D scenes is crucial for autonomous driving. While conventional methods describe scene development through individual instance motions, world models provide a generative framework for modeling overall scene dynamics. However, most existing approaches rely on autoregressive next-token prediction, which suffers from error accumulation and limited global spatiotemporal reasoning, leading to degraded long-term consistency. To address these issues, we propose a diffusion-based 4D occupancy generation model, OccSora, to simulate 3D world evolution for autonomous driving. A 4D scene tokenizer is introduced to obtain compact spatiotemporal representations and enable hi

### AI-Powered CPS-Enabled Vulnerable-User-Aware Urban Transportation Digital Twin: Methods and Applications
- 年份：2026；日期：2026-01-28；引用数（OpenAlex）：26；类型：article
- 作者：Yongjie Fu, Mehmet Kerem Türkcan, Mahshid Ghasemi, Zhaobin Mo, Chengbo Zang, Abhishek Adhikari, Zoran Kostić, Gil Zussman
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2026.3656165
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：We present methods and applications for the development of digital twins (DT) for urban traffic management. While the majority of studies on the DT focus on its “eyes,” which is the emerging sensing and perception like object detection and tracking, what really distinguishes the DT from a traditional simulator lies in its “brain,” the prediction and decision making capabilities of extracting patterns and making informed decisions from what has been seen and perceived. In order to add value to urban transportation management, DTs need to be powered by artificial intelligence and complement with low-latency high-bandwidth sensing and networking technologies, in other words, cyberphysical syste

### ResWorld: Temporal Residual World Model for End-to-End Autonomous Driving
- 年份：2026；日期：2026-04-20；引用数（OpenAlex）：26；类型：conference-paper
- 作者：Jinqing Zhang, Zehua Fu, Zelin Xu, Wenying Dai, Qingjie Liu, Yunhong Wang
- 来源：International Conference on Learning Representations；链接：https://proceedings.iclr.cc/paper_files/paper/2026/hash/0b6df1a973b82b3cf7fadca6c387ae5a-Abstract-Conference.html
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：The comprehensive understanding capabilities of world models for driving scenarios have significantly improved the planning accuracy of end-to-end autonomous driving frameworks. However, the redundant modeling of static regions and the lack of deep interaction with trajectories hinder world models from exerting their full effectiveness. In this paper, we propose Temporal Residual World Model (TR-World), which focuses on dynamic object modeling. By calculating the temporal residuals of scene representations, the information of dynamic objects can be extracted without relying on detection and tracking. TR-World takes only temporal residuals as input, thus predicting the future spatial distribu

### Learning Vision-Language-Action World Models for Autonomous Driving
- 年份：2026；日期：2026-06-01；引用数（OpenAlex）：16；类型：conference-paper
- 作者：Guoqing Wang, Tang Pin, Xiangxuan Ren, Guodongfang Zhao, Bailan Feng, Chao Ma
- 来源：None；链接：https://doi.org/10.1109/cvprf71909.2026.00108
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Vision-Language-Action (VLA) models have recently achieved notable progress in end-to-end autonomous driving by integrating perception, reasoning, and control within a unified multimodal framework. However, they often lack explicit modeling of temporal dynamics and global world consistency, which limits their foresight and safety. In contrast, world models can simulate plausible future scenes but generally struggle to reason about or evaluate the imagined future they generate. In this work, we present VLA-World, a simple yet effective VLA world model that unifies predictive imagination with reflective reasoning to improve driving foresight. VLA-World first uses an action-derived feasible tra

### Digital twins for intelligent intersections: A literature review
- 年份：2026；日期：2026-11-13；引用数（OpenAlex）：13；类型：article
- 作者：Alben Rome Bagabaldo, Jürgen Hackl
- 来源：Transportation Research Interdisciplinary Perspectives；链接：https://doi.org/10.1016/j.trip.2026.102352
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Digital twins (DTs) are increasingly proposed as a pathway toward safer, more adaptive, and more efficient intersection management, yet the literature remains conceptually uneven and methodologically fragmented. This review critically synthesizes 99 studies on DTs and closely related DT-enabling systems for intelligent intersections through five analytical dimensions, namely (i) Architectures and Integration Frameworks, (ii) Data Pipelines and Simulation Fidelity, (iii) Artificial Intelligence and Machine Learning (AI/ML) for Twin-Enabled Traffic Control, (iv) Human-Centered Safety, Vulnerable Road Users (VRUs), and Ethics, and (v) Scaling, Orchestration, and Network Integration. The review 

### HeightFormer: Learning Height Prediction in Voxel Features for Roadside Vision Centric 3D Object Detection via Transformer
- 年份：2026；日期：2026-02-20；引用数（OpenAlex）：12；类型：article
- 作者：Zhang Zhang, Chao Sun, Chao Yue, Da Wen, Yujie Chen, Tianze Wang, Jianghao Leng
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2026.3659806
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Roadside vision centric 3D object detection has received increasing attention in recent years. It expands the perception range of autonomous vehicles, enhances the road safety. Previous methods focused on predicting per-pixel height rather than depth, making significant gains in roadside visual perception. While it is limited by the perspective property of near-large and far-small on image features, making it difficult for network to understand real dimension of objects in the 3D world. Bird’s Eye View (BEV) features and voxel features present the real distribution of objects in 3D world compared to the image features. However, BEV features tend to lose details due to the lack of explicit he

### GVCCS: a dataset for contrail identification and tracking on visible whole sky camera sequences
- 年份：2026；日期：2026-02-06；引用数（OpenAlex）：11；类型：article
- 作者：Gabriel Jarry, Ramon Dalmau, Philippe Very, Franck Ballerini, Stefania-Denisa Bocu
- 来源：Earth system science data；链接：https://doi.org/10.5194/essd-18-1037-2026
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Aviation’s climate impact includes not only CO 2 emissions but also significant non-CO 2 effects, especially from contrails. These ice clouds can alter Earth’s radiative balance, potentially rivaling the warming effect of aviation CO 2. Physics-based models provide useful estimates of contrail formation and climate impact, but their accuracy depends heavily on the quality of atmospheric input data and on assumptions used to represent complex processes like ice particle formation and humidity-driven persistence. Observational data from remote sensors, such as satellites and ground cameras, could be used to validate and calibrate these models. However, existing datasets do not explore all aspe

### UrbanTwin: Synthetic Roadside LiDAR Datasets
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：9；类型：article
- 作者：Muhammad Shahbaz, Shaurya Agarwal
- 来源：IEEE Open Journal of Intelligent Transportation Systems；链接：https://doi.org/10.1109/ojits.2026.3655581
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：This article presents UrbanTwin datasets—high-fidelity, realistic replicas of three public roadside lidar datasets: LUMPI, V2X-Real-IC, and TUMTraf-I. Each UrbanTwin dataset contains 10K annotated frames corresponding to one of the public datasets. Annotations include 3D bounding boxes, instance segmentation labels, and tracking IDs for six object classes, along with semantic segmentation labels for nine classes. These datasets are synthesized using emulated lidar sensors within realistic digital twins, modeled based on surrounding geometry, road alignment at lane level, and the lane topology and vehicle movement patterns at intersections of the actual locations corresponding to each real da

### A Synthetic Benchmark for Collaborative 3D Semantic Occupancy Prediction in V2X-Enabled Autonomous Driving
- 年份：2026；日期：2026-06-01；引用数（OpenAlex）：8；类型：conference-paper
- 作者：Hanlin Wu, Pengfei Lin, Ehsan Javanmardi, Naren Bao, Bo Qian, Hao Si, Manabu Tsukada
- 来源：Proceedings - IEEE International Conference on Robotics and Automation/Proceedings；链接：https://doi.org/10.1109/icra57385.2026.11697018
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：3D semantic occupancy prediction is an emerging perception paradigm in autonomous driving, providing a voxel-level representation of both geometric details and semantic categories. However, its effectiveness is inherently constrained in single-vehicle setups by occlusions, restricted sensor range, and narrow viewpoints. To address these limitations, collaborative perception enables the exchange of complementary information, thereby enhancing the completeness and accuracy of predictions. Despite its potential, research on collaborative 3D semantic occupancy prediction is hindered by the lack of dedicated datasets. To bridge this gap, we design a high-resolution semantic voxel sensor in CARLA 

### RCAlign: Revisiting Radar Camera Alignment by Contrastive Learning for 3D Object Detection
- 年份：2026；日期：2026-05-18；引用数（OpenAlex）：7；类型：article
- 作者：Linhua Kong, Dongxia Chang, Lian Liu, Zisen Kong, Pengyuan Li, Yao Zhao
- 来源：IEEE Transactions on Circuits and Systems for Video Technology；链接：https://doi.org/10.1109/tcsvt.2026.3694508
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Recently, 3D object detection algorithms based on radar and camera fusion have shown excellent performance, setting the stage for their application in autonomous driving perception tasks. Existing methods have focused on dealing with feature misalignment caused by the domain gap between radar and camera. However, they either neglect inter-modal features interaction during alignment or fail to effectively align features at the same spatial location across modalities. To alleviate the above problems, we propose a new alignment model called Radar Camera Alignment (RCAlign). Specifically, we design a Dual-Route Alignment (DRA) module based on contrastive learning to align and fuse the features b

### High-Fidelity Digital Twins for Bridging the Sim2Real Gap in LiDAR-Based ITS Perception
- 年份：2026；日期：2026-03-11；引用数（OpenAlex）：6；类型：article
- 作者：Muhammad Shahbaz, Shaurya Agarwal
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2026.3670713
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Sim2Real domain transfer offers a cost-effective and scalable approach for developing LiDAR-based perception (e.g., object detection, tracking, segmentation) in Intelligent Transportation Systems (ITS). However, perception models trained in simulation often underperform on real-world data due to distributional shifts. To address this Sim2Real gap, this paper proposes a high-fidelity digital twin (HiFi DT) framework that incorporates real-world background geometry, lane-level road topology, and sensor-specific specifications and placement. We formalize the domain adaptation challenge underlying Sim2Real learning and present a systematic method for constructing simulation environments that yie

### A Hierarchical Dynamic Path Planning Framework for Autonomous Vehicles Based on Physics-Informed Potential Field and TD3 Reinforcement Learning
- 年份：2026；日期：2026-04-07；引用数（OpenAlex）：5；类型：article
- 作者：Yan Pan, Yu Wang, Bin Ran
- 来源：Applied Sciences；链接：https://doi.org/10.3390/app16073610
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Autonomous driving in dense traffic demands policies that ensure safety, accurate path tracking, and ride comfort, yet reinforcement learning (RL) alone suffers from low sample efficiency and weak safety guarantees, while classical artificial potential field (APF) methods lack adaptability to dynamic scenarios. This paper proposes PIPF-TD3, which integrates APF theory with the Twin Delayed Deep Deterministic Policy Gradient (TD3) by embedding composite potential values and Doppler-weighted gradients as physics-informed features into the state vector. A Hybrid A* planner generates a reference path encoded as an attractive field; repulsive fields model nearby obstacles using real-time percepti

### FutrTrack: A Camera-LiDAR Fusion Transformer for 3D Multiple Object Tracking
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：5；类型：conference-paper
- 作者：Martha T. Teye, Ori Maoz, Matthias Rottmann
- 来源：International Conference on Computer Vision Theory and Applications；链接：https://doi.org/10.5220/0014292200004084
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：We propose FutrTrack, a modular camera-LiDAR multi-object tracking framework that builds on existing 3D detectors by introducing a transformer-based smoother and a fusion-driven tracker. Inspired by the query-based tracking frameworks, FutrTrack employs a multi-modal two-stage transformer refinement and tracking pipeline. Our fusion tracker integrates bounding boxes with multi-modal bird’s eye view (BEV) fusion features from multiple cameras and LiDAR without the need for an explicit motion model. The tracker assigns and propagates identities across frames, leveraging both geometry and semantic cues for robust re-identification under occlusion and viewpoint changes. Prior to tracking, we ref

### VALISENS: A Validated Innovative Multi-Sensor System for Cooperative Automated Driving
- 年份：2026；日期：2026-06-01；引用数（OpenAlex）：4；类型：conference-paper
- 作者：Lei Wan, Hannan Ejaz Keen, Prabesh Gupta, Andreas Eich, Michael Klöppel-Gersdorf, Marcel Kettelgerdes, Maximilian Bialdyga, Alexey V. Vinel
- 来源：IEEE Vehicular Technology Conference；链接：https://doi.org/10.1109/vtc2026-spring68026.2026.11757749
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Reliable perception remains a key challenge for Connected Automated Vehicles (CAVs) in complex real-world environments, where varying lighting conditions and adverse weather degrade sensing performance. While existing multi-sensor solutions improve local robustness, they remain constrained by limited sensing range, line-of-sight occlusions, and sensor failures on individual vehicles. This paper introduces VALISENS, a validated cooperative perception system that extends multi-sensor fusion beyond a single vehicle through Vehicle-to-Everything (V2X)-enabled collaboration between Connected Automated Vehicles (CAVs) and intelligent infrastructure. VALISENS integrates onboard and roadside LiDARs,

### DLWM: Dual Latent World Models enable Holistic Gaussian-centric Pre-training in Autonomous Driving
- 年份：2026；日期：2026-04-01；引用数（OpenAlex）：4；类型：preprint
- 作者：Yiyao Zhu, Ying Xue, Haiming Zhang, Guangfeng Jiang, Wending Zhou, Xu Yan, Jiantao Gao, Yingjie Cai
- 来源：arXiv；链接：http://arxiv.org/abs/2604.00969
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Vision-based autonomous driving has gained much attention due to its low costs and excellent performance. Compared with dense BEV (Bird's Eye View) or sparse query models, Gaussian-centric method is a comprehensive yet sparse representation by describing scene with 3D semantic Gaussians. In this paper, we introduce DLWM, a novel paradigm with Dual Latent World Models specifically designed to enable holistic gaussian-centric pre-training in autonomous driving using two stages. In the first stage, DLWM predicts 3D Gaussians from queries by self-supervised reconstructing multi-view semantic and depth images. Equipped with fine-grained contextual features, in the second stage, two latent world m

### OWMDrive: Causality-Aware End-to-End Autonomous Driving via 4D Occupancy World Model
- 年份：2026；日期：2026-09-01；引用数（OpenAlex）：4；类型：conference-paper
- 作者：Junjie Cheng, Ruiqi Song, Ye Wu, Nanxin Zeng, Ximiao Li, Yunfeng Ai
- 来源：IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS)；链接：https://doi.org/10.1109/iros61738.2026.11776286
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Autonomous driving systems are steadily moving toward end-to-end paradigms to mitigate the limited adaptability of rule-based pipelines in complex traffic environments. However, most existing learning-based methods still make decisions from static representations of the current scene, without explicit future rollouts or modeling of the temporal causal dynamics in traffic interactions. This limitation often results in unstable or overly conservative planning under high-uncertainty conditions, such as occlusions and unexpected events. To overcome these challenges, we introduce OWMDrive, a generative end-to-end driving framework built upon an Occupancy World Model for multistep 3D occupancy for

### Roadside Monocular 3D Detection Prompted by 2D Detection
- 年份：2026；日期：2026-03-06；引用数（OpenAlex）：3；类型：conference-paper
- 作者：Yechi Ma, Wei Hua, Yanan Li, Shu Kong
- 来源：IEEE Winter Conference on Applications of Computer Vision；链接：https://doi.org/10.1109/wacv61042.2026.00189
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Roadside monocular 3D detection requires detecting objects of predefined classes in an RGB frame and predicting their 3D attributes, such as bird’s-eye-view (BEV) locations. It has broad applications in traffic control, vehicle-vehicle communication, and vehicle-infrastructure cooperative perception. To address this task, we introduce Promptable 3D Detector (Pro3D), a novel detector design that leverages 2D detections as prompts. We build our Pro3D upon two key insights. First, compared to a typical 3D detector, a 2D detector is "easier" to train due to fewer loss terms and performs significantly better at localizing objects w.r.t 2D metrics. Second, once 2D detections precisely locate objec

### RC-GeoCP: Geometric Consensus for 4D Radar-Camera Collaborative Perception
- 年份：2026；日期：2026-02-28；引用数（OpenAlex）：3；类型：preprint
- 作者：Xiaokai Bai, Lianqing Zheng, Runwei Guan, Siyuan Cao, Songkai Wang, Huiliang Shen
- 来源：arXiv；链接：https://arxiv.org/abs/2603.00654
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Collaborative perception (CP) extends sensing range through feature sharing, but most systems remain LiDAR-centric. Camera and 4D radar sensing combines dense semantics with lower-cost range--velocity measurements, yet exploiting their complementarity across agents remains difficult. Camera depth ambiguity produces spatially diffuse BEV evidence, while sparse transmission couples the choice of evidence to its subsequent contribution. Separate acquisition and aggregation objectives can assign conflicting source preferences to the retained evidence. We propose RC-GeoCP, connecting radar-grounded representation with persistent receiver--source attribution. Geometric Structure Rectification (GSR

### Real-Time Traffic Management in Smart Cities: A Systematic Literature Review of Application Paradigms, Control Architectures, and Implementation Barriers
- 年份：2026；日期：2026-06-21；引用数（OpenAlex）：3；类型：review
- 作者：Asmae Dribi, Mohamed Essaaidi, Ghezlane Halhoul Merabet, Junaid Qadir, Driss Benhaddou
- 来源：Applied Sciences；链接：https://doi.org/10.3390/app16126241
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Smart Mobility plays a key role in Smart Cities, given its ability to support the rollout of intelligent transport systems, allowing for more sustainable urban transportation and greater interoperability across diverse mobility modes. Furthermore, Smart Mobility is essential to maximize the quality of life for the community while advancing principles of sustainability, economic development, technological innovation, and collaborative governance. Real-Time Traffic Management (RTTM) emerges as a vital technology for optimizing traffic management in Smart Mobility. Using the PRISMA framework, the proposed systematic literature review examines 165 peer-reviewed publications related to RTTM resea

### Learnability-Driven Submodular Optimization for Active Roadside 3D Detection
- 年份：2026；日期：2026-01-04；引用数（OpenAlex）：2；类型：preprint
- 作者：Ruiyu Mao, Baoming Zhang, Nicholas Ruozzi, Yu Guo
- 来源：arXiv；链接：http://arxiv.org/abs/2601.01695
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Roadside perception datasets are typically constructed via cooperative labeling between synchronized vehicle and roadside frame pairs. However, real deployment often requires annotation of roadside-only data due to hardware and privacy constraints. Even human experts struggle to produce accurate labels without vehicle-side data (image, LIDAR), which not only increases annotation difficulty and cost, but also reveals a fundamental learnability problem: many roadside-only scenes contain distant, blurred, or occluded objects whose 3D properties are ambiguous from a single view and can only be reliably annotated by cross-checking paired vehicle--roadside frames. We refer to such cases as inheren

### Radar-Camera Extrinsic Calibration for Roadside Infrastructure: A Systematic Review
- 年份：2026；日期：2026-06-19；引用数（OpenAlex）：2；类型：review
- 作者：Zeynab Rokhi, Ali Emadi
- 来源：Vehicles；链接：https://doi.org/10.3390/vehicles8060137
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：The growth of Intelligent Transportation Systems (ITS) has made high-quality perception data from multi-sensor setups essential. Pairing millimeter-wave (mmW) radar with a monocular camera is a common way to recover three-dimensional information about the environment, but aligning the two is difficult because sparse radar point clouds and dense camera images differ sharply in how they sense a scene. The problem grows more severe in roadside infrastructure, where the high mounting elevation introduces perspective distortion that vehicle-mounted systems rarely face. This paper presents a systematic review, conducted under the Preferred Reporting Items for Systematic Reviews and Meta-Analyses (

### Real-Time High-Precision Detection of Vehicle Trajectories Using DAS
- 年份：2026；日期：2026-03-01；引用数（OpenAlex）：2；类型：article
- 作者：Huijuan Wu, Zhichao Wang, Yuanyuan Song, Anjie SUN, Chenhui HUANG, Shibo HAN, Yu WU, Yunjiang RAO
- 来源：Photonic Sensors；链接：https://doi.org/10.26599/phos.2026.9560008
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Fiber-optic distributed acoustic sensing (DAS) offers a promising solution for continuous traffic monitoring; however, its widespread deployment is often hindered by poor signal quality, resulting in fragmented and faint vehicle trajectories. Existing techniques − including conventional signal processing and deep learning models − struggle to accurately reconstruct trajectories and estimate traffic parameters under such challenging conditions. To overcome these limitations, we propose the DAS-hierarchical vehicle estimation network (DAS-HiVENet), an end-to-end framework that fundamentally advances the state-of-the-art through three key innovations: a two-stage preprocessing pipeline for nois

### Physical Parameters Estimation Using Roadside Monocular Vision
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：2；类型：article
- 作者：Nijia Zhang, Ming-Feng Lu, Shoutong Yuan, Chen Liu, Yan Wang, Zhen Yang, Canjie Zhu, Ziyi Chen
- 来源：IET Intelligent Transport Systems；链接：https://doi.org/10.1049/itr2.70138
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Roadside sensing is an important part of intelligent traffic management systems (ITMSs) for collecting and processing information. In order to better assess and maintain the stability and safety of objects in traffic scenes, all types of basic information are required. This paper proposes a monocular vision‐based object parameter measurement and geolocation method to address the problems of high cost and limited information dimension of traditional roadside sensors. Object detection and geometric transformation mapping are combined to achieve efficient estimation of key physical parameters with input of monocular images, and global navigation satellite system (GNSS) information is further in

### InfraOcc: An Infrastructure Occupancy Benchmark with Static-to-Dynamic Reasoning
- 年份：2026；日期：2026-08-31；引用数（OpenAlex）：2；类型：preprint
- 作者：Lei Yang, Xiaokai Bai, Boqi Li, Chunmian Lin, Li Wang, Ziying Song, Jiahuan Zhang, Enhui Ma
- 来源：arXiv；链接：https://arxiv.org/abs/2608.30657
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Fixed-viewpoint infrastructure sensors repeatedly observe the same traffic space, making roadside 3D occupancy structurally different from ego-vehicle perception: a near-persistent static scaffold is overlaid with sparse, short-lived dynamic events. Existing occupancy benchmarks and methods, however, are built around moving ego vehicles and neither measure nor exploit this structure, instead treating occupancy as flat one-shot voxel classification. We address this gap from both data and model perspectives. We build InfraOcc, to our knowledge, the first real-world infrastructure-side semantic occupancy benchmark, with dense voxel annotations for 290 multi-modal sequences in a fixed roadside f

### UTDT: A Baseline Benchmark for Urban Traffic Flow Digital Twins via Roadside LiDAR–Camera Fusion
- 年份：2026；日期：2026-01-14；引用数（OpenAlex）：2；类型：article
- 作者：Haidong Wang, Pengfei Xiao, Ao Liu, Jianhua Zhang, Qia Shan
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2026.3651290
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Digital twin (DT) technology has emerged as a key enabler for bridging the gap between physical and virtual worlds, providing real-time synchronization, monitoring, and optimization capabilities. However, in the field of intelligent transportation and autonomous driving, most existing DT systems remain limited to single-scene simulations or simplified traffic models, lacking the ability to maintain spatiotemporal consistency and continuous vehicle identities across multiple intersections. To address these limitations, this paper proposes an Urban Traffic Flow Digital Twin (UTDT) framework that builds a high-fidelity, multi-scene representation of traffic flow. UTDT integrates four core modul

### A DTW-Based Spatio-Temporal Synchronization Method for Radar and Camera Fusion
- 年份：2026；日期：2026-03-28；引用数（OpenAlex）：2；类型：article
- 作者：Jingjing Li, Juan Liu, Xiuping Li, Chengliang Zhong, Xiyan Sun
- 来源：Sensors；链接：https://doi.org/10.3390/s26072108
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Roadside perception systems, also known as roadside units (RSUs), are critical in Vehicle-to-Everything (V2X) applications, yet spatio-temporal asynchrony between multiple sensors severely compromises the accuracy of fusion. In this paper, a spatio-temporal synchronization method for millimeter-wave (MMW) radar and camera fusion is proposed, integrating target matching based on dynamic time warping (DTW) with spatio-temporal parameter estimation. Leveraging the advantages of DTW in time-series alignment to calculate the similarity between radar and visual trajectories enables target matching and parameter estimation in sparse scenes. This method was validated on a real-world dataset containi

### OSM+: Billion-Level OpenStreetMap Dataset for City-wide Experiments
- 年份：2026；日期：2026-09-29；引用数（OpenAlex）：2；类型：conference-paper
- 作者：Zheng, Guanjie, Su, Ziyang, Wang, Yiheng, Luo, Yuhang, Zhang, Hongwei, Zhou, Xuanhe, Kong, Linghe, Fan Wu
- 来源：International Conference on Machine Learning；链接：https://proceedings.mlr.press/v306/zheng26r.html
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Road network data provides rich information about cities, but processing worldwide OpenStreetMap (OSM) data is computationally intensive, and the resulting graphs are often difficult to unify for benchmarking downstream tasks. Existing graph learning benchmarks fail to capture the billion-scale and unique topological properties of real-world road networks, leaving model scalability underexplored. To close this gap, we process OSM data with distributed cloud computing using 5,000 cores and release \textbf{OSM+}, a structured worldwide 1-billion-vertex road network graph dataset designed for high accessibility and usability. OSM+ is open source and globally downloadable, providing an open-box 

### Signal Timing Optimization Method for Intersections Under Mixed Traffic Conditions
- 年份：2026；日期：2026-01-14；引用数（OpenAlex）：2；类型：article
- 作者：Hongwu Li, Yangsheng Jiang, Bin Zhao
- 来源：Algorithms；链接：https://doi.org/10.3390/a19010071
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：The increasing proliferation of new energy vehicles and autonomous vehicles has led to the formation of mixed traffic flows characterized by diverse driving behaviors, posing new challenges for intersection signal control. To address this issue, this study proposes a multi-class customer feedback queuing network (MCFFQN) model that incorporates state-dependent road capacity and congestion propagation mechanisms to accurately capture the stochastic and dynamic nature of mixed traffic flows. An evaluation framework for intersection performance is established based on key indicators such as vehicle delay, the energy consumption of new energy vehicles, and the fuel consumption and emissions of c

### Harnessing floating car data, traffic camera observations, and network flow analysis for traffic volume estimation
- 年份：2026；日期：2026-10-12；引用数（OpenAlex）：2；类型：article
- 作者：Antonina Kosikova, Mehmet Kerem Türkcan, Ahmed Darrat, Andrew W. Smyth
- 来源：Discover Civil Engineering；链接：https://doi.org/10.1007/s44290-026-00657-x
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Floating Car Data (FCD) have been increasingly adopted by cities and transportation agencies to monitor traffic conditions. Despite the advantages of broad spatial coverage and high temporal resolution, such data provide only a partial representation of urban traffic, with systematic biases across corridors and time periods. In contrast, surveillance cameras can provide high-fidelity traffic information, but only at a limited set of locations, typically sparsely distributed across the road network. This study presents a hybrid modeling and calibration framework that leverages these complementary data sources to produce physically consistent, network-wide estimates and short-horizon forecasts

### SPSC: Sparse and Scalable Multi-Modal 3D Occupancy Prediction for Autonomous Driving
- 年份：2026；日期：2026-03-14；引用数（OpenAlex）：2；类型：conference-paper
- 作者：Qingju Guo, Shuang Li, Binhui Xie, Jing Geng, Wei Li
- 来源：Proceedings of the AAAI Conference on Artificial Intelligence；链接：https://doi.org/10.1609/aaai.v40i6.42441
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：3D semantic occupancy prediction offers a nuanced representation of the surrounding environment, which is crucial for ensuring the safety of autonomous driving. However, fine-grained scene representations inevitably result in cubic growth in data scale, which imposes substantial demands on model architecture and computational complexity, especially in high-resolution scenarios. Existing approaches for handling high-resolution scenes typically obtain fine-grained features by grid sampling on low-resolution feature map, resulting in limited sparsity and insufficient feature interaction. This paper presents a framework leveraging SParse representation and SCalable feature interaction to address

### Roadside Multimodal Sensor Fusion for 3-D Object Detection: A Review
- 年份：2026；日期：2026-06-09；引用数（OpenAlex）：1；类型：article
- 作者：Yiqi QIN, Hao Su, N. Y. Wang, Deyong Shang, Jia Shun Shi, Xiaoxi Hu
- 来源：IEEE Sensors Journal；链接：https://doi.org/10.1109/jsen.2026.3699674
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Roadside perception systems deployed on fixed infrastructure such as intersections and gantries offer an infrastructurecentric vantage point for Intelligent Transportation Systems, enabling persistent and large-area monitoring of complex traffic environments. Within this paradigm, roadside 3D object detection plays a pivotal role in capturing diverse traffic participants beyond the inherent constraints of vehicle-mounted sensing. However, achieving reliable roadside perception remains challenging, as single-modality solutions are susceptible to long-range sensing degradation, severe occlusions, expansive fields of view, and adverse illumination or weather conditions. Multi-modal sensor fusio

### RECO: Region-Aware Compensation for Extrinsic Perturbations in Roadside 3D Detection
- 年份：2026；日期：2026-09-09；引用数（OpenAlex）：1；类型：conference-paper
- 作者：Junsheng Du, Zhaocheng He, Ye Lu
- 来源：Lecture notes in computer science；链接：https://doi.org/10.1007/978-3-032-37044-0_14
- 命中检索式：roadside camera BEV 3D object detection

### Mobile Traffic Camera Calibration from Road Geometry for UAV-Based Traffic Surveillance
- 年份：2026；日期：2026-05-12；引用数（OpenAlex）：1；类型：preprint
- 作者：Alexey Popov, Natalia Trukhina, Vadim Vashkelis
- 来源：arXiv；链接：https://arxiv.org/abs/2605.11900
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Unmanned aerial vehicles (UAVs) can provide flexible traffic surveillance where fixed roadside cameras are unavailable, costly, or impractical. However, raw UAV video is difficult to use for traffic analytics because vehicle motion is observed in perspective image coordinates rather than in a stable metric road coordinate system. This paper presents a lightweight pipeline for converting monocular oblique UAV traffic video into a local metric bird's-eye-view (BEV) representation. Visible road geometry, including lane markings, road borders, and crosswalks, is used to estimate a road-plane homography from image coordinates to metric ground-plane coordinates. Vehicle observations from dataset a

### Calibration-Free Vehicle Speed Estimation: A Monocular Keypoint-Template Approach
- 年份：2026；日期：2026-08-17；引用数（OpenAlex）：1；类型：preprint
- 作者：Gaofeng Su, Keya Li, Raja Sengupta, Kara Maria Kockelman
- 来源：arXiv；链接：https://arxiv.org/abs/2608.16785
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：This paper proposes a calibration-free framework for reliably and effectively estimating vehicle speeds from monocular videos, without relying on roadway features, camera calibration, or roadway-feature-based reference objects. The proposed framework estimates vehicle speeds using a 36-keypoint vehicle template and a homography matrix updated at each frame. A YOLO-based keypoint detection module is trained on diverse datasets, and two estimation strategies are compared: keypoint-only tracking and warped optical flow with dense spatial aggregation. Speed is estimated by projecting displacements into metric space using the homography, with validation conducted on over 400 video clips from road

### Generalizable Vision-Based Framework for Vehicle Trajectory Estimation and Conflict Analysis at Intersections
- 年份：2026；日期：2026-09-16；引用数（OpenAlex）：1；类型：article
- 作者：Swaranjit Roy, Ahmed Abdelhadi, Sherif M. Gaweesh
- 来源：Transportation Research Record Journal of the Transportation Research Board；链接：https://doi.org/10.1177/03611981261481529
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：The lack of scalable and cost-effective methods for extracting actionable vehicle trajectories from existing traffic closed-circuit television (CCTV) infrastructure limits proactive traffic safety analysis. Traditional trajectory estimation approaches often rely on LiDAR, radar, or calibrated camera systems, which are costly and lack scalability. This study introduces a novel, plug-and-play framework for vision-based vehicle trajectory estimation using monocular CCTV footage that is generalizable across locations. The proposed system combines homography-based birds eye view transformation with a You Only Look Once (YOLO)v8-oriented bounding box (OBB) detection to estimate vehicle trajectorie

### Vision-Based Vehicle State and Behavior Analysis for Aircraft Stand Safety
- 年份：2026；日期：2026-03-13；引用数（OpenAlex）：1；类型：article
- 作者：Ke Tang, Liang Zeng, Tianxiong Zhang, Di Zhu, Wenjie Liu, Xinping Zhu
- 来源：Sensors；链接：https://doi.org/10.3390/s26061821
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：With the continuous elevation of aviation safety standards, accurate monitoring of ground support vehicles in aircraft stand areas has become a critical task for enhancing overall aircraft stand operational safety. Given the limitations of existing surface movement radar and multi-camera surveillance systems in terms of cost, deployment complexity, and coverage, this paper proposes a lightweight vision-based framework for vehicle state perception and spatiotemporal behavior analysis oriented toward aircraft stand safety. Leveraging existing fixed monocular monitoring resources in the stand area, the framework first establishes a precise mapping from image pixel coordinates to the physical pl

### Dynamic global tracker for online multi camera multi vehicle tracking
- 年份：2026；日期：2026-01-24；引用数（OpenAlex）：1；类型：article
- 作者：Xi Chen, Sixian Chan, Bin Guo, Yuan Yao, Feng Hong, Jiafa Mao, Xiaolong Zhou
- 来源：Scientific Reports；链接：https://doi.org/10.1038/s41598-026-35768-z
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Multi-camera multi-target Tracking (MCMT) is often regarded as a downstream task of Multi-Object Tracking (MOT). Traditional methods typically follow an offline pipeline involving detection, re-identification, single-camera tracking, and post-hoc clustering, which leads to poor real-time performance, high computational cost, and weak adaptability in dynamic environments. Moreover, trackers tailored for specific locations overly rely on manually crafted information like road topology and camera calibration, reducing their effectiveness in varied scenarios. We propose Dynamic Global Tracking (DGT), an innovative online framework for Multi-Camera Multi-Target (MCMT) vehicle tracking. Unlike tra

### FEMOT: Multi-Object Tracking using Frame and Event Cameras
- 年份：2026；日期：2026-06-12；引用数（OpenAlex）：1；类型：preprint
- 作者：Shiao Wang, Xiao Wang, Chao Wang, Yitao Li, M Y Liu, Bo Jiang, Yaowei Wang, Yi Tian
- 来源：arXiv；链接：https://arxiv.org/abs/2606.14094
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Conventional RGB cameras have been widely used in multi-object tracking due to their ability to capture rich appearance and semantic information. However, their performance is often degraded under complex real-world challenges, such as motion blur, low illumination, and overexposure. Bio-inspired event cameras offer high temporal resolution and high dynamic range, providing complementary cues under extreme scenarios. Nevertheless, RGB-event multi-object tracking remains underexplored due to the lack of large-scale and well-annotated datasets. To address this issue, we propose FEMOT, a large-scale RGB-event multi-object tracking dataset that covers diverse real-world scenarios and 14 challeng

### Cross-camera vehicle trajectory reconstruction in roadside surveillance networks with partial and minimal overlaps
- 年份：2026；日期：2026-03-13；引用数（OpenAlex）：1；类型：article
- 作者：Xi Luo, Haoran Yuan, Zhongfu Jin, Yujie Zhang
- 来源：Urban Lifeline；链接：https://doi.org/10.1007/s44285-026-00064-9
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Cross-camera vehicle trajectory reconstruction is essential for roadside perception systems supporting traffic analysis, safety evaluation, and infrastructure monitoring. In practical deployments, roadside cameras often exhibit partial or minimal overlaps, providing limited spatiotemporal continuity and making cross-camera association challenging. This paper proposes a global trajectory reconstruction framework designed for such roadside surveillance networks. Single-camera trajectories are first extracted and projected into a unified road-plane coordinate system through calibration, enabling metric-level comparison across views. Appearance features and motion cues are then jointly exploited

### EdgeML-Driven Real-Time Vehicle Tracking and Traffic Control for Traffic Management in Smart Cities
- 年份：2026；日期：2026-02-25；引用数（OpenAlex）：1；类型：article
- 作者：Hyago V. L. B. Silva, Davi Rosim, Felipe A. P. de Figueiredo, Samuel  Baraldi Mafra, Ahmed Shaharyar Khwaja, Alagan Anpalagan
- 来源：Applied Sciences；链接：https://doi.org/10.3390/app16052216
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：The escalating global rates of traffic accidents in urban areas and the growing demands of smart cities underscore the urgent need for advanced real-time monitoring solutions. This paper presents an EdgeML-based system for vehicle tracking that performs real-time speed and distance analysis and traffic violation detection. This is achieved by deploying a YOLOv8 object detection model on a Raspberry Pi 5 with a Coral USB Edge TPU accelerator. The system integrates computer vision and IoT technologies to enable real-time processing. It utilizes the Message Queuing Telemetry Transport (MQTT) protocol to allow scalable communication between distributed edge devices and a central MongoDB database

### 4D Radar Meets LiDAR and Camera: Cooperative Perception under Adverse Weather
- 年份：2026；日期：2026-05-29；引用数（OpenAlex）：1；类型：preprint
- 作者：Melih Yazgan, Iramm Hamdard, Qiyuan Wu, J. Marius Zoellner
- 来源：arXiv；链接：https://arxiv.org/abs/2606.00416
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Cooperative perception is important for autonomous driving but remains fragile when cameras and LiDAR degrade in adverse weather. We address this challenge by integrating 4D imaging radar as a weather-robust modality into collaborative perception and introducing a Doppler-guided spatial attention mechanism for multi-agent fusion. Our approach extends two representative backbones: a radar-camera pipeline where radar substitutes LiDAR, and a LiDAR-radar pipeline where radar complements LiDAR. To support evaluation, we release radar-augmented benchmarks, OPV2V-R and Adver-City-R, with physics-based LiDAR degradation. Experiments show strong robustness gains in fog and rain, including substantia

### Mitigating Systematic Errors in Roadside Camera-Based V2X Perception
- 年份：2026；日期：2026-06-01；引用数（OpenAlex）：1；类型：conference-paper
- 作者：Maxime Cancouët, Hervé Ruellan, Romain Bellessort, Isabelle MORVAN, Éric Nassor, Heikki Hyyti, Jean‐Marie Bonnin
- 来源：IEEE Intelligent Vehicles Symposium；链接：https://doi.org/10.1109/iv66570.2026.11624113
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：As Cooperative Intelligent Transport Systems (C-ITS) continue to evolve, roadside infrastructure equipped with cameras, lidars, and radars to detect and report objects through Collective Perception Messages (CPMs) will play a crucial role in enhancing the situational awareness of connected users within the monitored environment. In the longer term, Connected and Autonomous Vehicles (CAVs) are expected to integrate such information with their on-board sensor data to support decision-making processes that may directly impact road users safety. To enable this, infrastructure-generated messages must provide highly accurate information on detected objects, particularly regarding their kinematic p

### CLIFE: Camera-LiDAR Fusion Framework for Edge-Deployable Roadside VRU Perception
- 年份：2026；日期：2026-07-17；引用数（OpenAlex）：1；类型：preprint
- 作者：Tam Bang, Hoang H. Nguyen, Lei Cheng, Lihao Guo, Siyang Cao, Hussam Abubakr, Tianya Terry Zhang, Austin Harris
- 来源：arXiv；链接：https://arxiv.org/abs/2607.16154
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Reliable roadside perception of vulnerable road users (VRUs) remains challenging under occlusions, variable lighting, and diverse weather conditions, particularly under strict edge-computing and latency constraints. Existing multi-sensor fusion systems rely on cloud or server-grade infrastructure, creating a deployment gap at real-world intersections. We present CLIFE, an edge-native camera-LiDAR fusion framework that integrates targetless online calibration and lightweight late-fusion tracking entirely on a single embedded device, without cloud offloading. CLIFE adaptively refines camera-LiDAR alignment on demand and performs multi-sensor fusion and track association with O(N log N) per-fra

### RESOLVE: A Multi-resolution and Multi-modal Dataset for Roadside Cooperative Perception
- 年份：2026；日期：2026-10-02；引用数（OpenAlex）：1；类型：conference-paper
- 作者：Shaozu Ding, 吕松 Lü Song, Marco De Vincenzi, Dajiang Suo
- 来源：Lecture notes in computer science；链接：https://doi.org/10.1007/978-3-032-37520-9_12
- 命中检索式：roadside cooperative perception camera lidar radar

### Reinforcement Learning-Based Traffic Signal Control for IoT-Enabled Intersections
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：1；类型：article
- 作者：Yousef AlSaqabi
- 来源：IEEE Open Journal of Intelligent Transportation Systems；链接：https://doi.org/10.1109/ojits.2026.3739219
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Urban traffic congestion remains a persistent challenge in car-dependent cities, imposing significant economic and societal costs. Traffic signal systems are increasingly deployed as networked cyber-physical components within smart-city infrastructures, where distributed sensing and edge intelligence enable adaptive traffic management. This paper investigates reinforcement learning (RL) as an edge-intelligent approach for adaptive traffic signal operation at a signalized urban intersection in Kuwait. A Proximal Policy Optimization (PPO)-based controller is developed to dynamically allocate green-phase durations using locally observed traffic states, without relying on future demand informati

### 3D digital twin modeling of arterial traffic flow using trajectory data from roadside LiDAR for C-V2X applications
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：1；类型：dissertation
- 作者：Anjiang Chen
- 来源：Rutgers University Community Repository (Rutgers University)；链接：https://www.proquest.com/LegacyDocView/DISSNUM/32574071
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Cellular Vehicle-to-Everything (C-V2X) is the prevailing technology of Connected Vehicle (CV) technologies that uses cellular 4G or 5G network to deliver CV Society of Automotive Engineers (SAE) J2735 and J3224 messages to enable a wide range of traffic safety, mobility, and environmental applications as recommended by the U.S. Department of Transportation. Recently, with the rapid development roadside high-resolution sensing technologies, such as LiDAR (Light Detection and Ranging) and deep-learning-based computer vision sensors, the deployment of C-V2X applications no longer relying on trajectories reported by on-board units (OBUs) in vehicles but based on the complete trajectory data from

### Infrastructure-Centric World Models: Bridging Temporal Depth and Spatial Breadth for Roadside Perception
- 年份：2026；日期：2026-04-19；引用数（OpenAlex）：1；类型：preprint
- 作者：Siyuan Meng, Chengbo Ai
- 来源：arXiv；链接：https://arxiv.org/abs/2604.17651
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：World models, generative AI systems that simulate how environments evolve, are transforming autonomous driving, yet all existing approaches adopt an ego-vehicle perspective, leaving the infrastructure viewpoint unexplored. We argue that infrastructure-centric world models offer a fundamentally complementary capability: the bird's-eye, multi-sensor, persistent viewpoint that roadside systems uniquely possess. Central to our thesis is a spatio-temporal complementarity: fixed roadside sensors excel at temporal depth, accumulating long-term behavioral distributions including rare safety-critical events, while vehicle-borne sensors excel at spatial breadth, sampling diverse scenes across large ro

### Beyond digital twins: The rise of cognitive twins in 6G and beyond wireless systems
- 年份：2026；日期：2026-06-30；引用数（OpenAlex）：1；类型：article
- 作者：Ian Fuat Akyildiz, Tuğçe Bilen
- 来源：ITU Journal on Future and Evolving Technologies；链接：https://doi.org/10.52953/hdrh7241
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Digital twins have emerged as a key enabler for monitoring, simulation, and optimization in complex systems. However, existing approaches remain fundamentally centered on state replication and prediction, lacking the ability to systematically reuse experience, interpret system behavior, and support interactive decision-making under dynamic conditions. In this article, we introduce the cognitive twin as a new system paradigm that extends state synchronization with structured cognitive capabilities, including perception, memory, causal reasoning, and interaction. Unlike traditional digital twins and their learning-based extensions, a cognitive twin maintains an evolving cognitive state that su

### TWM: Multimodal data generation engine via traffic world model
- 年份：2026；日期：2026-09-01；引用数（OpenAlex）：1；类型：article
- 作者：Zhenyu Zhang, Jiaqi Wang, Chunmian Lin, Lei Yang, Chuang Zhang, Zhanwen Liu, Jianshan Zhou, Xuting Duan
- 来源：Communications in Transportation Research；链接：https://doi.org/10.26599/commtr.2026.9640045
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Generative modeling has emerged as a mainstream paradigm for data synthesis, offering a promising solution to data scarcity and insufficient coverage of long-tail scenarios. Despite remarkable progress in autonomous driving (AD), its potential for traffic data generation from roadside or infrastructure perspectives remains largely underexplored. To this end, we proposed the first traffic-oriented world model termed the traffic world model (TWM) for controllable and high-fidelity multimodal data generation. It was built upon a unified conditional diffusion transformer (cDiT) architecture, which generated a controllable roadside-view image from a structured road-agent layout, and the image was

### Multiview BEV Fusion From Vehicle-on-Board and Roadside Cameras for 3-D Object Detection
- 年份：2026；日期：2026-02-10；引用数（OpenAlex）：0；类型：article
- 作者：Tianxuan Fu, Guoqiang Mao, Xiaojiang Ren, Keyin Wang, Wei Xiang, Xiaohu Ge
- 来源：IEEE Sensors Journal；链接：https://doi.org/10.1109/jsen.2026.3661270
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：3D object detection, a sought-after feature for connected and autonomous vehicles (CAVs), offers precise localization and classification of obstacles by estimating their spatial attributes from 2D images. This approach addresses the limitation of traditional 2D detection, which lacks spatial information. However, the task becomes challenging in complex environments with occlusions and restricted line-of-sight views, such as intersections and winding roads. Fortunately, roadside infrastructure equipped with traffic cameras, commonly deployed at these critical locations, offers a wider field of view. It can therefore provide valuable support to CAVs and improve object detection performance. Ve

### RG-BEV: A Height-Prior Guided Framework for Roadside 3D Object Detection
- 年份：2026；日期：2026-04-01；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Yuxuan Liu, Xia Wu
- 来源：IEEE International Conference on Computational Electromagnetics；链接：https://doi.org/10.1109/iccem68495.2026.11628489
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Bird's-eye-view (BEV) based roadside 3D object detection often suffers from geometric misalignment caused by inaccurate monocular height estimation, particularly in complex scenarios involving elevated roadside viewpoints. To address this issue, this paper proposes Radar-Guided BEV (RG-BEV), a BEV perception framework that incorporates high-precision elevation measurements from 4D millimeter-wave (mmWave) radar to provide explicit geometric priors. Specifically, a Height-Aware Feature Attention Alignment (HFAA) module is proposed to achieve feature-level geometric alignment and a Dynamic Height Offset Refinement (DHOR) module is designed for projection-level continuous refinement. Experiment

### Camera and LiDAR BEV Fusion for Cooperative 3D Object Detection on TUMTraf V2X
- 年份：2026；日期：2026-06-11；引用数（OpenAlex）：0；类型：preprint
- 作者：Muhammad Shahbaz, Shaurya Agarwal
- 来源：arXiv；链接：https://arxiv.org/abs/2606.12981
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：We describe a Camera and LiDAR fusion detector developed for the TUMTraf V2X cooperative 3D object detection track of the DriveX 2026 challenge. The detector fuses three roadside cameras with a fused infrastructure-plus-vehicle point cloud in a shared bird's-eye-view space and predicts boxes through a CenterPoint-style head with a generalized IoU regression loss and an IoU quality re-ranking head. Trained on the provided train and validation splits, the model reaches a 3D mAP of 0.85 on the public Codabench test split. While iterating on the system, we observed that 44 of the 50 test frames are also present in the released train (40) and validation (4) splits with their labels. We therefore 

### FGA-BEVFusion: Frequency-Guided Attention for LiDAR–Camera BEV Fusion in 3D Object Detection
- 年份：2026；日期：2026-11-19；引用数（OpenAlex）：0；类型：article
- 作者：Zechang Ye, Haiyang Yu, Shuai Liu, Han Jiang, Yilong Ren
- 来源：Journal of Intelligent and Connected Vehicles；链接：https://doi.org/10.26599/jicv.2026.9210111
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Multi-sensor 3D object detection is essential for autonomous driving; however, it faces three persistent challenges: scale variations across objects, structural degradation of fine-grained features during view transformation, and ambiguous object boundaries in complex scenes. To address these issues, we propose FGA-BEVFusion, a LiDAR–camera bird's-eye-view (BEV) fusion framework built upon a novel frequency-guided attention (FGA) mechanism that explicitly preserves structural information in the frequency domain. FGA operates in the view space before BEV projection: a Multi-Spectral Channel Attention (MCA) module adaptively reweights spectral responses, and a Structure-Aware Edge Injection (S

### TempoBEV: explicit motion modeling and velocity-aware fusion for roadside monocular 3D object detection
- 年份：2026；日期：2026-06-19；引用数（OpenAlex）：0；类型：article
- 作者：Haoyun Zhang, Wen Gang Yang, Aiping Pang, Qianchuan Zhao
- 来源：Measurement Science and Technology；链接：https://doi.org/10.1088/1361-6501/ae7aa6
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：In roadside monocular 3D detection, existing bird’s-eye view (BEV) methods only leverage single frames, overlooking the inter-frame geometric consistency inherent in fixed-camera continuous observations. This neglected temporal cue leads to inaccurate localization of dynamic objects and temporally inconsistent false responses from static backgrounds. To address this, we propose TempoBEV, a temporally enhanced detection framework based on explicit motion prior modeling. Its core MotionBEV module constructs a height-hypothesis-based temporal cost volume, combined with ConvGRU and illumination-invariant features, to predict pixel-level binary motion state, discrete velocity direction, and speed

### NCGR: Noise-Conditional Gated Rectification for Camera Extrinsic Perturbations in BEV 3D Object Detection
- 年份：2026；日期：2026-08-04；引用数（OpenAlex）：0；类型：preprint
- 作者：Wenbin Pan, Wanhao Liu, Liwei Luo, Panshuo Li, Yong Xu, Renquan Lu
- 来源：arXiv；链接：https://arxiv.org/abs/2608.03895
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Camera-based bird's-eye-view (BEV) 3D detection typically assumes accurate and fixed camera extrinsics. In detectors using spatial cross-attention (SCA), extrinsic perturbations displace the image-plane projections of BEV reference points, causing queries to sample features from incorrect regions and degrading detection performance. To address this failure mode, Noise-Conditional Gated Rectification (NCGR) is proposed to compensate for projection errors without explicitly estimating a full six-degree-of-freedom extrinsic correction. For each query-camera pair, a 2D rectification offset is predicted and modulated by a camera-level gate to rectify the base projection before native deformable s

### Attention-Driven Image Feature Enhancement Method for Roadside BEV Perception
- 年份：2026；日期：2026-05-29；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Chao Wang, Haibo Sun, Xupeng Fu, Saizhe Men, Zhijia Liu, Moran Li
- 来源：Lecture notes in mechanical engineering；链接：https://doi.org/10.1007/978-981-95-5852-0_1
- 命中检索式：roadside camera BEV 3D object detection

### BEV-based collaborative distillation and multi-domain transformer fusion for autonomous driving 3D object detection
- 年份：2026；日期：2026-11-06；引用数（OpenAlex）：0；类型：article
- 作者：Shujian Zhang, Subing Liu
- 来源：Frontiers in Mechanical Engineering；链接：https://doi.org/10.3389/fmech.2026.1937227
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Introduction Autonomous driving systems in complex traffic environments require accurate detection of 3D objects, such as vehicles, pedestrians, and cyclists. Methods To address challenges such as unstable image depth, sparse Light Detection and Ranging (LiDAR) point clouds, and insufficient cross-modal fusion, this study proposes a Bird’s Eye View (BEV)-based Instance-Context Collaborative Distillation and Multi-domain Transformer Fusion (BICD-MTF) architecture. First, multi-view image features and LiDAR point cloud features are mapped into a unified BEV space. Next, instance structural relationship guided distillation and BEV context response collaborative distillation are employed to enha

### FA-BEVFusion: LiDAR-Camera Fusion for 3D Roadside Perception
- 年份：2026；日期：2026-01-23；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Linjie Di, Xin Cheng, Jingmei Zhou, Tao Dai
- 来源：International Conference on Robotics, Automation and Intelligent Transportation Systems (RAITS)；链接：https://doi.org/10.1109/raits68656.2026.11580129
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：With the advancement of smart city infrastructure and vehicle-road collaboration technologies, roadside perception systems have become a critical focus in autonomous driving, leveraging the inherent advantage of a top-down perspective. However, in roadside scenarios, the image features of distant small targets in 3D object detection tasks are inherently weak, and point cloud data tends to become extremely sparse as the distance from the sensor grows. Conventional multi-modal fusion algorithms struggle to effectively model the inter-modal correlations between heterogeneous data modalities, leading to constrained detection accuracy in roadside 3D object detection. To address these challenges, 

### Spatiotemporal Calibration, Fusion Strategies, and Future Sensing Modalities for Robust Roadside 3-D Object Detection: A Review
- 年份：2026；日期：2026-09-17；引用数（OpenAlex）：0；类型：article
- 作者：Haolin Shen, Xiaopeng Hu, Xuyang Li, Di Yuan, Rui Chen
- 来源：IEEE Sensors Journal；链接：https://doi.org/10.1109/jsen.2026.3733081
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Infrastructure-based perception systems are pivotal to the advancement of Vehicle-to-Everything (V2X) cooperative autonomous driving, providing a comprehensive macroscopic perspective that mitigates the blind spots and limited sensing horizon inherent to onboard sensors. LiDAR and camera fusion has become the mainstream solution for reliable traffic monitoring. By leveraging complementary geometric and semantic information, this approach significantly enhances 3D object detection performance. However, unlike vehicle-side perception, roadside systems confront unique challenges regarding long-term robustness, specifically spatiotemporal misalignment caused by the mechanical instability of sens

### Structure-Aware Calibration Refinement for Monocular Roadside Cameras Using a Horizontal Ground-Coordinate Objective and Road-Patch Phase Correlation
- 年份：2026；日期：2026-09-30；引用数（OpenAlex）：0；类型：article
- 作者：Ikhyeon Jo, Goo-Man Park
- 来源：Sensors；链接：https://doi.org/10.3390/s26196227
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Monocular roadside cameras require accurate image-to-ground mapping and correction of view changes caused by mounting-structure deformation. We combine a horizontal ground-coordinate calibration objective with road-patch phase correlation and affine correction on selected approximately planar road sections with an approximately constant grade. The initial calibration uses 190 reviewed image-global navigation satellite system (GNSS) correspondences from 14 equally weighted cameras at seven sites. With all available control points used for fitting, the camera-balanced mean horizontal position error (MHPE) at those points decreases from 0.259 to 0.196 m (24.4%), and the all-point root mean squa

### On-the-Fly Homographies Calibration for Multi-Camera Tracking
- 年份：2026；日期：2026-09-16；引用数（OpenAlex）：0；类型：preprint
- 作者：David Voihanski, Mor Sinai, B.Z. Bobrovsky
- 来源：arXiv；链接：https://arxiv.org/abs/2609.18582
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Precise multi-camera tracking traditionally relies on rigorous 3D site calibration, yet this requirement is often operationally impossible in large-scale deployments. Privacy regulations frequently prohibit recording video for offline calibration; limited bandwidth precludes synchronizing high-resolution streams from hundreds of cameras; and covering immense physical sites with calibration targets is logistically infeasible. We present a multi-camera homography calibration system designed to overcome these barriers through "on-the-fly" geometric refinement. Starting from coarse manual homographies, we introduce a centroid-based projection optimization (PO) that continuously aligns the ground

### Distributed Traffic State Estimation in Connected Vehicle and Roadside Infrastructure Networks
- 年份：2026；日期：2026-07-10；引用数（OpenAlex）：0；类型：preprint
- 作者：Vincent de Heij, M. Umar B. Niazi, Saeed Ahmed, Karl Henrik Johansson
- 来源：arXiv；链接：https://arxiv.org/abs/2607.09874
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：This paper proposes a distributed traffic state estimation framework that combines infrastructure sensors and connected vehicles as cooperative sensing nodes. Using Vehicle-to-Everything (V2X) communication, nearby nodes exchange local estimates and update them through a distributed Kalman filter designed for a second-order macroscopic traffic flow model. A consensus step fuses heterogeneous information across the network, while projection steps enforce physically consistent traffic states. We evaluate the method on HighD and NGSIM data, and on microscopic SUMO simulations that capture transient congestion. The results show accurate reconstruction of highway traffic states and detection of n

### Vehicle Following Distance Violation Detection with City Surveillance Cameras
- 年份：2026；日期：2026-10-28；引用数（OpenAlex）：0；类型：article
- 作者：Yılmaz Dikilitaş, Ahmet Sayar
- 来源：Sensors；链接：https://doi.org/10.3390/s26216815
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Maintaining an adequate following distance reduces the risk of rear-end collisions, but monitoring it with fixed urban surveillance cameras requires image observations to be converted into reliable metric quantities. This study presents and validates a measurement pipeline for following-distance violations from a single fixed camera. Vehicles are detected with YOLO11 and tracked with ByteTrack, BoT-SORT or OC-SORT; the bottom-centre of each bounding box is mapped to a longitudinal road coordinate by a per-lane homography whose along-road scale is calibrated once from loop-meter speeds. Vehicle speed, time headway, front-to-front spacing and time to collision are estimated from the trajectori

### Sensitivity of Inter-Point Distance Measurement to Control-Point Coordinate Error in a Panoramic Camera
- 年份：2026；日期：2026-10-05；引用数（OpenAlex）：0；类型：article
- 作者：Rihards Krišlauks, Rainers Kozlovskis, Teodors Eglītis, Jānis Judvaitis
- 来源：Sensors；链接：https://doi.org/10.3390/s26196300
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Vision-based traffic monitoring recovers metric quantities such as inter-vehicle distances by mapping the image to the ground plane through a planar homography. In deployed systems, this homography is often fitted from ground control points whose world coordinates are obtained from satellite orthoimagery, where each coordinate is uncertain by about one image pixel. The impact of this control-point coordinate error on the measured distance has not been quantified for a single fixed camera. This paper evaluates a 180-degree panoramic camera (AXIS P3807-PVE) on two adjacent ground-plane regions, each referenced to RTK-surveyed control points and mapped by a separate homography. Control-point co

### Weak Calibration Cross-Fusion Framework for Multi-Modal 3D Object Detection on Unmanned Surface Vehicles
- 年份：2026；日期：2026-05-06；引用数（OpenAlex）：0；类型：article
- 作者：Yong Li, Dehang Lian, Jialong Du, Dongxu Gao, Xiangrong Xu, Xiang Gong
- 来源：Journal of Marine Science and Engineering；链接：https://doi.org/10.3390/jmse14090867
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：The field of intelligent transportation on inland waterways is experiencing rapid growth, driven by the global pursuit of enhanced waterway safety, operational efficiency, and environmental sustainability. In real-world autonomous operation scenarios of unmanned surface vehicles (USVs), image-based 2D object detection methods are insufficient to meet the demands of 3D environmental modeling and accurate perception of dynamic objects. Existing 3D perception systems for USVs depend heavily on precise sensor calibration. However, projection offsets between point clouds and images—caused by water surface fluctuations and complex outdoor environments—hinder the practical deployment of these metho

### DOU-Pose: Robust Camera-Based Visual Localization for Autonomous Vehicles in Repetitive and Low-Texture Intelligent Transportation Environments
- 年份：2026；日期：2026-08-10；引用数（OpenAlex）：0；类型：article
- 作者：Xin’an QIU, Liwen Wang, Zezheng Dong, Xiao Xiao, Zhihao Liu, Lin Zhu, Jingyin Wang, Hao Xu
- 来源：Sensors；链接：https://doi.org/10.3390/s26165070
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Accurate and robust vehicle localization is essential for autonomous driving. However, existing visual pose estimation methods often struggle in scenarios dominated by repetitive structures or sparse textures. These conditions lead to ambiguous predictions of 3D scene coordinates and a high proportion of structured outliers-erroneous predictions forming coherent clusters that deceive standard estimators. To address these limitations, this paper proposes DOU-Pose (Depthwise Over-parameterized U-shaped Pose estimation), a visual pose estimation framework built upon the Differentiable SAmple Consensus (DSAC)* pipeline. The core idea is to enhance the discriminative capability of scene coordinat

### Accurate Localization of Road Traffic Objects on the Road Plane Using Surveillance Camera Imagery
- 年份：2026；日期：2026-06-01；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Jan Gawroński, Witold Czajewski
- 来源：Progress in Applied Electrical Engineering (PAEE)；链接：https://doi.org/10.1109/paee71887.2026.11660687
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Accurate vehicle localization from monocular roadside surveillance cameras is important for intelligent transportation systems, traffic monitoring, and traffic conflict analysis. Standard approaches often estimate vehicle position from the center of the detector bounding box, which can produce large errors due to perspective distortion and parallax, especially for elevated cameras and large vehicles. This paper proposes a two-stage geometry-aware localization pipeline that estimates the projection of the vehicle footprint onto the road plane. First, vehicles are detected using a YOLO26-based detector. Second, a dedicated ResNet34 regression network predicts four corner points corresponding t

### Video Anomaly Detection Through Spatial–Temporal Feature Relocalization and Calibrated Trajectory Modeling
- 年份：2026；日期：2026-03-13；引用数（OpenAlex）：0；类型：article
- 作者：Jie Xu, Chenglizhao Chen, Xinyu Liu, Mengke Song, Huaye Zhang
- 来源：Electronics；链接：https://doi.org/10.3390/electronics15061199
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：To address the limitations of existing video anomaly detection methods that overly rely on pixel-space reconstruction and are sensitive to background noise and object scale variations, a self-supervised contrastive learning approach that integrates spatial–temporal feature relocalization with camera-calibrated trajectory modeling is proposed. The proposed method takes spatial–temporal feature relocalization as the core task and constructs a feature-level contrastive learning mechanism to guide the model to focus on discriminative local appearance variations and global temporal semantic evolution. While suppressing background interference and scale-related noise, the method enhances the model

### Forecasting-Aware Digital Twin Calibration for Reliable Multi-Horizon Traffic Prediction
- 年份：2026；日期：2026-03-06；引用数（OpenAlex）：0；类型：article
- 作者：Zeyad AlJundi, Taqwa Ahmed Alhaj, Fatin A. Elhaj, Inshirah Idris, Tasneem Darwish
- 来源：Network；链接：https://doi.org/10.3390/network6010013
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Digital twin systems are becoming an important tool in intelligent transportation management, as they provide simulation-based environments for monitoring, analyzing, and predicting traffic behavior. However, the predictive performance of traffic digital twins is often limited by the quality and temporal consistency of sensor-level data generated from microscopic simulations. Most current calibration methods focus mainly on matching macroscopic traffic indicators, such as vehicle count and speed, without explicitly addressing the requirements of multi-horizon forecasting. This creates a gap between achieving realistic simulations and building reliable predictive models. This research propose

### AI-Powered Animal-Vehicle Collision Prevention Systems: A Comprehensive Review
- 年份：2026；日期：2026-04-21；引用数（OpenAlex）：0；类型：article
- 作者：Kaaviyashri Saraboji, Dipankar Mitra, Savisesh Malampallayil
- 来源：Electronics；链接：https://doi.org/10.3390/electronics15081767
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Animal-vehicle collisions (AVCs) pose a significant threat to road safety, wildlife conservation, and transportation systems worldwide. Advances in artificial intelligence (AI) and computer vision have enabled intelligent detection and mitigation systems aimed at reducing such collisions. This review synthesizes the current state of AI-powered AVC prevention systems, examining deep learning architectures, multimodal sensor technologies, real-time processing frameworks, and system-level integration strategies. We analyze the transition from traditional computer vision methods to modern deep neural networks, evaluate sensor fusion approaches, and assess existing wildlife detection datasets and

### Vehicle Pose Measurement with a Single Image via the Double-Dual-Ellipse Feature of Wheel Rims
- 年份：2026；日期：2026-09-17；引用数（OpenAlex）：0；类型：article
- 作者：Xu Guan, Rui Wang, Huiying Lin
- 来源：Sensors；链接：https://doi.org/10.3390/s26185880
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：The precise measurement of the vehicle pose is a key technology for achieving the intelligent inspection and understanding of vehicle behavior. This paper presents a vehicle pose measurement method utilizing a line-space dual-ellipse representation of wheel rims. First, a dual quadratic curve formulation is established to model wheel-rim projection ellipses, where the common tangent extraction is transformed into a generalized eigenvalue problem, enabling analytical vehicle rotation recovery from a single image. Second, a metric vehicle translation recovery scheme is developed by integrating the vehicle's longitudinal wheelbase constraint. The research conducts comprehensive and systematic e

### Robust Vision Systems for Connected and Autonomous Vehicles: Security Challenges and Attack Vectors
- 年份：2026；日期：2026-02-10；引用数（OpenAlex）：0；类型：preprint
- 作者：Sandeep Gupta, Roberto Passerone
- 来源：arXiv；链接：https://arxiv.org/abs/2602.09740
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Connected and Autonomous Vehicles (CAVs), which is critical for achieving Level-5 autonomous driving. Safe and reliable CAV navigation depends on robust vision systems that enable accurate detection of objects, lane markings, and traffic signs. This survey presents a reference architecture for CAV vision systems (CAVVS) and uses it to derive a system-level threat model that maps assets, vulnerabilities, and attack points to three concrete attack surfaces (data, model, input) across the perception lifecycle. We examine attack vectors targeting each surface, rigorously evaluating their implications for confidentiality, integrity, and availability (CIA) and comparing them by adversary capabilit

### A comprehensive survey on deep reinforcement learning for autonomous vehicles urban driving: Approaches, challenges, and future directions
- 年份：2026；日期：2026-07-13；引用数（OpenAlex）：0；类型：article
- 作者：El houssine Amraouy, Oumayma Lablali, Ali Yahyaouy, Hicham Chaoui, Sanaa Faquir, Hamid Gualous
- 来源：Scientific African；链接：https://doi.org/10.1016/j.sciaf.2026.e03522
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Deep Reinforcement Learning (DRL) integration has resulted in notable progress in the development of autonomous driving systems (ADS). DRL is an effective approach for autonomous vehicles (AVs) because of its capacity to manage intricate decision-making processes in dynamic and unpredictable contexts. This study provides a comprehensive review of DRL approaches applied to ADS, with a focus on key components such as planning, control, localization, mapping, and scene understanding. We examine various DRL methods: value-based, policy-based, and actor-critic, and highlight their contributions to real-time decision-making, low-level vehicle control, path planning, and trajectory optimization. In

### Navigational Safety of Marine Surface Vehicles in Restricted Visibility: From Intelligent Vision to Vision-Centered Multi-Sensor Fusion
- 年份：2026；日期：2026-11-04；引用数（OpenAlex）：0；类型：preprint
- 作者：Ryan Wen Liu, Fengchuan Song, Tianxiang Wang, Guobei Peng, 김영롱, Xian Zhong, Hooi-Siang Kang, Maohan Liang
- 来源：arXiv；链接：https://arxiv.org/abs/2611.05818
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Marine surface vehicles (MSVs) have attracted considerable attention for their commercial, scientific, and military applications. Owing to their favorable performance-to-cost ratio, shipboard cameras are widely used to detect and recognize potentially hazardous situations across diverse operational scenarios. However, visual perception is inevitably degraded by restricted conditions, including irregular motion of the imaging platform, adverse weather, and long imaging distances. To improve situational awareness and navigation capabilities, complementary sensors, such as the automatic identification system (AIS), radar, and light detection and ranging (LiDAR), etc., have become essential ship

### Real-Time Urban Traffic Monitoring System Based on Edge Computing: Vehicle Speed Estimation via Homography and Automatic License Plate Recognition on Jetson Orin NX for Andean Urban Corridors
- 年份：2026；日期：2026-10-29；引用数（OpenAlex）：0；类型：article
- 作者：Javier Mendoza-Calderon, Hemerson Lizarbe Alarcón, Angel Hugo Vilchez-Peña, Diego O. Tenorio-Huarancca, Santiago Fernández, Harby Pareja Melgar, Wilmer Moncada, Cristhian Aldana
- 来源：Sensors；链接：https://doi.org/10.3390/s26216845
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：This paper presents a distributed edge computing system for real-time urban traffic monitoring that integrates vehicle speed estimation and automatic license plate recognition (ALPR) on NVIDIA Jetson Orin NX devices. The system addresses the need for low-cost, automated traffic enforcement in developing urban environments where certified radar-based speed measurement infrastructure is not available. The proposed architecture consists of two independent processing nodes. The first node performs speed estimation using an IMOU aerial camera, YOLO26n-based vehicle detection, ByteTrack multi-object tracking, perspective homography transformation, and Kalman filtering for instantaneous speed compu

### Point Cloud for Wireless Communications: A Comprehensive Survey on Fundamentals, Techniques, and Applications
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：0；类型：article
- 作者：Yu Ling Zheng, Kezhi Wang, Zhicheng Du, Wenji Xi, Gang Yu, Jinbo Hou, Haonan Hu, Jie Zhang
- 来源：IEEE Communications Surveys & Tutorials；链接：https://doi.org/10.1109/comst.2026.3742692
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Point cloud has recently emerged as a promising technology for next-generation wireless communication systems, offering precise geometric representations of complex environments. Despite growing interest, a comprehensive survey on its integration with wireless communications remains lacking. To bridge this gap, this survey provides a thorough review of state-of-the-art methods and applications of the point cloud across various wireless communication tasks over the last six years. We first systematically categorize point cloud acquisition approaches, including photogrammetry, light detection and ranging, structured light scanner, and radar. Subsequently, we investigate how point cloud effecti

### One World, Dual Timeline: Decoupled Spatio-Temporal Gaussian Scene Graph for 4D Cooperative Driving Reconstruction
- 年份：2026；日期：2026-05-08；引用数（OpenAlex）：0；类型：preprint
- 作者：Yulong Chen, Xiaoyun Dong, Haoyu Zhang, Zongxian Yang, Lewei Xie, Xinke Li, Yifan Zhang, Kai Wang
- 来源：arXiv；链接：https://arxiv.org/abs/2605.07910
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Reconstructing dynamic scenes from Vehicle-to-Infrastructure Cooperative Autonomous Driving (VICAD) data is fundamentally complicated by temporal asynchrony: vehicle and infrastructure cameras operate on independent clocks, capturing the same dynamic agent such as cars and pedestrians at different physical times. Existing Gaussian Scene Graph methods implicitly assume synchronized observations and assign a single pose per agent per frame, which is an assumption that breaks in cooperative settings, where the resulting gradient conflicts cause severe ghosting on dynamic agents. We identify this as a representation-level failure, not an optimization artifact: we prove that any single-timeline f

### SPOT: Map-grounded camera handoff for unsupervised multi-camera vehicle tracking
- 年份：2026；日期：2026-09-18；引用数（OpenAlex）：0；类型：article
- 作者：yujin roh, Inho Jake Park, Chigon Hwang
- 来源：Pattern Recognition；链接：https://doi.org/10.1016/j.patcog.2026.114954
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection

### Track Net – AI-Powered Vehicle Individual Tracking through Networked CCTV Cameras
- 年份：2026；日期：2026-04-13；引用数（OpenAlex）：0；类型：article
- 作者：Sayali Varpe, Shravani Kulkarni, Sonali Mali, Vinaya Kore, Akanksha Ramesh Solankurkar
- 来源：International Research Journal on Advanced Engineering and Management (IRJAEM)；链接：https://doi.org/10.47392/irjaem.2026.0123
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：The rapid urbanization and exponential growth in vehicular movement have made traffic management, road safety, and surveillance critical challenges for modern cities. Traditional Closed-Circuit Television (CCTV) systems primarily serve as passive monitoring tools, relying heavily on human supervision and often resulting in inefficiencies, missed violations, and delayed responses. To address these limitations, this paper introduces TrackNet, an AI-powered surveillance system designed to detect and track vehicles and individuals through networked CCTV cameras. Leveraging advanced deep learning techniques such as YOLOv8 for real-time detection, TrackNet integrates multiple modules including Aut

### Decentralized Multi-View, Multi-Zone Tracking for Scalable Camera Networks
- 年份：2026；日期：2026-10-20；引用数（OpenAlex）：0；类型：preprint
- 作者：David Voihanski, Mor Sinai, B.Z. Bobrovsky
- 来源：arXiv；链接：https://arxiv.org/abs/2610.33069
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：We present a decentralized multi-view tracking system for scalable camera networks. Single-view detections are projected to bird's-eye-view (BEV) coordinates and fused by independent multi-view trackers, each managing a dynamic spatial zone. To support scalability across spatially partitioned camera networks, we introduce a decentralized layer for trajectory unification, utilizing a locking protocol and periodic track-merging operations termed global collate. This process is supported by a delayed-output buffering mechanism that retroactively applies history corrections. The configurable delay window absorbs asynchronous coordination latency and helps stabilize cross-zone identity consistenc

### Efficient Online 3D Multi-Camera Multi-Object Tracking and Pose Estimation
- 年份：2026；日期：2026-04-16；引用数（OpenAlex）：0；类型：preprint
- 作者：Linh Van Ma, Tran Thien Dat Nguyen, Juhua Hu, Wei Cheng, Moongu Jeon
- 来源：arXiv；链接：https://arxiv.org/abs/2604.16522
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：This paper proposes a fast and online method for jointly performing 3D multi-object tracking and pose estimation using multiple monocular cameras. Our algorithm requires only 2D bounding box and pose detections, eliminating the need for costly 3D training data or computationally expensive deep learning models. Our solution is an efficient implementation of a Bayes-optimal multi-object tracking filter, enhancing computational efficiency while maintaining accuracy. We demonstrate that our algorithm is significantly faster than state-of-the-art methods without compromising accuracy, using only publicly available pre-trained 2D detection models. We also illustrate the robust performance of our a

### Multi-Modal LLMs and Multi-Camera Tracking across an Edge- Fog-Cloud Architecture: Toward Inclusive Smart Urban Mobility
- 年份：2026；日期：2026-03-09；引用数（OpenAlex）：0；类型：preprint
- 作者：Mourad Raif, Abdessamad El Rharras, Rachid Saadane, Abdellah Chehri
- 来源：Research Square；链接：https://doi.org/10.21203/rs.3.rs-8952135/v1
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：The integration of Generative Artificial-Intelligence (Gen-AI) with edge computing techniques opens a large spectrum of opportunities in intelligent transportation system (ITS), where emerging mobility infrastructures can significantly benefit vulnerable road users, and specifically visually impaired people (VIP). In this paper, we propose a human-aware, three-tier Edge-Fog-Cloud architecture which unlocks mutual recognition between vehicles and visually impaired individuals, through distributed multimodal perception, reasoning, and communication. Compared to conventional centralized frameworks, this framework presents the interaction of multi-camera tracking, multimodal large language model

### Cross-camera Tracking Technology for Intelligent Communities Based on Deep Learning and Fuzzy Clustering Algorithms
- 年份：2026；日期：2026-09-25；引用数（OpenAlex）：0；类型：article
- 作者：Yufang Zhu, Zhihua Han
- 来源：Information Technology And Control；链接：https://doi.org/10.5755/j01.itc.55.3.44169
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：In the current construction of smart communities, continuous tracking across cameras has become the key to improving security efficiency. This study aims at the existing problems such as identity consistency maintenance, noise interference and perspective changes in cross-camera target tracking in intelligent communities. Furthermore, it proposes an intelligent cross-camera tracking technology based on an improved fuzzy C-means clustering algorithm and deep learning. In the image segmentation stage, this research improves the robustness of the segmentation algorithm in complex monitoring scenarios by constructing an affinity matrix that fuses pixel and regional information, and introducing s

### Winter Road Condition Monitoring with Traffic Surveillance Cameras and Deep Learning
- 年份：2026；日期：2026-04-28；引用数（OpenAlex）：0；类型：article
- 作者：Xing Wang, Maosu Wang, Z Z Wang, Heyueyang Li, Muyun Du, Cuiyan Zhang, Chenlong Yuan, C Zhang
- 来源：Urban Science；链接：https://doi.org/10.3390/urbansci10050230
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Winter road snow significantly alters surface friction conditions and traffic capacity, serving as a critical factor contributing to traffic accidents, congestion, and temporary traffic control measures. Compared with sparsely deployed road sensors and labor-intensive field inspections, traffic surveillance cameras offer advantages such as dense spatial coverage, low deployment cost, and continuous observation capability, providing a feasible solution for segment-level winter road condition monitoring. To meet traffic management needs, this study categorizes the impact of road snow on passability into four classes: Clear, Light, Medium, and Heavy. A road snow coverage dataset containing 10,4

### Air-Ground-Infrastructure Cooperative Perception Dataset
- 年份：2026；日期：2026-10-20；引用数（OpenAlex）：0；类型：dataset
- 作者：Tianheng Zhu, Yiheng Feng, Yumeng Bai
- 来源：Purdue University Research Repository；链接：https://doi.org/10.4231/fdxd-gr37
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：The air-Ground-Infrastructure Cooperative Perception Dataset (AGI-Coop) was collected at a signalized urban intersection using two instrumented vehicles, one roadside sensing unit, one hovering unmanned aerial vehicle (UAV), and one escort UAV. Each vehicle carries a roof-mounted LiDAR, exterior cameras, and a GNSS/IMU system. The roadside infrastructure integrates 32- and 64-beam LiDARs with complementary viewing angles, a video camera, and a long-range radar. Both UAVs use high-resolution cameras to record downward-facing 4K video footage. The collection contains more than 6,000 synchronized multi-agent timestamps, comprising over 400,000 3D bounding boxes, an average of 65.3 objects per f

### Air-Ground-Infrastructure Cooperative Perception Dataset [supporting dataset; Set 2 of 5]
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：0；类型：dataset
- 作者：Tianheng Zhu, Yiheng Feng, Yumeng Bai
- 来源：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/94346
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：The air-Ground-Infrastructure Cooperative Perception Dataset (AGI-Coop) was collected at a signalized urban intersection using two instrumented vehicles, one roadside sensing unit, one hovering unmanned aerial vehicle (UAV), and one escort UAV. Each vehicle carries a roof-mounted LiDAR, exterior cameras, and a GNSS/IMU system. The roadside infrastructure integrates 32- and 64-beam LiDARs with complementary viewing angles, a video camera, and a long-range radar. Both UAVs use high-resolution cameras to record downward-facing 4K video footage. The collection contains more than 6,000 synchronized multi-agent timestamps, comprising over 400,000 3D bounding boxes, an average of 65.3 objects per f

### Air-Ground-Infrastructure Cooperative Perception Dataset [supporting dataset; Set 5 of 5]
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：0；类型：dataset
- 作者：Tianheng Zhu, Yiheng Feng, Yumeng Bai
- 来源：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/94350
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：The air-Ground-Infrastructure Cooperative Perception Dataset (AGI-Coop) was collected at a signalized urban intersection using two instrumented vehicles, one roadside sensing unit, one hovering unmanned aerial vehicle (UAV), and one escort UAV. Each vehicle carries a roof-mounted LiDAR, exterior cameras, and a GNSS/IMU system. The roadside infrastructure integrates 32- and 64-beam LiDARs with complementary viewing angles, a video camera, and a long-range radar. Both UAVs use high-resolution cameras to record downward-facing 4K video footage. The collection contains more than 6,000 synchronized multi-agent timestamps, comprising over 400,000 3D bounding boxes, an average of 65.3 objects per f

### Air-Ground-Infrastructure Cooperative Perception Dataset [supporting dataset; Set 4 of 5]
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：0；类型：dataset
- 作者：Tianheng Zhu, Yiheng Feng, Yumeng Bai
- 来源：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/94348
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：The air-Ground-Infrastructure Cooperative Perception Dataset (AGI-Coop) was collected at a signalized urban intersection using two instrumented vehicles, one roadside sensing unit, one hovering unmanned aerial vehicle (UAV), and one escort UAV. Each vehicle carries a roof-mounted LiDAR, exterior cameras, and a GNSS/IMU system. The roadside infrastructure integrates 32- and 64-beam LiDARs with complementary viewing angles, a video camera, and a long-range radar. Both UAVs use high-resolution cameras to record downward-facing 4K video footage. The collection contains more than 6,000 synchronized multi-agent timestamps, comprising over 400,000 3D bounding boxes, an average of 65.3 objects per f

### Air-Ground-Infrastructure Cooperative Perception Dataset [supporting dataset; Set 3 of 5]
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：0；类型：dataset
- 作者：Tianheng Zhu, Yiheng Feng, Yumeng Bai
- 来源：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/94347
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：The air-Ground-Infrastructure Cooperative Perception Dataset (AGI-Coop) was collected at a signalized urban intersection using two instrumented vehicles, one roadside sensing unit, one hovering unmanned aerial vehicle (UAV), and one escort UAV. Each vehicle carries a roof-mounted LiDAR, exterior cameras, and a GNSS/IMU system. The roadside infrastructure integrates 32- and 64-beam LiDARs with complementary viewing angles, a video camera, and a long-range radar. Both UAVs use high-resolution cameras to record downward-facing 4K video footage. The collection contains more than 6,000 synchronized multi-agent timestamps, comprising over 400,000 3D bounding boxes, an average of 65.3 objects per f

### Air-Ground-Infrastructure Cooperative Perception Dataset [supporting dataset; Set 1 of 5]
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：0；类型：dataset
- 作者：Tianheng Zhu, Yiheng Feng, Yumeng Bai
- 来源：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/94308
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：The air-Ground-Infrastructure Cooperative Perception Dataset (AGI-Coop) was collected at a signalized urban intersection using two instrumented vehicles, one roadside sensing unit, one hovering unmanned aerial vehicle (UAV), and one escort UAV. Each vehicle carries a roof-mounted LiDAR, exterior cameras, and a GNSS/IMU system. The roadside infrastructure integrates 32- and 64-beam LiDARs with complementary viewing angles, a video camera, and a long-range radar. Both UAVs use high-resolution cameras to record downward-facing 4K video footage. The collection contains more than 6,000 synchronized multi-agent timestamps, comprising over 400,000 3D bounding boxes, an average of 65.3 objects per f

### Towards Roadside Multi-modal Fusion under Challenging Weather: A Large-scale Real-World Dataset and Robust Cooperative Perception Method
- 年份：2026；日期：2026-11-19；引用数（OpenAlex）：0；类型：data-paper
- 作者：Bowen Wang, Zhenhao Wang, Hao Liu, Wei Gong, Mingyu Wu, Lei Yang, Chen Lv, Hongcheng Huang
- 来源：Scientific Data；链接：https://doi.org/10.1038/s41597-026-08810-y
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Roadside perception sensors, e.g., LiDAR, cameras, and radar, serve as core front-end devices in Intelligent Transportation Systems (ITS), and their perception accuracy and robustness directly affect the effectiveness and reliability of downstream traffic applications. Compared with multi-modal perception systems deployed on vehicles, roadside sensing systems operate from elevated viewpoints and cover significantly larger spatial regions, thereby imposing more stringent requirements on perception precision. In particular, long-range object detection and small-scale target recognition become more challenging, while the heterogeneity across sensing modalities further complicates precise cross-

### Joint optimization of roadside monitoring sensor placement and environmental editing for cost-effective cooperative perception
- 年份：2026；日期：2026-09-16；引用数（OpenAlex）：0；类型：article
- 作者：Yang Ma, Mingyuan Li, Yubing Zheng, Shuyi Wang, Jiajia Chen, Said M. Easa
- 来源：Computer-Aided Civil and Infrastructure Engineering；链接：https://doi.org/10.1016/j.cacaie.2026.100230
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Optimizing the placement of roadside monitoring sensors (RMS) is essential for enhancing cooperative perception (CoP) in intelligent transportation systems. However, existing approaches primarily rely on increasing sensor quantity or hardware specifications to mitigate occlusions, overlooking the potential of proactively modifying the physical environment. To address this gap, we propose a synergistic optimization framework that jointly coordinates RMS deployment and strategic environmental editing within a digital-twin environment reconstructed from real-world point cloud data. By treating static obstacles as controllable variables, we formulate a budget-constrained, dual-layer optimization

### Hardware-triggered Time Synchronization of Roadside Multi-lidar, Multi-camera Measurement System for Accurate Data Alignment
- 年份：2026；日期：2026-07-17；引用数（OpenAlex）：0；类型：preprint
- 作者：Shiva Agrawal, Savankumar Bhanderi, Zhiran Yan, Gordon Elger
- 来源：arXiv；链接：https://arxiv.org/abs/2607.15889
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Accurate temporal alignment of heterogeneous sensors is necessary for reliable environment perception in roadside multi-lidar, multi-camera systems, particularly in dense urban traffic. For this purpose, an open-source, simple, modular, and configurable hardware-triggered time-synchronization circuit is presented in this work to perform temporal alignment or accurate time synchronization between a lidar and multiple cameras. In the designed circuit, a lidar synchronization pulse is used as a reference input, and independently programmable, time-delayed trigger pulses are generated for each camera, allowing flexible adaptation to varying sensor setups and mounting geometries. A series of expe

### A Vehicle Target Tracking Method for Roadside Millimeter-Wave Radar
- 年份：2026；日期：2026-06-08；引用数（OpenAlex）：0；类型：article
- 作者：Hongcai Chen, Yu Cheng, Yaheng Ren, Yaoxing Kang
- 来源：ICST Transactions on Scalable Information Systems；链接：https://doi.org/10.4108/eetsis.13388
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：INTRODUCTION: Roadside perception systems in intelligent transportation have stringent requirements for all-weather, high-precision, and real-time vehicle target tracking. However, there are inherent technical bottlenecks in such systems, including sparse millimeter-wave radar point clouds, severe noise interference, and the poor adaptability of traditional algorithms to distance-dependent density variations. OBJECTIVES: This study aims to propose a robust vehicle target tracking method based on roadside millimeter-wave radar to address the aforementioned technical bottlenecks and meet the stringent requirements of roadside perception systems for vehicle target tracking. METHODS: The researc

### Multi-Observer Vehicle Localization Case Study with Roadside Radar and Connected Vehicle Sensing
- 年份：2026；日期：2026-08-17；引用数（OpenAlex）：0；类型：preprint
- 作者：Aleksi Pippuri, Nilusha Jayawickrama, Risto Ojala
- 来源：arXiv；链接：https://arxiv.org/abs/2608.16966
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：In modern intelligent transportation systems, it is essential to accurately estimate vehicle positions, especially in mixed traffic conditions where both connected and conventional vehicles coexist. Roadside infrastructure and connected vehicles can provide complementary observations of the same traffic scene, but real-world evidence on decision-level fusion between these sources remains limited. This paper proposes a multi-observer vehicle localization framework that fuses compact object-level detections from a static roadside radar and a dynamic LiDAR-equipped connected vehicle. We evaluate the framework with real-world data collected at an urban intersection in Helsinki, Finland, with a s

### Correction: A Vehicle Target Tracking Method for Roadside Millimeter-Wave Radar
- 年份：2026；日期：2026-07-01；引用数（OpenAlex）：0；类型：erratum
- 作者：
- 来源：ICST Transactions on Scalable Information Systems；链接：https://doi.org/10.4108/eetsis.13848
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Correction to: Hongcai Chen et al. (2026) A Vehicle Target Tracking Method for Roadside Millimeter-Wave Radar. https://doi.org/10.4108/eetsis.13388Due to typesetting errors, some of the formulas in sections 2.2.2 and 2.3.1 of this article did not display correctly. These errors were corrected and the original article has been updated.

### Spatial Geometry Analysis of Roadside LiDAR for Improved Vehicle Clustering Accuracy
- 年份：2026；日期：2026-06-26；引用数（OpenAlex）：0；类型：article
- 作者：Carolina Fontalvo, Qiyang Luo, Martin Lucero, Keshav Jimee, Rupak Khadka, Mohammad Soltanirad, Tamer Bataineh, Hongchao Liu
- 来源：Sensors；链接：https://doi.org/10.3390/s26134068
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Roadside LiDAR is a key sensing technology for intelligent transportation systems (ITSs) due to its high-precision spatial information and reliable monitoring of traffic environments. However, extracting traffic information from LiDAR point cloud data remains challenging because measurements are produced through angular sampling, causing the spacing between adjacent points to depend on radius and beam distribution. This study proposes a geometry-aware framework that incorporates LiDAR sampling geometry into the neighborhood criterion used to determine point-to-point association. The formulation defines neighborhood tolerance as a function of radial distance and vertical angular separation, e

### Risk-aware deployment of heterogeneous roadside sensors for vehicle-infrastructure cooperative sensing
- 年份：2026；日期：2026-10-28；引用数（OpenAlex）：0；类型：article
- 作者：志航 许, Ying Gao, Chenglin Liu, Haijun Zhou, Zhigang Xu, Xiaobo Qu
- 来源：Computer-Aided Civil and Infrastructure Engineering；链接：https://doi.org/10.1016/j.cacaie.2026.100260
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Roadside sensor deployment in cooperative vehicle-infrastructure systems must reconcile two distinct incident detection mechanisms. For a sustained complete-blockage reference incident, indirect fixed-sensor detection is represented by upstream queue-front propagation with distance-dependent delays, whereas connected vehicles (CVs) provide stochastic sensing governed by traffic demand and penetration rate. Existing models rarely integrate these mechanisms within a unified safety-oriented framework. This study develops a risk-aware framework for heterogeneous sensor deployment in hybrid sensing networks. Fixed-sensor delay is quantified by accumulating shockwave travel time, while CV delay is

### A Corridor-Scale CARLA-VISSIM Co-Simulation Framework for Multi-Intersection Urban Traffic
- 年份：2026；日期：2026-06-13；引用数（OpenAlex）：0；类型：preprint
- 作者：Sima Ashayer, Austin Haris, Mina Sartipi
- 来源：arXiv；链接：https://arxiv.org/abs/2606.15431
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：This paper presents an implemented CARLA-VISSIM co-simulation framework for an urban corridor comprising approximately fifteen connected intersections centered on Martin Luther King Jr. Boulevard in Chattanooga, Tennessee. The system integrates CARLA 0.10.0 Unreal Engine 5 with PTV VISSIM 2026 through a bidirectional, step-synchronized interface that couples VISSIM's microscopic vehicle, pedestrian, and signal-controller logic with CARLA's high-fidelity 3D rendering. A LiDAR-derived elevation model and RoadRunner-based High Definition (HD) map provide terrain-accurate road geometry deployed consistently across both simulators. The framework incorporates explicit actor ownership, mirrored lif

### OCTR2A: Real-Time RGB-to-BEV Trajectory Projection and Forecasting at Urban Intersections
- 年份：2026；日期：2026-11-18；引用数（OpenAlex）：0；类型：preprint
- 作者：Emanuele Iacobelli, Simone Teglia, Francesco Pro, Claudia Melis Tonti, Irene Amerini
- 来源：arXiv；链接：https://arxiv.org/abs/2611.24352
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Trajectory forecasting at urban intersections is often studied assuming that reliable bird's-eye-view (BEV) motion histories are available, which in practice requires costly resources such as LiDAR, aerial views, HD maps, or calibrated infrastructure. We address this upstream perception-to-forecasting problem by reconstructing and predicting agents' BEV trajectories only from paired opposite-corner RGB cameras mounted on existing urban infrastructure at variable heights at inference time. We introduce the Opposite-Corner Trajectory Reconstruction and Anticipation Architecture (OCTR2A), a modular pipeline integrating per-view detection with class refinement, geometric cross-camera matching, t

### Multi-Scale Deep Learning Frameworks for Trajectory Prediction, Scene Understanding, and Perception in Autonomous Driving
- 年份：2026；日期：2026-07-01；引用数（OpenAlex）：0；类型：dissertation
- 作者：Xingnan Zhou
- 来源：Spectrum Research Repository (Concordia University)；链接：https://spectrum.library.concordia.ca/id/eprint/997687/
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Reliable autonomous vehicle operation at urban intersections requires competence across the prediction–perception stack, yet current deep learning models underuse the structural priors that govern real-world driving. This thesis argues that incorporating structural priors at multiple scales improves the accuracy, interpretability, and robustness of autonomous driving models, through five interconnected studies. Chapter 3 introduces a Turn-Aware LSTM that encodes turning intent via cumulative heading change. On UAV footage from a signalised intersection in Châteauguay, Québec, it reduces Final Displacement Error by 15–20% for turning manoeuvres at a 3-second horizon. Chapter 4 establishes lan

### Bridging Spectral Statistics and Machine Learning for Semantic Road Network Analysis
- 年份：2026；日期：2026-04-01；引用数（OpenAlex）：0；类型：article
- 作者：Abigail Kelly, Ramchandra Rimal, Arpan Man Sainju
- 来源：Geomatics；链接：https://doi.org/10.3390/geomatics6020035
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Accurate identification of road network intersections is essential for urban planning, autonomous navigation, and traffic safety analysis. However, standard approaches relying on local geometric attributes often overlook essential topological information. This limitation is particularly problematic for intersection types that are locally similar but topologically distinct. To address this, we propose a hybrid framework that augments intrinsic node attributes with Generalized Random Dot Product Graph embeddings and neighbor-aggregated features. We utilize tree-based ensemble classifiers, specifically Random Forest and Extreme Gradient Boosting, to process this enriched feature set. Unlike sta

### UAV-Based Road Feature Database Construction for Traffic Engineering: A Three-Layer Framework, Freeway and Urban Applications, and Emerging Frontiers
- 年份：2026；日期：2026-10-25；引用数（OpenAlex）：0；类型：review
- 作者：Kan Gu, Yizhe Wang, Yang Zheng, Jie Yang
- 来源：Sensors；链接：https://doi.org/10.3390/s26216751
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Unmanned aerial vehicles (UAVs) have matured into a credible sensing layer for traffic engineering, yet the knowledge they generate remains scattered across one-off campaigns, bespoke pipelines, and scenario-specific studies. Existing surveys treat the UAV as a measurement instrument or organize the field by task, leaving unaddressed what becomes of the observations after the flight. This review takes the complementary, database-centric perspective and asks how UAV-derived observations can be consolidated into reusable road feature databases. Drawing on approximately 70 studies published between 2017 and 2026, it makes five contributions: (1) a sensing-oriented appraisal of the aerial percep

### Road Infrastructure Perception for Autonomous Driving: Taxonomy, Representations, Tasks, and Challenges
- 年份：2026；日期：2026-10-24；引用数（OpenAlex）：0；类型：preprint
- 作者：Guoyang Zhao, Weiqing Qi, Kai Zhang, Zhihai Bi, Tianshuai Hu, Zeying Gong, Dezong Zhao, Jun Ma
- 来源：arXiv；链接：https://arxiv.org/abs/2610.33758
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Road infrastructure perception is a fundamental component of autonomous driving, as it recovers the structured road elements that define roadway geometry, delimit operational space, and encode traffic regulations. Although individual tasks such as lane detection, drivable-space estimation, traffic-sign recognition, and online map construction have been extensively studied, the field remains fragmented across task definitions, sensing assumptions, output representations, datasets, and evaluation protocols. This survey provides a function-oriented synthesis of road infrastructure perception. We first clarify its scope and organize existing studies into three complementary categories: geometric

### GIS and landmark-aided autonomous vehicle localization for navigation continuity in urban corridors
- 年份：2026；日期：2026-10-05；引用数（OpenAlex）：0；类型：article
- 作者：Sagar Dasgupta, Muhammad Sami Irfan, Mizanur Rahman, Jordan D. Larson
- 来源：Scientific Reports；链接：https://doi.org/10.1038/s41598-026-70368-x
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Reliable localization is essential for autonomous vehicle navigation in urban corridors where Global Navigation Satellite System (GNSS) positioning can become unavailable or unreliable. This study presents a Geographic Information System (GIS) and landmark-aided route-constrained localization framework. The framework tracks vehicle progress along a known route using the incremental distance traveled between successive time steps. Sparse landmarks are used to correct accumulated errors in route progress. Two methods are evaluated for estimating incremental distance: a Long Short-Term Memory (LSTM) model and a Kalman Filter (KF). The KF achieved an incremental-distance mean absolute error of 0

### Ozone: A Unified Platform for Transportation Research
- 年份：2026；日期：2026-04-13；引用数（OpenAlex）：0；类型：preprint
- 作者：Ou Zheng, Ruyi Feng, Yufeng Yang, Shengxuan Ding, Lishengsa Yue, Ye Li, Baichuan Mo, Yunhan Zheng
- 来源：arXiv；链接：https://arxiv.org/abs/2604.10959
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Transportation research increasingly depends on heterogeneous data from roadside cameras, UAV imagery, LiDAR, and in-vehicle sensors. Differences in data representations, model interfaces, and evaluation protocols complicate cross-dataset benchmarking and reproducibility. We present Ozone, a unified transportation research platform organized around Hardware, Data, Model, and Evaluation layers, with a Prototype layer supporting deployment-oriented applications. Its data layer links vehicle trajectories, traffic conflicts, reconstructed crashes, and digital-twin maps through a shared trajectory schema. The source inventory spans 19 trajectory datasets recorded at 59 sites in eight countries, w

### Identification of the Optimal Approach to Maintain Complete Statewide Sidewalk Data
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：0；类型：article
- 作者：Anat Caspi, Kunal Mehta, Tanisha Sepulveda
- 来源：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/93747
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：This report synthesizes insights from eighteen WSDOT staff interviews to identify the roles, workflows, and steps needed to maintain a complete, reliable statewide sidewalk dataset that supports daily project delivery. Interviews pointed to recurring breakdowns in governance, approval, and update processes, especially closeout updates, provenance documentation, and unclear data ownership, alongside practical constraints in collection, validation, and integration. The outcome of the project is a recommendation for a pilot implementation providing the path forward for high-quality, up-to-date sidewalk data usable by all WSDOT staff and the public. WSDOT would benefit from this new data primari

### Accident-aware traffic management in v2x networks: dynamic route optimization using search algorithms
- 年份：2026；日期：2026-06-01；引用数（OpenAlex）：0；类型：article
- 作者：Hossam M. Zohir, Islam M. Ismael, Eman M. El-Gendy, Mahmoud M. Saafan
- 来源：Cluster Computing；链接：https://doi.org/10.1007/s10586-026-06057-1
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Imagine a bustling city where a single accident brings traffic to a standstill, causing delays, frustration, and increased emissions. Traffic accidents remain a major source of congestion and inefficiency in urban road networks, and traditional traffic management systems often lack the responsiveness to handle sudden disruptions in real time. This paper presents an accident-aware dynamic routing framework for vehicular networks using Vehicle-to-Everything (V2X) communication and classical graph-search algorithms. The study systematically evaluates Depth-First Search (DFS), Breadth-First Search (BFS), and A* algorithms under dynamic accident scenarios within a V2X-enabled environment. To enha

### Optimization of Traffic Signal Timing Using Sequential Least Squares Programming Under Mixed Traffic Conditions
- 年份：2026；日期：2026-05-01；引用数（OpenAlex）：0；类型：article
- 作者：Prashant Kumar
- 来源：International Journal of Engineering Development and Research；链接：https://doi.org/10.56975/ijedr.v14i2.307834
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Traffic congestion at urban intersections has become a major transportation challenge due to increasing vehicle population and heterogeneous traffic conditions. Inefficient allocation of green signal timings often results in excessive vehicle delay, queue formation, fuel consumption, and environmental pollution. This study presents a nonlinear optimization model for determining optimal traffic signal timings at a multi-phase urban intersection under mixed traffic conditions. Traffic volume data collected from the study intersection were converted into Passenger Car Units (PCU/hr) to account for heterogeneous traffic characteristics commonly observed on Indian roads. The optimization model wa

### Optimizing Traffic Signal Timings Using Real Time Data Analytics
- 年份：2026；日期：2026-02-18；引用数（OpenAlex）：0；类型：dissertation
- 作者：Hamad Abdullah Binsultan
- 来源：RIT Scholar Works (Rochester Institute of Technology)；链接：https://repository.rit.edu/theses/12516
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：City traffic jams have become a major challenge for contemporary cities, causing delays, increased fuel consumption, and other environmental impacts. Conventional traffic signal controlling systems usually depend on fixed or preset signal plans that are incompetent to adjust themselves with changing traffic conditions. Traffic signal timings are optimized across the intersection health of the system by processing real-time data analytics. Through real-time data analytics, traffic flow efficiency is improved while waiting time at signalized intersections is reduced. Using traffic real-time data like vehicle counts, vehicle types, time of day and day of the week to see howtraffic behaves under

### Innovative Method for Vehicle Queue Estimation at Traffic Signals Using Roadside Sensors
- 年份：2026；日期：2026-05-31；引用数（OpenAlex）：0；类型：article
- 作者：Sheela Rani C M
- 来源：International Journal for Research in Applied Science and Engineering Technology；链接：https://doi.org/10.22214/ijraset.2026.82514
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Rapidly escalating urban traffic congestion demands intelligent, sensor-driven approaches to traffic signal management. Conventional fixed-timer traffic signals allocate uniform phase durations irrespective of prevailing vehicle density, generating unnecessarily prolonged queues, excessive fuel consumption, and heightened greenhouse-gas emissions. This paper presents a structured survey of ten contemporary research works spanning 2019 to 2026 that address vehicle queue estimation and adaptive signal control at urban intersections through roadside sensing, computer vision, and artificial intelligence. The surveyed studies encompass YOLO-based deep learning detection frameworks, fuzzy logic in

### OverFlowLight: Real-Time Gridlock Prevention and Traffic Signal Optimization for Urban Intersections
- 年份：2026；日期：2026-05-24；引用数（OpenAlex）：0；类型：preprint
- 作者：Mingyuan Li, Boyang Huang, Tianqi Jiang, Chenpu Li, Chunyu Liu, Yang Li, R K Li, Qile Wu
- 来源：arXiv；链接：https://arxiv.org/abs/2606.27381
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Queue overflow, a severe consequence of urban traffic congestion, occurs when vehicle queues exceed intersection capacity, obstructing upstream traffic and triggering cascading gridlocks. Prevailing traffic signal control (TSC) algorithms, primarily optimized for throughput, often fail to address overflow during peak hours, exacerbating congestion and creating safety hazards. We propose OverFlowLight, a real-time framework designed to preemptively resolve overflow and enhance overall TSC performance. It first introduces a mechanism to accurately detect overflow in real-time by leveraging multi-modal sensing from cameras and radars. Upon detection, it dynamically generates and inserts dedicat

### A Deployable Dual-Mode Vision Framework for Adaptive Intersection Control and Traffic Analytics
- 年份：2026；日期：2026-09-01；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Mustafa Fatih Şen, Halûk Gümüşkaya, Sertaç Akalın
- 来源：International Artificial Intelligence and Data Processing Symposium (IDAP)；链接：https://doi.org/10.1109/idap71869.2026.11727898
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Urban intersections require adaptive sensing without the installation and maintenance burden of road-embedded detectors. This paper presents a deployable dual-mode vision framework that combines VD-RT for edge-based traffic-demand sensing with VD-OffLine for post-event analytics. The framework supplies presence and demand inputs to existing traffic-signal controllers but does not optimize signal timing. IP-camera streams are processed using SSD Inception v2, Faster R-CNN Inception v2, and CenterNet ResNet-50 FPN detectors, followed by Kalman-filter tracking, virtual-loop activation, queue estimation, trajectory extraction, and origin–destination analysis. Across successive system generations

### Traffic Signal Intelligent Control and System Optimization—Intelligent Traﬀic Signal Design Based on Machine Learning and Signal Sensors
- 年份：2026；日期：2026-03-30；引用数（OpenAlex）：0；类型：article
- 作者：Mingrui Yang
- 来源：Applied and Computational Engineering；链接：https://doi.org/10.54254/2755-2721/2026.as32421
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Fixed-time and conventional actuated sig- nal control often perform poorly under unbalanced de- mand, leading to long queues, wasted green time, and spillback risk. This paper proposes an intelligent traﬀic-signal control framework that adapts phase selection and green splits using multi-source intersection data. The system combines signal sensors with vision-based perception (YOLOv11n) to estimate traﬀic states for vehicles and pedestrians, and can incorporate GPS data from connected terminals to improve observability under occlu- sion. All measurements are transmitted through a wireless network and fused for real-time decision making. A state- aware controller ranks phase priorities and co

### REAL TIME TRAFFIC SIGNAL OPTIMIZATION USING ARTIFICIAL INTELLIGENCE
- 年份：2026；日期：2026-04-01；引用数（OpenAlex）：0；类型：article
- 作者：Nithya.R Nithya.R
- 来源：INTERANTIONAL JOURNAL OF SCIENTIFIC RESEARCH IN ENGINEERING AND MANAGEMENT；链接：https://doi.org/10.55041/ijsrem.racces064
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Traffic congestion is a major problem in urban areas due to the increasing number of vehicles and inefficient traffic signal management. This project proposes a Real Time Traffic Signal Optimization system using Artificial Intelligence (AI) to improve traffic flow at road intersections. The system uses video input from traffic cameras to monitor vehicle density in different lanes. Using Convolutional Neural Networks (CNN) and deep learning techniques, the system analyzes real-time traffic conditions and dynamically adjusts signal timing based on the number of vehicles present in each direction. This adaptive approach helps reduce waiting time, minimize traffic congestion, and improve overall

### AN INTELLIGENT TRAFFIC SIGNAL OPTIMIZATION SYSTEM USING ARTIFICIAL INTELLIGENCE
- 年份：2026；日期：2026-07-17；引用数（OpenAlex）：0；类型：article
- 作者：G Sampath1 , Dr. N Rajesh Kumar2 , Mr. G Praveen3, N. SARATH KUMAR3, G Praveen3
- 来源：International Journal of Engineering Research and Science & Technology；链接：https://ijerst.org/index.php/ijerst/article/view/4039
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Traffic congestion is a significant challenge in modern urban areas due to rapid population growth, increasing vehicle ownership, and the limitations of conventional fixed-time traffic signal systems. Traditional traffic lights operate using predefined timing schedules without considering real-time traffic conditions, resulting in excessive vehicle waiting times, fuel wastage, increased air pollution, and reduced transportation efficiency. This paper presents an Intelligent Traffic Signal Optimization System that utilizes Artificial Intelligence (AI), computer vision, and image processing techniques to manage traffic dynamically. The proposed system employs surveillance cameras to capture re

### Analysis of Traffic Congestion at a Local Intersection Using Simple Traffic Counts
- 年份：2026；日期：2026-02-28；引用数（OpenAlex）：0；类型：article
- 作者：Chintan Bagadiya
- 来源：Innovative International Multidisciplinary Journal of Applied Technology (2995-486X)；链接：https://doi.org/10.51699/p90m4j76
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Traffic congestion is a significant issue in urban environments, particularly at intersections where multiple traffic streams converge. Congestion leads to increased travel time, fuel consumption, environmental pollution, and reduced road safety. This research analyses traffic congestion at a local intersection using simple traffic counting techniques to evaluate traffic flow patterns and identify congestion levels. The study employs manual traffic counting, peak-hour analysis, and traffic volume classification to assess congestion conditions. Data were collected during morning and evening peak hours at a selected urban intersection. The analysis includes traffic volume estimation, vehicle c

### Yolov8-Based Vehicle Detection and Traffic Density Estimation for Adaptive Traffic Signal Applications
- 年份：2026；日期：2026-09-07；引用数（OpenAlex）：0；类型：article
- 作者：Muhammad Fakhrulradzi Razali, Ahmad Kamalrulzaman Othman, Azlan Abdul Aziz, Yusnita Sokman
- 来源：International Journal of Research and Innovation in Applied Science；链接：https://doi.org/10.51584/ijrias.2026.11080078
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Fixed-time traffic signals cannot respond to short-term changes in vehicle demand and may allocate green time inefficiently at urban intersections. This study developed and evaluated a YOLOv8-based vehicle-detection and traffic-density estimation prototype for adaptive signal applications. Two public traffic-intersection datasets supplied 3,300 images, of which 2,932 were retained after quality screening. Images were resized to 640 × 640 pixels, annotated with vehicle bounding boxes, and augmented through ±25% brightness and saturation adjustments. YOLOv8 was trained for 50 epochs using 70:30, 80:20, and 90:10 training-testing splits and was compared with Faster R-CNN under the 70:30 configu

### A Smart Traffic Management System Powered by Artificial Intelligence Designed to Optimize Traffic Light Timings in Real-Time for Congested Areas.
- 年份：2026；日期：2026-04-04；引用数（OpenAlex）：0；类型：article
- 作者：Ajay Kumar K, Aswin S, Christo Sham K, L. Mary Gladence
- 来源：INTERANTIONAL JOURNAL OF SCIENTIFIC RESEARCH IN ENGINEERING AND MANAGEMENT；链接：https://doi.org/10.55041/ijsrem59157
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：The proposed development plan is for an AI-assisted smart traffic control system. This system would employ live camera images from traffic surveillance cameras installed in cities to monitor, assess, and optimize traffic flow at the city's traffic junctions. OpenCV technology would be employed in this project to constantly assess live video taken from traffic cameras installed at cities to detect cars, ascertain the level of congestion, observe patterns of traffic, and gauge traffic jams across every traffic intersection in real time. The system utilizes smart image analysis and machine learning algorithms to evaluate traffic flow from all directions and then optimizes traffic signal timings

### Traffic signal control for connected intersections using shared traffic information to minimize network-wide fuel consumption
- 年份：2026；日期：2026-08-28；引用数（OpenAlex）：0；类型：article
- 作者：Minjung Kim, Hwan‐Sik Yoon
- 来源：Sustainable Cities and Society Advances；链接：https://doi.org/10.1016/j.scsadv.2026.100099
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Improving the energy efficiency of traffic networks is important for sustainable mobility. In urban settings, a significant amount of energy is lost due to stop-and-go operations at signalized intersections. To improve traffic flow and reduce vehicle stops, extensive research has been conducted using mathematical models, simplified network models, and real-world traffic networks. Among these approaches, traffic signal optimization based on real-world networks combined with advanced sensing systems has gained attention as a practical solution for urban implementation. In this study, a new traffic signal control method is proposed to minimize network-wide fuel consumption in a connected inters

### Adaptive Traffic Signal Control for Enhanced Safety and Efficiency at Road Intersections near Railway
- 年份：2026；日期：2026-07-03；引用数（OpenAlex）：0；类型：article
- 作者：Aleš Janota, Dávid Macko, Vojtech Šimák, Mohamed Saffaa Hassan, Z. Łukasik
- 来源：Communications - Scientific letters of the University of Zilina；链接：https://doi.org/10.26552/com.c.2026.040
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：In this study is proposed and evaluated an adaptive traffic signal control system designed to synchronize the road and railway signaling, minimize collision risks, and improve traffic flow. Results show that adaptive control reduced average queue length for over 46%, cut vehicle delay for 34%, lowered stop frequency for 74%, and decreased CO2 emissions for nearly 46% compared to static control. Further analysis examined the effect of varying the distance between intersections and railway crossings, revealing significant safety and efficiency gains when the separation exceeded 80 m. The findings demonstrate that intelligent, sensor driven traffic management can substantially enhance both safe

### Real-time digital twins and datasets for intelligent traffic systems
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：0；类型：book-chapter
- 作者：Alois C. Knoll, Mingyu Liu, Xingcheng Zhou, Christian Creß, Walter M. X. Zimmer
- 来源：Elsevier eBooks；链接：https://doi.org/10.1016/b978-0-443-43896-7.00005-4
- 命中检索式：traffic digital twin roadside perception world model

### Fixing the Twin, Not the Detector: Sim-to-Real Roadside LiDAR Detection from Digital-Twin Data
- 年份：2026；日期：2026-11-19；引用数（OpenAlex）：0；类型：preprint
- 作者：Kuanlin Chen, Feng-jui Kuo
- 来源：arXiv；链接：https://arxiv.org/abs/2611.26035
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Roadside LiDAR detectors are expensive to train on real labels, and digital twins promise to replace these labels, but a detector trained on a twin meets a different sensor, different objects and different annotation conventions on the real site. We describe the pipeline that placed first in the LUMPI track of the UrbanTwin Sim2Real LiDAR Challenge (IEEE BigData 2026 Cup, 0.5541 combined score) and fifth on its V2X-Real track (0.8102). Every detector is a CenterPoint model trained only on synthetic data, on a single 8 GB laptop GPU. Most of the gain came from correcting differences between the twin and the real site rather than from the detector. We align the twin's coordinates, point densit

### Digital twin for city traffic emissions using deep vision and real time monitoring
- 年份：2026；日期：2026-08-04；引用数（OpenAlex）：0；类型：article
- 作者：Tao Wang, Bukola Bakare, Joshua S. Fu, Sara Hsu, Yemisi Bolumole, Zifa Wang, Jia Xing
- 来源：npj Sustainable Mobility and Transport；链接：https://doi.org/10.1038/s44333-026-00116-1
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Urban on-road air pollution remains a pervasive threat to public health, yet its management is fundamentally constrained by a lack of spatiotemporal precision in emission inventories. Conventional inventories rely on static, registration-based proxies that fail to capture the high-frequency fluctuations of traffic-derived pollutants. Here, we present an AI-driven, high-resolution digital twin framework that reconstructs hourly, road-segment-level emissions in Atlanta’s urban core as an example by integrating deep-vision vehicle classification with real-time roadside camera networks. Our findings reveal that traditional inventories systematically underestimate localized air pollution burdens 

### Behavior-Grounded Lane Representation Learning for Multi-Task Traffic Digital Twins
- 年份：2026；日期：2026-05-03；引用数（OpenAlex）：0；类型：preprint
- 作者：Rei Tamaru, Pei Li, Bin Ran
- 来源：arXiv；链接：https://arxiv.org/abs/2605.01901
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Traffic digital twins are powerful tools for advanced traffic management, and most systems are built on static geometric representations. However, these representations fail to capture the dynamic functional semantics required for behavior-aware reasoning, such as how a lane operates under complex traffic conditions. To address this gap, we introduce GeoLaneRep, a behavior-grounded lane representation learning framework for traffic digital twins. GeoLaneRep jointly encodes static lane geometry, observed vehicle trajectories, and operational descriptors into a shared, cross-camera semantic embedding. The encoder is trained with a joint objective combining contrastive cross-camera alignment, a

### The Concept of a Digital Twin in the Arctic Environment
- 年份：2026；日期：2026-02-28；引用数（OpenAlex）：0；类型：article
- 作者：Ari Pikkarainen, Timo Sukuvaara, Kari Mäenpää, Hannu Honkanen, Pyry Myllymäki
- 来源：Electronics；链接：https://doi.org/10.3390/electronics15051001
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：A Digital Twin is a virtual environment that simulates, predicts, and optimizes the performance of its physical counterpart. Digital Twin models hold great potential in wireless networking testing and development. This paper aims to envision our concept of simulating the operation of different sensors in vehicle test-track conditions. Vehicle parameters are embedded into the edge computing entity, which uses them to generate a test configuration for the Digital Twin. This configuration is then applied in simulated sensor-output prediction, ultimately producing event data for the vehicle entity. The sensor suite—comprising radar, cameras, GPS and LiDAR—is modeled to provide the multi-modal in

### SafeDrive-DigitalTwin: Digital Twin-Based Risk Prediction and Scenario Generation with Unified World Models for Autonomous Vehicles
- 年份：2026；日期：2026-05-17；引用数（OpenAlex）：0；类型：article
- 作者：Chetan M. Tripathi, Xavier Woods, Yuanzhang Tan
- 来源：Journal of Advanced Artificial Intelligence Research；链接：https://www.jaair.org/index.php/home/article/view/115
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Ensuring the safety of autonomous vehicles operating in complex, open-ended environments remains one of the most formidable challenges in contemporary systems engineering. Physical road testing alone cannot economically or temporally cover the combinatorial space of rare and hazardous scenarios. This paper presents SafeDrive-DigitalTwin, a conceptual architecture that fuses high-fidelity digital twin infrastructure with unified world models to enable continuous risk prediction and automated safety-critical scenario generation. The digital twin serves as a live mirror of vehicle state, environmental dynamics, and infrastructure conditions, while a unified generative world model jointly captur

### Semantic Edge-Cloud Communication for Real-Time Urban Traffic Digital Twins
- 年份：2026；日期：2026-10-09；引用数（OpenAlex）：0；类型：preprint
- 作者：Murat Arda Önsü, Arman Dogru, Poonam Lohan, Burak Kantarcı, Aisha Syed
- 来源：arXiv；链接：https://arxiv.org/abs/2610.14187
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Urban traffic systems are becoming increasingly complex, demanding real-time traffic perception, proactive collision prediction, and intelligent management to improve safety and reduce congestion. Although AI-driven traffic management has shown strong promise, its success relies on diverse, high-quality data spanning critical scenarios such as collisions, near-collisions, and traffic rule violations. Digital twins offer a powerful solution by enabling synchronized virtual replicas of physical traffic environments for real-time monitoring, collision prediction, traffic-flow optimization, and diverse realistic scenario generation. However, continuously synchronizing a high-fidelity urban traff

### Visual Perception of Roadside Advertisements by Diverse Urban Mobility System
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Saptarshi Kolay, Udit Shivansh, Aman Raj, Sukalp Dabral
- 来源：AHFE international；链接：https://doi.org/10.54941/ahfe1007878
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：In the cities of today, individuals have to constantly visually perceive their surroundings in order to move, be safe, and know where they are going. Advertisements have to grab people's attention even though there are plenty of other things to look at. This research investigates the responses of people to the billboard advertisements while they are on the move with an emphasis on what appeals both to their eyes and their minds. The paper examines the influence of different modes of movement, walking, driving or taking a bus, on people's visual perception and recall of various roadside adverts. This study wants to help advertisers, planners, and designers know how speed and where an ad is ma

### Path-Aware Fusion of Infrastructure RF Sensing and Robot Perception in a Live Robotic Digital Twin
- 年份：2026；日期：2026-11-20；引用数（OpenAlex）：0；类型：preprint
- 作者：Alberto Martínez Méndez, Antonio de la Oliva, Carlos J. Bernardos
- 来源：arXiv；链接：https://arxiv.org/abs/2611.27497
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Mobile robots in industrial workspaces must react to people that their onboard sensors cannot yet observe. Communication infrastructure can fill part of this gap by acting as a sensor, but its observations differ from camera and LiDAR evidence in meaning, spatial support, and rate. We present a live robotic Digital Twin (DT) that integrates heterogeneous sensing branches, a commodity 60-GHz link, joint Wi-Fi/5G sensing, a fixed camera, and robot-borne LiDAR, as spatially grounded observations with explicit freshness, and that uses the robot's live pose and heading to decide whether evidence lies on the path the robot is about to sweep. We show that a 60-GHz link carrying near-gigabit traffic

### Application of Digital Twins for Testing Connectivity, Automation, and Cooperation Applications
- 年份：2026；日期：2026-01-01；引用数（OpenAlex）：0；类型：article
- 作者：Mohammed Hadi, Chonlachart Jeenprasom
- 来源：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/93025
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：This study investigated the use of co-simulation for evaluating cooperative driving automation (CDA) applications within a work zone environment. The examined use case focused on the merging maneuvers of a single CDA-equipped vehicle into either a CDA platoon or a traffic stream consisting of human-driven vehicles near a work zone with a one-lane blockage. The findings demonstrate that co-simulation can serve as an effective component of automated vehicle and CDA testing, particularly in complex and challenging environments such as work zones. The study further demonstrated that cooperative lane-changing behavior near work zones can be systematically assessed within a controlled simulation e

### Digital-Twin Losses for Lane-Compliant Trajectory Prediction at Urban Intersections
- 年份：2026；日期：2026-03-04；引用数（OpenAlex）：0；类型：preprint
- 作者：Kuo-Yi Chao, Erik Leo Haß, Melina Gegg, Jiajie Zhang, Ralph H. Rasshofer, Alois Knoll
- 来源：arXiv；链接：http://arxiv.org/abs/2603.05546
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Accurate and safety-conscious trajectory prediction is a key technology for intelligent transportation systems, especially in V2X-enabled urban environments with complex multi-agent interactions. In this paper, we created a digital twin-driven V2X trajectory prediction pipeline that jointly leverages cooperative perception from vehicles and infrastructure to forecast multi-agent motion at signalized intersections. The proposed model combines a Bi-LSTM-based generator with a structured training objective consisting of a standard mean squared error (MSE) loss and a novel twin loss. The twin loss encodes infrastructure constraints, collision avoidance, diversity across predicted modes, and rule

### Digital twin for IoT-based smart city applications: modelling, communication and analysis perspectives
- 年份：2026；日期：2026-10-19；引用数（OpenAlex）：0；类型：dissertation
- 作者：Kübra Duran
- 来源：Edinburgh Napier Research Repository (Edinburgh Napier University)；链接：https://napier-repository.worktribe.com/5286220/1/Digital%20twin%20for%20IoT-based%20smart%20city%20applications%3A%20modelling%2C%20communication%20and%20analysis%20perspectives
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Digital Twins are emerging as key enablers for real-time monitoring, predictive analytics, and data-driven decision-making in Internet of Things (IoT)-enabled smart cities. However, integrating digital twins into IoT environments is challenging due to device heterogeneity, energy limitations, and the lack of proper modelling techniques to represent complex interactions between sensors and services. At this point, traditional approaches struggle to capture interdependencies among the sensors, services, and other peripheral devices and fail to provide insights as network conditions change. This further leads to degraded Quality of Service (QoS), reduced device lifetime, and delayed responses i

### LO-World: Unified BEV Latent Modeling for Joint 4D Occupancy and LiDAR Forecasting
- 年份：2026；日期：2026-11-09；引用数（OpenAlex）：0；类型：preprint
- 作者：Zhimin Liao, Ping Wei, Kai Mao, Shuaijia Chen
- 来源：arXiv；链接：https://arxiv.org/abs/2611.11912
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：LiDAR point clouds and 3D semantic occupancy represent two distinct modalities capturing fine-grained metric geometry and dense volumetric semantics, respectively, holding natural potential for mutual complementarity. However, existing world models typically forecast these modalities independently or cascade them heuristically, missing the opportunity for reciprocal cross-modal regularization. To address this, we propose \textbf{LO-World}, a unified 4D world model that forecasts both modalities within a shared BEV latent space. This single-stream formulation enables dense semantics and metric geometry to mutually reinforce each other, while eliminating multi-pipeline redundancy. Specifically

### Reliability-Aware BEV Fusion for Lightweight Autonomous Driving Perception
- 年份：2026；日期：2026-08-14；引用数（OpenAlex）：0；类型：preprint
- 作者：Thị Lan Nguyễnv
- 来源：None；链接：https://doi.org/10.33774/coe-2026-9h1q7
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Multi-sensor perception is central to autonomous driving because cameras, LiDAR, and radar fail in different ways. Recent bird's-eye-view (BEV) fusion models have improved 3D detection and semantic scene understanding by projecting heterogeneous observations into a shared spatial representation, but many fusion pipelines still treat each modality as uniformly reliable within a frame. This paper proposes a lightweight reliability-aware BEV fusion module that estimates per-modality and per-region confidence before feature aggregation. The module can be attached to existing BEV perception backbones and is designed to down-weight degraded camera, LiDAR, or radar evidence without requiring a new 

### DiffusionDrive: Truncated Diffusion Model for End-to-End Autonomous Driving
- 年份：2025；日期：2025-06-10；引用数（OpenAlex）：655；类型：conference-paper
- 作者：Bencheng Liao, Shaoyu Chen, Haoran Yin, Bo Jiang, Cheng Wang, Sixu Yan, Xinbang Zhang, Xiangyu Li
- 来源：IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings；链接：https://doi.org/10.1109/cvpr52734.2025.01124
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Recently, the diffusion model has emerged as a powerful generative technique for robotic policy learning, capable of modeling multi-mode action distributions. Leveraging its capability for end-to-end autonomous driving is a promising direction. However, the numerous denoising steps in the robotic diffusion policy and the more dynamic, open-world nature of traffic scenes pose substantial challenges for generating diverse driving actions at a real-time speed. To address these challenges, we propose a novel truncated diffusion policy that incorporates prior multi-mode anchors and truncates the diffusion schedule, enabling the model to learn denoising from anchored Gaussian distribution to the m

### End-to-End Driving with Online Trajectory Evaluation via BEV World Model
- 年份：2025；日期：2025-10-19；引用数（OpenAlex）：239；类型：conference-paper
- 作者：Yingyan Li, Yue Wang, Yang Liu, Jiawei He, Lue Fan, Zhaoxiang Zhang
- 来源：IEEE/CVF International Conference on Computer Vision (ICCV)；链接：https://doi.org/10.1109/iccv51701.2025.02519
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：End-to-end autonomous driving has achieved remarkable progress by integrating perception, prediction, and planning into a fully differentiable framework. Yet, to fully realize its potential, an effective online trajectory evaluation is indispensable to ensure safety. By forecasting the future outcomes of a given trajectory, trajectory evaluation becomes much more effective. This goal can be achieved by employing a world model to capture environmental dynamics and predict future states. Therefore, we propose an end-to-end driving framework WoTE, which leverages a BEV World model to predict future BEV states for Trajectory Evaluation. The proposed BEV world model is latency-efficient compared 

### Enhancing End-to-End Autonomous Driving with Latent World Model
- 年份：2025；日期：2025-05-01；引用数（OpenAlex）：235；类型：conference-paper
- 作者：Yingyan Li, Lue Fan, Jiawei He, Wang, Yuqi, Yuntao Chen, Zhaoxiang Zhang, T.N. Tan
- 来源：International Conference on Learning Representations；链接：https://proceedings.iclr.cc/paper_files/paper/2025/hash/6aa4967920e495e90aeeaa3acf18d019-Abstract-Conference.html
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：In autonomous driving, end-to-end planners directly utilize raw sensor data, enabling them to extract richer scene features and reduce information loss compared to traditional planners. This raises a crucial research question: how can we develop better scene feature representations to fully leverage sensor data in end-to-end driving? Self-supervised learning methods show great success in learning rich feature representations in NLP and computer vision. Inspired by this, we propose a novel self-supervised learning approach using the LAtent World model (LAW) for end-to-end driving. LAW predicts future scene features based on current features and ego trajectories. This self-supervised task can 

### Vehicle-to-Everything Cooperative Perception for Autonomous Driving
- 年份：2025；日期：2025-05-01；引用数（OpenAlex）：218；类型：article
- 作者：Tao Huang, Jianan Liu, Xi Zhou, Dinh C. Nguyen, Mostafa Rahimi Azghadi, Yuxuan Xia, Qing‐Long Han, Sumei Sun
- 来源：Proceedings of the IEEE；链接：https://doi.org/10.1109/jproc.2025.3600903
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Achieving fully autonomous driving with enhanced safety and efficiency relies on vehicle-to-everything (V2X) cooperative perception (CP), which enables vehicles to share perception data, thereby enhancing situational awareness and overcoming the limitations of the sensing ability of individual vehicles. V2X CP plays a crucial role in extending the perception range, increasing detection accuracy, and supporting more robust decision-making and control in complex environments. This article provides a comprehensive survey of recent developments in V2X CP, introducing mathematical models that characterize the perception process under different collaboration strategies. Key techniques for enabling

### LLMLight: Large Language Models as Traffic Signal Control Agents
- 年份：2025；日期：2025-07-20；引用数（OpenAlex）：204；类型：conference-paper
- 作者：Siqi Lai, Xu Zhao, Weijia Zhang, Hao Liu, Hui Xiong
- 来源：ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD)；链接：https://doi.org/10.1145/3690624.3709379
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Traffic Signal Control (TSC) is a crucial component in urban traffic management, aiming to optimize road network efficiency and reduce congestion. Traditional TSC methods, primarily based on transportation engineering and reinforcement learning (RL), often struggle with generalization abilities across varied traffic scenarios and lack interpretability. This paper presents LLMLight, a novel framework employing Large Language Models (LLMs) as decision-making agents for TSC. Specifically, the framework begins by instructing the LLM with a knowledgeable prompt detailing real-time traffic conditions. Leveraging the advanced generalization capabilities of LLMs, LLMLight engages a reasoning and dec

### Driving in the Occupancy World: Vision-Centric 4D Occupancy Forecasting and Planning via World Models for Autonomous Driving
- 年份：2025；日期：2025-04-11；引用数（OpenAlex）：114；类型：conference-paper
- 作者：Yang Yu, Jianbiao Mei, Yukai Ma, Siliang Du, Wenqing Chen, Yijie Qian, Yuxiang Feng, Yong Liu
- 来源：Proceedings of the AAAI Conference on Artificial Intelligence；链接：https://doi.org/10.1609/aaai.v39i9.33010
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：World models envision potential future states based on various ego actions. They embed extensive knowledge about the driving environment, facilitating safe and scalable autonomous driving. Most existing methods primarily focus on either data generation or the pretraining paradigms of world models. Unlike the aforementioned prior works, we propose Drive-OccWorld, which adapts a vision-centric 4D forecasting world model to end-to-end planning for autonomous driving. Specifically, we first introduce a semantic and motion-conditional normalization in the memory module, which accumulates semantic and dynamic information from historical BEV embeddings. These BEV features are then conveyed to the w

### Exploring the Unseen: A Survey of Multi-Sensor Fusion and the Role of Explainable AI (XAI) in Autonomous Vehicles
- 年份：2025；日期：2025-01-31；引用数（OpenAlex）：113；类型：review
- 作者：De Jong Yeong, Krishna Panduru, Joseph Walsh
- 来源：Sensors；链接：https://doi.org/10.3390/s25030856
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Autonomous vehicles (AVs) rely heavily on multi-sensor fusion to perceive their environment and make critical, real-time decisions by integrating data from various sensors such as radar, cameras, Lidar, and GPS. However, the complexity of these systems often leads to a lack of transparency, posing challenges in terms of safety, accountability, and public trust. This review investigates the intersection of multi-sensor fusion and explainable artificial intelligence (XAI), aiming to address the challenges of implementing accurate and interpretable AV systems. We systematically review cutting-edge multi-sensor fusion techniques, along with various explainability approaches, in the context of AV

### A Survey of World Models for Autonomous Driving
- 年份：2025；日期：2025-01-20；引用数（OpenAlex）：107；类型：preprint
- 作者：Feng, Tuo, Wenguan Wang, Yi Yang
- 来源：arXiv；链接：http://arxiv.org/abs/2501.11260
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Recent breakthroughs in autonomous driving have been propelled by advances in robust world modeling, fundamentally transforming how vehicles interpret dynamic scenes and execute safe decision-making. World models have emerged as a linchpin technology, offering high-fidelity representations of the driving environment that integrate multi-sensor data, semantic cues, and temporal dynamics. This paper systematically reviews recent advances in world models for autonomous driving, proposing a three-tiered taxonomy: (i) Generation of Future Physical World, covering Image-, BEV-, OG-, and PC-based generation methods that enhance scene evolution modeling through diffusion models and 4D occupancy fore

### GaussianWorld: Gaussian World Model for Streaming 3D Occupancy Prediction
- 年份：2025；日期：2025-06-10；引用数（OpenAlex）：107；类型：conference-paper
- 作者：Sicheng Zuo, Wenzhao Zheng, Yuanhui Huang, Jie Na Zhou, Jiwen Lu
- 来源：IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings；链接：https://doi.org/10.1109/cvpr52734.2025.00635
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：3D occupancy prediction is important for autonomous driving due to its comprehensive perception of the surroundings. To incorporate sequential inputs, most existing methods fuse representations from previous frames to infer the current 3D occupancy. However, they fail to consider the continuity of driving scenarios and ignore the strong prior provided by the evolution of 3D scenes (e.g., only dynamic objects move). In this paper, we propose a world-model-based framework to exploit the scene evolution for perception. We reformulate 3D occupancy prediction as a 4D occupancy forecasting problem conditioned on the current sensor input. We decompose the scene evolution into three factors: 1) ego 

### BEVHeight++: Toward Robust Visual Centric 3D Object Detection
- 年份：2025；日期：2025-03-11；引用数（OpenAlex）：101；类型：article
- 作者：Lei Yang, Tao Tang, Jun Li, Kun Yuan, Kai Fa Wu, Peng Chen, Li Wang, Yi Huang
- 来源：IEEE Transactions on Pattern Analysis and Machine Intelligence；链接：https://doi.org/10.1109/tpami.2025.3549711
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：While most recent autonomous driving system focuses on developing perception methods on ego-vehicle sensors, people tend to overlook an alternative approach to leverage intelligent roadside cameras to extend the perception ability beyond the visual range. We discover that the state-of-the-art vision-centric detection methods perform poorly on roadside cameras. This is because these methods mainly focus on recovering the depth regarding the camera center, where the depth difference between the car and the ground quickly shrinks while the distance increases. In this paper, we propose a simple yet effective approach, dubbed BEVHeight++, to address this issue. In essence, we regress the height t

### HERMES: A Unified Self-Driving World Model for Simultaneous 3D Scene Understanding and Generation
- 年份：2025；日期：2025-10-19；引用数（OpenAlex）：96；类型：conference-paper
- 作者：Xin Xiang Zhou, Dingkang Liang, Sifan Tu, Xiwu Chen, Yikang Ding, Dingyuan Zhang, Feiyang Tan, Hengshuang Zhao
- 来源：IEEE/CVF International Conference on Computer Vision (ICCV)；链接：https://doi.org/10.1109/iccv51701.2025.02582
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Driving World Models (DWMs) have become essential for autonomous driving by enabling future scene prediction. However, existing DWMs are limited to scene generation and fail to incorporate scene understanding, which involves interpreting and reasoning about the driving environment. In this paper, we present a unified Driving World Model named HERMES. We seamlessly integrate 3D scene understanding and future scene evolution (generation) through a unified framework in driving scenarios. Specifically, HERMES leverages a Bird's-Eye View (BEV) representation to consolidate multi-view spatial information while preserving geometric relationships and interactions. We also introduce world queries, wh

### Radar and Camera Fusion for Object Detection and Tracking: A Comprehensive Survey
- 年份：2025；日期：2025-08-18；引用数（OpenAlex）：93；类型：article
- 作者：Kun Shi, Shibo He, Zhenyu Shi, Chen An-jun, Zehui Xiong, Jiming Chen, Jun Luo
- 来源：IEEE Communications Surveys & Tutorials；链接：https://doi.org/10.1109/comst.2025.3599596
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Multi-modal fusion is imperative to the implementation of reliable object detection and tracking in complex environments. Exploiting the synergy of heterogeneous modal information endows perception systems the ability to achieve more comprehensive, robust, and accurate performance. As a nucleus concern in wireless-vision collaboration, radar-camera fusion has prompted prospective research directions owing to its extensive applicability, complementarity, and compatibility. Nonetheless, there still lacks a systematic survey specifically focusing on deep fusion of radar and camera for object detection and tracking. To fill this void, we embark on an endeavor to comprehensively review radar-came

### A Survey for Foundation Models in Autonomous Driving
- 年份：2025；日期：2025-09-12；引用数（OpenAlex）：89；类型：conference-paper
- 作者：Haoxiang Gao, Zhongruo Wang, Yunong Li, Kaiwen Long, Ming Yang, Yiqing Shen
- 来源：International Conference on Computer Vision and Data Mining (ICCVDM)；链接：https://doi.org/10.1109/iccvdm66874.2025.11290083
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：The advent of foundation models has revolutionized the fields of natural language processing and computer vision, paving the way for their application in autonomous driving (AD). This survey presents a comprehensive review of more than 40 research papers, demonstrating the role of foundation models in enhancing AD. Large language models contribute to planning and simulation in AD, particularly through their proficiency in reasoning, code generation and translation. In parallel, vision foundation models are increasingly adapted for critical tasks such as 3D object detection and tracking, as well as creating realistic driving scenarios for simulation and testing. Multi-modal foundation models,

### V2X-R: Cooperative LiDAR-4D Radar Fusion with Denoising Diffusion for 3D Object Detection
- 年份：2025；日期：2025-06-10；引用数（OpenAlex）：82；类型：conference-paper
- 作者：Xun Huang, Jinlong Wang, Qiming Xia, Siheng Chen, Bisheng Yang, Xin Li, Cheng Wang, Chenglu Wen
- 来源：IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings；链接：https://doi.org/10.1109/cvpr52734.2025.02551
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Current Vehicle-to-Everything (V2X) systems have significantly enhanced 3D object detection using LiDAR and camera data. However, they face performance degradation in adverse weather. Weather-robust 4D radar, with Doppler velocity and additional geometric information, offers a promising solution to this challenge. To this end, we present V2X-R, the first simulated V2X dataset incorporating LiDAR, camera, and 4D radar modalities. V2X-R contains 12,079 scenarios with 37,727 frames of LiDAR and 4D radar point clouds, 150,908 images, and 170,859 annotated 3D vehicle bounding boxes. Subsequently, we propose a novel cooperative LiDAR-4D radar fusion pipeline for 3D object detection and implement i

### V2X-Radar: A Multi-modal Dataset with 4D Radar for Cooperative Perception
- 年份：2025；日期：2025-01-01；引用数（OpenAlex）：59；类型：conference-paper
- 作者：Lei Yang, Xinyu Zhang, Jun Li, Chen Wang, Jiaqi Ma, Zhiying Song, Tong Zhao, Ziying Song
- 来源：neural information processing systems；链接：https://doi.org/10.52202/085713-3789
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Modern autonomous vehicle perception systems often struggle with occlusions and limited perception range. Previous studies have demonstrated the effectiveness of cooperative perception in extending the perception range and overcoming occlusions, thereby enhancing the safety of autonomous driving. In recent years, a series of cooperative perception datasets have emerged; however, these datasets primarily focus on cameras and LiDAR, neglecting 4D Radar, a sensor used in single-vehicle autonomous driving to provide robust perception in adverse weather conditions. In this paper, to bridge the gap created by the absence of 4D Radar datasets in cooperative perception, we present V2X-Radar, the fir

### MUVO: A Multimodal Generative World Model for Autonomous Driving with Geometric Representations
- 年份：2025；日期：2025-06-22；引用数（OpenAlex）：57；类型：conference-paper
- 作者：Daniel Bogdoll, Yitian Yang, Tim Joseph, Melih Yazgan, J. Marius Zöllner
- 来源：IEEE Intelligent Vehicles Symposium；链接：https://doi.org/10.1109/iv64158.2025.11097718
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：World models for autonomous driving have the potential to dramatically improve the reasoning capabilities of today's systems. However, most works focus on camera data, with only a few that leverage lidar data or combine both to better represent autonomous vehicle sensor setups. In addition, raw sensor predictions are less actionable than 3D occupancy predictions, but there are no works examining the effects of combining both multimodal sensor data and 3D occupancy prediction. In this work, we perform a set of experiments with a MUltimodal World Model with Geometric VOxel represen-tations (MUVO) to evaluate different sensor fusion strategies to better understand the effects on sensor data pre

### A Self-Adaptive Traffic Signal System Integrating Real-Time Vehicle Detection and License Plate Recognition for Enhanced Traffic Management
- 年份：2025；日期：2025-02-05；引用数（OpenAlex）：51；类型：article
- 作者：Manar Ashkanani, A. Alajmi, Aeshah Alhayyan, Zahraa Esmael, Mariam AlBedaiwi, Muhammad Nadeem
- 来源：Inventions；链接：https://doi.org/10.3390/inventions10010014
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Traffic management systems play a crucial role in smart cities, especially because increasing urban populations lead to higher traffic volumes on roads. This results in increased congestion at intersections, causing delays and traffic violations. This paper proposes an adaptive traffic control and optimization system that dynamically adjusts signal timings in response to real-time traffic situations and volumes by applying machine learning algorithms to images captured through video surveillance cameras. This system is also able to capture the details of vehicles violating signals, which would be helpful for enforcing traffic rules. Benefiting from advancements in computer vision techniques,

### Vision-based 3D occupancy prediction in autonomous driving: a review and outlook
- 年份：2025；日期：2025-10-16；引用数（OpenAlex）：50；类型：article
- 作者：Yanan Zhang, Jinqing Zhang, Zengran Wang, Junhao Xu, Di Huang
- 来源：Frontiers of Computer Science；链接：https://doi.org/10.1007/s11704-024-40443-5
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：In recent years, autonomous driving has garnered escalating attention for its potential to relieve drivers’ burdens and improve driving safety. Vision-based 3D occupancy prediction, which predicts the spatial occupancy status and semantics of 3D voxel grids around the autonomous vehicle from image inputs, is an emerging perception task suitable for cost-effective perception system of autonomous driving. Although numerous studies have demonstrated the greater advantages of 3D occupancy prediction over object-centric perception tasks, there is still a lack of a dedicated review focusing on this rapidly developing field. In this paper, we first introduce the background of vision-based 3D occupa

### The Role of World Models in Shaping Autonomous Driving: A Comprehensive Survey
- 年份：2025；日期：2025-02-14；引用数（OpenAlex）：46；类型：preprint
- 作者：Sifan Tu, Xin Zhou, Dingkang Liang, Jiang, Xingyu, Yumeng Zhang, Li, Xiaofan, Xiang Bai
- 来源：arXiv；链接：http://arxiv.org/abs/2502.10498
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：The Driving World Model (DWM), which focuses on predicting scene evolution during the driving process, has emerged as a promising paradigm in the pursuit of autonomous driving (AD). DWMs enable AD systems to better perceive, understand, and interact with dynamic driving environments. In this survey, we provide a comprehensive overview of the latest progress in DWM. First, we review the DWM ecosystem, which is constructed using mainstream simulators, high-impact datasets, and various metrics that evaluate DWMs across multiple dimensions. We then categorize existing approaches based on the modalities of the predicted scenes, including video, point cloud, occupancy, latent feature, and traffic 

### A Digital Twin Framework for Physical-Virtual Integration in V2X-Enabled Connected Vehicle Corridors
- 年份：2025；日期：2025-05-09；引用数（OpenAlex）：40；类型：article
- 作者：Keshu Wu, Pei Li, Yang Cheng, Steven T. Parker, Bin Ran, David A. Noyce, Xinyue Ye
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2025.3564351
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Transportation Cyber-Physical Systems (T-CPS) enhance safety and mobility by integrating cyber and physical transportation systems. A key component of T-CPS is the Digital Twin (DT), a virtual representation that enables simulation, analysis, and optimization through real-time data exchange and communication. Although existing studies have explored DTs for vehicles, communications, pedestrians, and traffic, real-world validations and implementations of DTs that encompass infrastructure, vehicles, signals, and communications remain limited due to several challenges. These include accessing real-world connected infrastructure, integrating heterogeneous, multi-sourced data, ensuring real-time d

### UniBEVFusion: Unified Radar-Vision Bevfusion for 3D Object Detection
- 年份：2025；日期：2025-05-19；引用数（OpenAlex）：38；类型：conference-paper
- 作者：Haocheng Zhao, Runwei Guan, Taoyu Wu, Ka Lok Man, Limin Yu, Yutao Yue
- 来源：Proceedings - IEEE International Conference on Robotics and Automation/Proceedings；链接：https://doi.org/10.1109/icra55743.2025.11128067
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：4D millimeter-wave (MMW) radar, which provides both height information and dense point cloud data over 3D MMW radar, has become increasingly popular in 3D object detection. In recent years, radar-vision fusion models have demonstrated performance close to that of LiDAR-based models, offering advantages in terms of lower hardware costs and better resilience in extreme conditions. However, many radar-vision fusion models treat radar as a sparse LiDAR, underutilizing radar-specific information. Additionally, these multi-modal networks are often sensitive to the failure of a single modality, particularly vision. To address these challenges, we propose the Radar Depth Lift-Splat-Shoot (RDL) modul

### BEV-TSR: Text-Scene Retrieval in BEV Space for Autonomous Driving
- 年份：2025；日期：2025-04-11；引用数（OpenAlex）：38；类型：conference-paper
- 作者：Tao Tang, Dafeng Wei, Zhengyu Jia, Tian Yi Gao, Changwei Cai, Chengkai Hou, Peng Jia, Kun Zhan
- 来源：Proceedings of the AAAI Conference on Artificial Intelligence；链接：https://doi.org/10.1609/aaai.v39i7.32782
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：The rapid development of the autonomous driving industry has led to a significant accumulation of autonomous driving data. Consequently, there comes a growing demand for retrieving data to provide specialized optimization. However, directly applying previous image retrieval methods faces several challenges, such as the lack of global feature representation and inadequate text retrieval ability for complex driving scenes. To address these issues, firstly, we propose the BEV-TSR framework which leverages descriptive text as an input to retrieve corresponding scenes in the Bird’s Eye View (BEV) space. Then to facilitate complex scene retrieval with extensive text descriptions, we employ a large

### LXLv2: Enhanced LiDAR Excluded Lean 3D Object Detection with Fusion of 4D Radar and Camera
- 年份：2025；日期：2025-01-30；引用数（OpenAlex）：33；类型：article
- 作者：Weiyi Xiong, Zean Zou, Qiuchi Zhao, Fengchun He, Bing Zhu
- 来源：IEEE Robotics and Automation Letters；链接：https://doi.org/10.1109/lra.2025.3536840
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：As the previous state-of-the-art 4D radar-camera fusion-based 3D object detection method, LXL utilizes the predicted image depth distribution maps and radar 3D occupancy grids to assist the sampling-based image view transformation. However, the depth prediction lacks accuracy and consistency, and the concatenation-based fusion in LXL impedes the model robustness. In this work, we propose LXLv2, where modifications are made to overcome the limitations and improve the performance. Specifically, considering the position error in radar measurements, we devise a one-to-many depth supervision strategy via radar points, where the radar cross section (RCS) value is further exploited to adjust the su

### Sustainable Intelligent Transportation Systems via Digital Twins: A Contextualized Survey
- 年份：2025；日期：2025-01-01；引用数（OpenAlex）：33；类型：article
- 作者：Víctor M. G. Martínez, Divanilson Rodrigo de Sousa Campelo, Moisés R. N. Ribeiro
- 来源：IEEE Open Journal of Intelligent Transportation Systems；链接：https://doi.org/10.1109/ojits.2025.3553696
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Intelligent transportation systems (ITS) have been attracting the attention of industry and academia alike for addressing issues raised by the 2030 agenda for sustainable development goals (SDG) approved by the United Nations. However, the diversity and dynamics of present-day transportation scenarios are already very complex, turning the management of ITS into a virtually impossible task for conventional traffic control centers. Recently, the digital twin (DT) paradigm has been presented as a modern architectural concept to tackle complex problems, such as the ones faced by ITS. This survey aims to provide a piece-wise approach to introducing DTs into sustainable ITS by addressing the follo

### Leveraging Digital Twin Technology for Sustainable and Efficient Public Transportation
- 年份：2025；日期：2025-03-08；引用数（OpenAlex）：31；类型：article
- 作者：Babin Manandhar, Kayode Dunkel Vance, Danda B. Rawat, Nadir Yılmaz
- 来源：Applied Sciences；链接：https://doi.org/10.3390/app15062942
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Public transportation systems face numerous challenges like traffic congestion, inconsistent schedules, and variable passenger demand. These issues lead to delays, overcrowding, and reduced patron satisfaction. Digital twin (DT) technology is a promising innovation for improving public transportation systems by offering real-time virtual representations of physical systems. By integrating real-time data from various sources, digital twins can enable predictive analytics, optimize operations, and improve the overall performance of public transportation networks. This work explores the potential of digital twins to optimize operational efficiency, enhance passenger experiences, and support sus

### A Digital Twin for Intelligent Transportation Systems in Interurban Scenarios
- 年份：2025；日期：2025-07-02；引用数（OpenAlex）：29；类型：article
- 作者：Eudald Llagostera-Brugarola, Elisabeth Corpas-Marco, Carla Victorio-Vergel, Elena López-Aguilera, Francisco Vázquez-Gallego, Jesús Alonso-Zárate
- 来源：Applied Sciences；链接：https://doi.org/10.3390/app15137454
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Digital Twins (DTs) are becoming essential tools for real-time decision-making in transportation systems. This paper presents a macroscopic traffic digital twin developed for a 50 km segment of the C-32 interurban highway in Spain. The digital twin replicates highway conditions using real-time data from roadside sensors and connected vehicles via Vehicle-to-Everything (V2X) communications. It supports intelligent decision-making for traffic management, particularly during incident situations, by recommending macroscopic strategies such as variable speed limits and re-routing. Unlike many existing DTs focused on microscopic modeling or urban contexts, our approach emphasizes a macroscopic sca

### A multi stage deep learning approach for real-time vehicle detection, tracking, and speed measurement in intelligent transportation systems
- 年份：2025；日期：2025-07-02；引用数（OpenAlex）：26；类型：article
- 作者：Ran Li
- 来源：Scientific Reports；链接：https://doi.org/10.1038/s41598-025-07343-5
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：In the field of intelligent transportation, accurate vehicle detection, tracking, and re-identification are essential tasks that enable real-time monitoring, congestion management, and safety improvements. To address these needs in high-traffic highway environments, this study proposes a multi stage traffic flow model combining deep learning and metric learning. The model leverages the Segment Anything Model for vehicle detection, utilizing language-prompting to automate segmentation, thereby reducing manual adjustments and improving adaptability across complex traffic scenarios. For vehicle tracking, the model employs the StrongSORT algorithm, integrated with mask-based tracking to enhance 

### AI-Enabled Digital Twin Framework for Safe and Sustainable Intelligent Transportation
- 年份：2025；日期：2025-05-12；引用数（OpenAlex）：26；类型：article
- 作者：Keke Long, Chengyuan Ma, Hangyu Li, Zheng Li, Heye Huang, Haotian Shi, Zilin Huang, Zihao Sheng
- 来源：Sustainability；链接：https://doi.org/10.3390/su17104391
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：This study proposes an AI-powered digital twin (DT) platform designed to support real-time traffic risk prediction, decision-making, and sustainable mobility in smart cities. The system integrates multi-source data—including static infrastructure maps, historical traffic records, telematics data, and camera feeds—into a unified cyber–physical platform. AI models are employed for data fusion, anomaly detection, and predictive analytics. In particular, the platform incorporates telematics–video fusion for enhanced trajectory accuracy and LiDAR–camera fusion for high-definition work-zone mapping. These capabilities support dynamic safety heatmaps, congestion forecasts, and scenario-based decisi

### SGV3D: Toward Scenario Generalization for Vision-Based Roadside 3D Object Detection
- 年份：2025；日期：2025-06-02；引用数（OpenAlex）：25；类型：article
- 作者：Lei Yang, Xinyu Zhang, Jun Li, Li Wang, Chuang Zhang, Li Ju, Zhiwei Li, Yang Shen
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2025.3569399
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Roadside perception can significantly enhance the safety of autonomous vehicles by extending their perceptual capabilities beyond the visual range and addressing occluded regions. However, current state-of-the-art vision-based roadside detection methods exhibit high accuracy on labeled scenes but perform poorly on new scenes. This limitation arises because roadside cameras remain stationary after installation and can only gather data from a single scene, leading the algorithm to overfit these roadside backgrounds and camera positions. To tackle this issue, we propose an innovativeScenarioGeneralization Framework forVision-based Roadside3DObject Detection, calledSGV3D. Specifically, we utiliz

### Vehicle speed measurement method using monocular cameras
- 年份：2025；日期：2025-01-22；引用数（OpenAlex）：25；类型：article
- 作者：Hao Lian, Meian Li, Ting Li, Yongan Zhang, Yanyu Shi, Yikun Fan, Wenqian Yang, Huilin Jiang
- 来源：Scientific Reports；链接：https://doi.org/10.1038/s41598-025-87077-6
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：This paper proposes a method for fast and accurate vehicle speed measurement based on a monocular camera. Firstly, by establishing a new camera imaging model, the calibration method for variable focal lengths is optimized, simplifying the transformation process between the four coordinate systems in traditional camera imaging models, and the method does not need to restore the pixel coordinates to dedistortion. Secondly, based on the camera imaging model, a two-dimensional positioning algorithm is proposed. By leveraging the characteristics of the speed measurement problem, the complex three-dimensional positioning problem is simplified into a two-dimensional model, reducing the overall comp

### Blockchain in the Digital Twin Context: A Comprehensive Survey
- 年份：2025；日期：2025-12-19；引用数（OpenAlex）：25；类型：article
- 作者：Dun Li, Dezhi Han, Noël Crespi, Roberto Minerva, Syed Mohsan Raza, Reza Farahbakhsh, Wei Liang, Zibin Zheng
- 来源：ACM Computing Surveys；链接：https://doi.org/10.1145/3772366
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Digital twin (DT) technology integrates Internet of Things (IoT), communication networks, and sensor systems through high-fidelity modeling and multi-dimensional simulation, enabling dynamic mapping and real-time optimization of physical objects. However, DT development still faces several challenges, including cross-platform interoperability limitations, excessive latency in real-time scenarios, security vulnerabilities in distributed deployments, and the complexity of accurately modeling multi-modal systems. Blockchain (BC) enhances the security and functional scope of DTs across diverse applications. This survey begins by introducing the core principles of BC and DT, and then investigates

### M3Net: Multimodal Multi-task Learning for 3D Detection, Segmentation, and Occupancy Prediction in Autonomous Driving
- 年份：2025；日期：2025-04-11；引用数（OpenAlex）：24；类型：conference-paper
- 作者：Xuesong Chen, Shaoshuai Shi, Tao Ma, Jingqiu Zhou, Simon Chong Wee See, Ka Chun Cheung, Hongsheng Li
- 来源：Proceedings of the AAAI Conference on Artificial Intelligence；链接：https://doi.org/10.1609/aaai.v39i2.32227
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：The perception system for autonomous driving generally requires to handle multiple diverse sub-tasks. However, current algorithms typically tackle individual sub-tasks separately, which leads to low efficiency when aiming at obtaining full-perception results. Some multi-task learning methods try to unify multiple tasks with one model, but do not solve the conflicts in multi-task learning. In this paper, we introduce M3Net, a novel multimodal and multi-task network that simultaneously tackles detection, segmentation, and 3D occupancy prediction for autonomous driving and achieves superior performance than single task model. M3Net takes multimodal data as input and multiple tasks via query-tok

### Ev-3DOD: Pushing the Temporal Boundaries of 3D Object Detection with Event Cameras
- 年份：2025；日期：2025-06-10；引用数（OpenAlex）：21；类型：conference-paper
- 作者：Hoonhee Cho, Jaeyoung Kang, Young-Ho Kim, Kuk‐Jin Yoon
- 来源：IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings；链接：https://doi.org/10.1109/cvpr52734.2025.02533
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Detecting 3D objects in point clouds plays a crucial role in autonomous driving systems. Recently, advanced multimodal methods incorporating camera information have achieved notable performance. For a safe and effective autonomous driving system, algorithms that excel not only in accuracy but also in speed and low latency are essential. However, existing algorithms fail to meet these requirements due to the latency and bandwidth limitations of fixed frame rate sensors, e.g., LiDAR and camera. To address this limitation, we introduce asynchronous event cameras into 3D object detection for the first time. We leverage their high temporal resolution and low bandwidth to enable high-speed 3D obje

### Microscopic aggregated traffic parameter extraction against complex camera motion interference
- 年份：2025；日期：2025-09-30；引用数（OpenAlex）：21；类型：article
- 作者：Xinqiang Chen, Zhanhao Zhang, Zhibin Li, Bing Han, Yiwen Zheng, Salvatore Antonio Biancardo
- 来源：Transportation Safety and Environment；链接：https://doi.org/10.1093/tse/tdaf056
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Unmanned aerial vehicles (UAVs) attract increasing attention in the transportation community due to their low cost, wide view coverage and rapid deployment. Previous studies mainly focus on extracting traffic parameters from aerial videos with air-borne cameras in planar movements. Less focus is paid to extracting traffic parameters from the UAV-like videos recorded with multi-dimensional camera movement. To address this issue, we propose an adapted framework for obtaining traffic parameters with the UAV camera moving at different dimensions. First, the framework introduces a temporally robust global motion compensation model to compensate for UAV camera movements and obtains a stabilized tr

### Virtual Roads, Smarter Safety: A Digital Twin Framework for Mixed Autonomous Traffic Safety Analysis
- 年份：2025；日期：2025-11-26；引用数（OpenAlex）：21；类型：article
- 作者：Hao Zhang, Ximin Yue, Kexin Tian, Sixu Li, Keshu Wu, Zihao Li, Dominique Lord, Yang Zhou
- 来源：IEEE Internet of Things Journal；链接：https://doi.org/10.1109/jiot.2025.3637688
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：This paper presents a digital-twin platform for active safety analysis in mixed traffic environments. The platform is built using a multi-modal data-enabled traffic environment constructed from drone-based aerial LiDAR, OpenStreetMap, and vehicle sensor data (e.g., Global Positioning System (GPS) and inclinometer readings). High-resolution 3D road geometries are generated through AI-powered semantic segmentation and georeferencing of aerial LiDAR data. To simulate real-world driving scenarios, the platform integrates the CAR Learning to Act (CARLA) simulator, Simulation of Urban MObility (SUMO) traffic model, and NVIDIA PhysX vehicle dynamics engine. CARLA provides detailed micro-level senso

### A New Literature Review of 3D Object Detection on Autonomous Driving
- 年份：2025；日期：2025-02-18；引用数（OpenAlex）：20；类型：article
- 作者：Peng Zhang, Xin Li, Xin Alex Lin, Liang He
- 来源：Journal of Artificial Intelligence Research；链接：https://doi.org/10.1613/jair.1.15961
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：In recent years, the realm of computer vision has experienced a significant surge in the importance of 3D object detection, especially in the context of autonomous driving. The capability to precisely identify the locations, dimensions, and types of key 3D objects surrounding an autonomous vehicle is crucial, rendering 3D object detection a vital component of any advanced perception system. This review delivers an extensive overview of the emerging technologies in 3D object detection tailored for autonomous vehicles. It encompasses a thorough examination, evaluation, and integration of the current research landscape in this domain, staying up-to-date with the latest advancements in 3D object

### Radar-Camera Fused Multi-Object Tracking: Online Calibration and Common Feature
- 年份：2025；日期：2025-11-03；引用数（OpenAlex）：20；类型：article
- 作者：Lei Cheng, Siyang Cao
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2025.3624716
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：This paper presents a Multi-Object Tracking (MOT) framework that fuses radar and camera data to enhance tracking efficiency while minimizing manual interventions. Contrary to many studies that underutilize radar and assign it a supplementary role—despite its capability to provide accurate range/depth information of targets in a world 3D coordinate system—our approach positions radar in a crucial role. Meanwhile, this paper utilizes common features to enable online calibration to autonomously associate detections from radar and camera. The main contributions of this work include: (1) the development of a radar-camera fusion MOT framework that exploits online radar-camera calibration to simpli

### Real-Time Turning Movement, Queue Length, and Traffic Density Estimation and Prediction Using Vehicle Trajectory and Stationary Sensor Data
- 年份：2025；日期：2025-01-30；引用数（OpenAlex）：19；类型：article
- 作者：Amr K. Shafik, Hesham A. Rakha
- 来源：Sensors；链接：https://doi.org/10.3390/s25030830
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：This paper introduces a two-stage adaptive Kalman filter algorithm to estimate and predict traffic states required for real-time traffic signal control. Leveraging probe vehicle trajectory and upstream detector data, turning movement (TM) counts in the vicinity of signalized intersections are estimated in the first stage, while the upstream approach density and queue sizes are estimated in the second stage. The proposed approach is evaluated using drone-collected and simulated data from a four-legged signalized intersection in Orlando, Florida. The performance of the two-stage approach is quantified relative to the baseline estimation without a Kalman filter. The results show that the Kalman

### Progressive Bird's Eye View Perception for Safety-Critical Autonomous Driving: A Comprehensive Survey
- 年份：2025；日期：2025-08-11；引用数（OpenAlex）：18；类型：preprint
- 作者：Yan Gong, Wang, Naibang, Jianli Lu, Xinyu Zhang, Gao, Yongsheng, Zhao Jie, Huang, Zifan, Bai, Haozhi
- 来源：arXiv；链接：http://arxiv.org/abs/2508.07560
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Bird's-Eye-View (BEV) perception has become a foundational paradigm in autonomous driving, enabling unified spatial representations that support robust multi-sensor fusion and multi-agent collaboration. As autonomous vehicles transition from controlled environments to real-world deployment, ensuring the safety and reliability of BEV perception in complex scenarios - such as occlusions, adverse weather, and dynamic traffic - remains a critical challenge. This survey provides the first comprehensive review of BEV perception from a safety-critical perspective, systematically analyzing state-of-the-art frameworks and implementation strategies across three progressive stages: single-modality vehi

### UAV-Based Intelligent Traffic Surveillance System: Real-Time Vehicle Detection, Classification, Tracking, and Behavioral Analysis
- 年份：2025；日期：2025-09-04；引用数（OpenAlex）：18；类型：preprint
- 作者：Ali Khanpour, Tianyi Wang, Afra Vahidi-Shams, Wim Ectors, Farzam Nakhaie, Taheri, Amirhossein, Christian Claudel
- 来源：arXiv；链接：http://arxiv.org/abs/2509.04624
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Traffic congestion and violations pose significant challenges for urban mobility and road safety. Traditional traffic monitoring systems, such as fixed cameras and sensor-based methods, are often constrained by limited coverage, low adaptability, and poor scalability. To address these challenges, this paper introduces an advanced unmanned aerial vehicle (UAV)-based traffic surveillance system capable of accurate vehicle detection, classification, tracking, and behavioral analysis in real-world, unconstrained urban environments. The system leverages multi-scale and multi-angle template matching, Kalman filtering, and homography-based calibration to process aerial video data collected from alt

### Offboard Occupancy Refinement With Hybrid Propagation for Autonomous Driving
- 年份：2025；日期：2025-06-02；引用数（OpenAlex）：16；类型：article
- 作者：Hao Shi, Song Wang, Jiaming Zhang, Xiaoting Yin, Guangming Wang, Jianke Zhu, Kailun Yang, Kaiwei Wang
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2025.3572200
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Vision-based occupancy prediction, also known as 3D Semantic Scene Completion (SSC), presents a significant challenge in computer vision. Previous methods, confined to onboard processing, struggle with simultaneous geometric and semantic estimation, continuity across varying viewpoints, and single-view occlusion. Our paper introduces OccFiner, a novel offboard framework designed to enhance the accuracy of vision-based occupancy predictions. OccFiner operates in two hybrid phases: 1) a multi-to-multi local propagation network that implicitly aligns and processes multiple local frames for correcting onboard model errors and consistently enhancing occupancy accuracy across all distances. 2) the

### ARTIFICIAL INTELLIGENCE IN DRIVEN DIGITAL TWIN FOR REAL-TIME TRAFFIC SIGNAL OPTIMIZATION AND TRANSPORTATION PLANNING
- 年份：2025；日期：2025-01-01；引用数（OpenAlex）：15；类型：article
- 作者：Md Istiaq Mohhamad Shuvo
- 来源：None；链接：https://doi.org/10.63125/dthvcp78
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：This study examined the effectiveness of an artificial intelligence–driven digital twin system for real-time traffic signal optimization and transportation planning using a quantitative simulation-based approach. The digital twin replicated a congested urban corridor consisting of six signalized intersections and evaluated performance under baseline and AI-controlled conditions across 48 experimental scenarios covering peak, off-peak, and incident periods. A total of 192 simulation replications were analyzed to ensure statistical robustness. Descriptive results showed that the AI-based controller reduced average delay from 68.4 seconds per vehicle to 29.5 seconds, representing a 56.9% improv

### FSF-Net: Enhance 4D occupancy forecasting with coarse BEV scene flow for autonomous driving
- 年份：2025；日期：2025-08-29；引用数（OpenAlex）：15；类型：article
- 作者：Erxin Guo, Pei An, You Yang, Qiong Liu, An-An Liu
- 来源：Pattern Recognition；链接：https://doi.org/10.1016/j.patcog.2025.112372
- 命中检索式：3D occupancy world model autonomous driving BEV

### HeightLane: BEV Heightmap Guided 3D Lane Detection
- 年份：2025；日期：2025-02-26；引用数（OpenAlex）：14；类型：conference-paper
- 作者：C.H. Park, Eunbin Seo, Jongwoo Lim
- 来源：IEEE Winter Conference on Applications of Computer Vision；链接：https://doi.org/10.1109/wacv61041.2025.00172
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Accurate 3D lane detection from monocular images presents significant challenges due to depth ambiguity and imperfect ground modeling. Previous attempts to model the ground have often used a planar ground assumption with limited degrees of freedom, making them unsuitable for complex road environments with varying slopes. Our study introduces HeightLane, an innovative method that predicts a height map from monocular images by creating anchors based on a multi-slope assumption. This approach provides a detailed and accurate representation of the ground. HeightLane employs the predicted heightmap along with a deformable attention-based spatial feature transform framework to efficiently convert 

### Infra-3DRC-FusionNet: Deep Fusion of Roadside Mounted RGB Mono Camera and Three-Dimensional Automotive Radar for Traffic User Detection
- 年份：2025；日期：2025-05-29；引用数（OpenAlex）：14；类型：article
- 作者：Shiva Agrawal, Savankumar Bhanderi, Gordon Elger
- 来源：Sensors；链接：https://doi.org/10.3390/s25113422
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Mono RGB cameras and automotive radar sensors provide a complementary information set that makes them excellent candidates for sensor data fusion to obtain robust traffic user detection. This has been widely used in the vehicle domain and recently introduced in roadside-mounted smart infrastructure-based road user detection. However, the performance of the most commonly used late fusion methods often degrades when the camera fails to detect road users in adverse environmental conditions. The solution is to fuse the data using deep neural networks at the early stage of the fusion pipeline to use the complete data provided by both sensors. Research has been carried out in this area, but is lim

### Unifying ground and air: a comprehensive review of deep learning-enabled CAVs and UAVs
- 年份：2025；日期：2025-11-20；引用数（OpenAlex）：14；类型：article
- 作者：Muhammad Umer Zia, Wei Xiang, Tao Huang, Jameel Ahmad, Jawwad Nasar Chattha, Ijaz Haider Naqvi, Faran Awais Butt
- 来源：Artificial Intelligence Review；链接：https://doi.org/10.1007/s10462-025-11425-1
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：The tremendous advancements in artificial intelligence (AI) techniques, particularly those pertinent to computer vision and image recognition, are revolutionizing the automotive industry towards the development of intelligent transportation systems for smart cities. Integrating AI techniques into connected autonomous vehicles (CAVs) and unmanned aerial vehicles (UAVs) and their data fusion, enables a new paradigm that allows for unparalleled real-time awareness of the surrounding environment. The potential of emerging wireless technologies can be fully exploited by establishing communication and cooperation among AI-augmented CAVs and UAVs. However, configuring appropriate deep learning (DL)

### UncertainBEV: Uncertainty-aware BEV fusion for roadside 3D object detection
- 年份：2025；日期：2025-05-08；引用数（OpenAlex）：13；类型：article
- 作者：Jianqiang Xu, Chunying Song, Chao Shi, Huafeng Liu, Qiong Wang
- 来源：Image and Vision Computing；链接：https://doi.org/10.1016/j.imavis.2025.105567
- 命中检索式：roadside camera BEV 3D object detection

### HV-BEV: Decoupling Horizontal and Vertical Feature Sampling for Multi-View 3D Object Detection
- 年份：2025；日期：2025-07-31；引用数（OpenAlex）：13；类型：article
- 作者：Di Wu, Feng Yang, Benlian Xu, Pan Liao, Wenhui Zhao, Dingwen Zhang
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2025.3590464
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Vision-based multi-view perception systems, especially those using bird’s-eye view (BEV) representations, have become increasingly important in autonomous driving. Current state-of-the-art methods typically transform image features from multiple camera views into the BEV space via explicit or implicit depth estimation. However, they often rely on uniform or fixed-height sampling and lack height-aware priors, making them insensitive to the fact that different object categories occupy distinct local height ranges. Furthermore, most approaches treat BEV features as independent across grid locations, overlooking the structured correlations between different parts of an object in 3D space. These 

### Towards a Data‐Driven Digital Twin AI‐Based Architecture for Self‐Driving Vehicles
- 年份：2025；日期：2025-01-01；引用数（OpenAlex）：13；类型：article
- 作者：Parinaz Babaei, Nosrat Riahinia, Omid Mahdi Ebadati E., Ali Azimi
- 来源：IET Intelligent Transport Systems；链接：https://doi.org/10.1049/itr2.70017
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Recent advancements on digital technologies, particularly artificial intelligence, have been resulted into remarkable transformations in automobile industry. One of these technologies is artificial intelligence (AI). AI plays a key role in the development of autonomous vehicles. In this paper, the role of AI in autonomous vehicle (AV) platform layers is studied. The focus of this paper is on the indexed papers in Scopus database. The most relevant keywords are selected and searched. 628 articles, between 2014 and 2024 were selected for analysing and reviewing. Articles were analysed based on source type, topics, and AI algorithms. Text mining and content analysis of articles revealed that 23

### Deep Learning Ensemble Approach for Predicting Expected and Confidence Levels of Signal Phase and Timing Information at Actuated Traffic Signals
- 年份：2025；日期：2025-03-07；引用数（OpenAlex）：12；类型：article
- 作者：Seifeldeen Eteifa, Amr K. Shafik, Hoda Eldardiry, Hesham A. Rakha
- 来源：Sensors；链接：https://doi.org/10.3390/s25061664
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Predicting Signal Phase and Timing (SPaT) information and confidence levels is needed to enhance Green Light Optimal Speed Advisory (GLOSA) and/or Eco-Cooperative Adaptive Cruise Control (Eco-CACC) systems. This study proposes an architecture based on transformer encoders to improve prediction performance. This architecture is combined with different deep learning methods, including Multilayer Perceptrons (MLP), Long-Short-Term Memory neural networks (LSTM), and Convolutional Long-Short-Term Memory neural networks (CNNLSTM) to form an ensemble of predictors. The ensemble is used to make data-driven predictions of SPaT information obtained from traffic signal controllers for six different int

### Digital twin-assisted graph matching multi-task object detection method in complex traffic scenarios
- 年份：2025；日期：2025-03-29；引用数（OpenAlex）：12；类型：article
- 作者：Li Mi, Chuhui Liu, Xiaolong Pan, Zirui Li
- 来源：Scientific Reports；链接：https://doi.org/10.1038/s41598-025-87914-8
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Addressing the challenges of time-consuming and labor-intensive traffic data collection and annotation, along with the limitations of current deep learning models in practical applications, this paper proposes a cross-domain object detection transfer method based on digital twins. A digital twin traffic scenario is constructed using a simulation platform, generating a virtual traffic dataset. To address distributional discrepancies between virtual and real datasets, a multi-task object detection algorithm based on graph matching is introduced. The algorithm employs a graph matching module to align the feature distributions of the source and target domains, followed by a multi-task network fo

### Low-FPS Multi-Object Multi-Camera Tracking via Deep Learning
- 年份：2025；日期：2025-03-29；引用数（OpenAlex）：11；类型：article
- 作者：Yu-Heng Hsieh, Chen-Chun Kao, Chiung-Han Lai, Keng‐Pei Lin, Shun-Yu Yang, Shyan‐Ming Yuan
- 来源：Electronics；链接：https://doi.org/10.3390/electronics14071373
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Multi-Object Multi-Camera Tracking (MOMCT) is essential for real-world applications but remains challenging in low-FPS environments where motion-based tracking is ineffective. This study proposes a novel vehicle tracking approach that integrates YOLOv9 for object detection, SwinReID for feature extraction, and a KNN-based matching algorithm to enhance tracking across multiple cameras. Our research leverages the AICUP 2024 Spring Competition dataset, which includes surveillance footage from Chiayi City, along with ImageNet for model training. To improve the accuracy, we incorporate scene segmentation to reduce false detections and optimize the buffer size per camera through an exhaustive sear

### SoK: How Sensor Attacks Disrupt Autonomous Vehicles: An End-to-end Analysis, Challenges, and Missed Threats
- 年份：2025；日期：2025-09-14；引用数（OpenAlex）：10；类型：preprint
- 作者：Qingzhao Zhang, Shaocheng Luo, Z. Morley Mao, Miroslav Pajić, Michael K. Reiter
- 来源：arXiv；链接：https://arxiv.org/abs/2509.11120
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Autonomous vehicles, including self-driving cars, ground robots, and drones, rely on multi-modal sensor pipelines for safe operation, yet remain vulnerable to adversarial sensor attacks. A critical gap is the lack of a systematic end-to-end view of how sensor-induced errors traverse interconnected modules to affect the physical world. To address this gap, we provide a comprehensive survey across platforms, sensing modalities, attack methods, and countermeasures. At its core is Systematic Error Propagation Graph (SEPG), a graph-based framework that maps how attacks inject errors, the conditions for their propagation through modules from perception and localization to planning and control, and

### City-Scale Multi-Camera Vehicle Tracking System with Improved Self-Supervised Camera Link Model
- 年份：2025；日期：2025-03-27；引用数（OpenAlex）：9；类型：conference-paper
- 作者：Yuqiang Lin, Sam Lockyer, Adrian Evans, Markus Zarbock, Nic Zhang
- 来源：Communications in computer and information science；链接：https://doi.org/10.1007/978-981-96-3349-4_9
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection

### Research Progress in Multi-Domain and Cross-Domain AI Management and Control for Intelligent Electric Vehicles
- 年份：2025；日期：2025-08-29；引用数（OpenAlex）：9；类型：article
- 作者：Dagang Lu, Yu Chen, Yan Sun, Wenxuan Wei, Shilin Ji, Hongshuo Ruan, Fengyan Yi, Chunchun Jia
- 来源：Energies；链接：https://doi.org/10.3390/en18174597
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Recent breakthroughs in artificial intelligence are accelerating the intelligent transformation of vehicles. Vehicle electronic and electrical architectures are converging toward centralized domain controllers. Deep learning, reinforcement learning, and deep reinforcement learning now form the core technologies of domain control. This review surveys advances in deep reinforcement learning in four vehicle domains: intelligent driving, powertrain, chassis, and cockpit. It identifies the main tasks and active research fronts in each domain. In intelligent driving, deep reinforcement learning handles object detection, object tracking, vehicle localization, trajectory prediction, and decision mak

### Unleashing the Temporal Potential of Stereo Event Cameras for Continuous-Time 3D Object Detection
- 年份：2025；日期：2025-10-19；引用数（OpenAlex）：8；类型：conference-paper
- 作者：Jaeyoung Kang, Hoonhee Cho, Kuk‐Jin Yoon
- 来源：IEEE/CVF International Conference on Computer Vision (ICCV)；链接：https://doi.org/10.1109/iccv51701.2025.00646
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：3D object detection is essential for autonomous systems, enabling precise localization and dimension estimation. While LiDAR and RGB cameras are widely used, their fixed frame rates create perception gaps in high-speed scenarios. Event cameras, with their asynchronous nature and high temporal resolution, offer a solution by capturing motion continuously. The recent approach, which integrates event cameras with conventional sensors for continuous-time detection, struggles in fast-motion scenarios due to its dependency on synchronized sensors. We propose a novel stereo 3D object detection framework that relies solely on event cameras, eliminating the need for conventional 3D sensors. To compen

### Digital twin intersection based on roadside multi-sensor data fusion
- 年份：2025；日期：2025-01-01；引用数（OpenAlex）：8；类型：article
- 作者：Yuhang Wang, Yanzhan Chen, Liang Zheng
- 来源：Digital Transportation and Safety；链接：https://doi.org/10.48130/dts-0025-0023
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Digital twin technology is pivotal in the advancement of smart cities and autonomous driving due to its unique capabilities in virtual-reality integration, interactive control, and predictive analysis. The primary enabler for achieving advanced transportation digital twins lies in enhancing environmental sensing capabilities, with multi-sensor data fusion emerging as a widely adopted strategy to improve sensing performance. However, existing research has predominantly focused on onboard systems, leaving roadside sensor deployment and roadside multi-sensor data fusion strategies insufficiently explored. Recognizing the potential advantages of roadside sensor systems, such as broader sensory f

### Digital Twin-Empowered Cooperative Autonomous Car-Sharing Services: Proof-of-Concept
- 年份：2025；日期：2025-06-22；引用数（OpenAlex）：8；类型：conference-paper
- 作者：Kazuma Nonomura, K. C. Wang, Zongdian Li, Tao Yu, Kei Sakaguchi
- 来源：IEEE Intelligent Vehicles Symposium；链接：https://doi.org/10.1109/iv64158.2025.11097446
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：This paper presents a digital twin-empowered real-time optimal delivery system specifically validated through a proof-of-concept (PoC) demonstration of a real-world autonomous car-sharing service. This study integrates real-time data from roadside units (RSUs) and connected and autonomous vehicles (CAVs) within a digital twin of a campus environment to address the dynamic challenges of urban traffic. The proposed system leverages the Age of Information (AoI) metric to optimize vehicle routing by maintaining data freshness and dynamically adapting to real-time traffic conditions. Experimental results from the PoC demonstrate a 22% improvement in delivery efficiency compared to conventional sh

### Diffusion-Based Generative Models for 3D Occupancy Prediction in Autonomous Driving
- 年份：2025；日期：2025-05-19；引用数（OpenAlex）：8；类型：conference-paper
- 作者：Yunsheng Wang, Yicheng Liu, Tianyuan Yuan, Yucheng Mao, Yingshi Liang, Xin Yang, Honggang Zhang, Hang Zhao
- 来源：Proceedings - IEEE International Conference on Robotics and Automation/Proceedings；链接：https://doi.org/10.1109/icra55743.2025.11128716
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Accurately predicting 3D occupancy grids from visual inputs is critical for autonomous driving, but current discriminative methods struggle with noisy data, incomplete observations, and the complex structures inherent in 3D scenes. In this work, we reframe 3D occupancy prediction as a generative modeling task using diffusion models, which learn the underlying data distribution and incorporate 3D scene priors. This approach enhances prediction consistency, noise robustness, and better handles the intricacies of 3D spatial structures. Our extensive experiments show that diffusion-based generative models outperform state-of-the-art discriminative approaches, delivering more realistic and accura

### An Optimized YOLOv5 Based Approach For Real-time Vehicle Detection At Road Intersections Using Fisheye Cameras
- 年份：2025；日期：2025-02-06；引用数（OpenAlex）：7；类型：preprint
- 作者：Md. Jahin Alam, Muhammad Zubair Hasan, Md Mahmudur Rahman, Md Awsafur Rahman, Najibul Haque Sarker, Azad, Shariar, Tasnim Nishat Islam, Bishmoy Paul
- 来源：arXiv；链接：http://arxiv.org/abs/2502.04566
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Real time vehicle detection is a challenging task for urban traffic surveillance. Increase in urbanization leads to increase in accidents and traffic congestion in junction areas resulting in delayed travel time. In order to solve these problems, an intelligent system utilizing automatic detection and tracking system is significant. But this becomes a challenging task at road intersection areas which require a wide range of field view. For this reason, fish eye cameras are widely used in real time vehicle detection purpose to provide large area coverage and 360 degree view at junctions. However, it introduces challenges such as light glare from vehicles and street lights, shadow, non-linear 

### Maps for Autonomous Driving: Full-process Survey and Frontiers
- 年份：2025；日期：2025-09-16；引用数（OpenAlex）：7；类型：preprint
- 作者：Pengxin Chen, Zhipeng Luo, Xiaoqi Jiang, Yin, Zhangcai, Li, Jonathan
- 来源：arXiv；链接：http://arxiv.org/abs/2509.12632
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Maps have always been an essential component of autonomous driving. With the advancement of autonomous driving technology, both the representation and production process of maps have evolved substantially. The article categorizes the evolution of maps into three stages: High-Definition (HD) maps, Lightweight (Lite) maps, and Implicit maps. For each stage, we provide a comprehensive review of the map production workflow, with highlighting technical challenges involved and summarizing relevant solutions proposed by the academic community. Furthermore, we discuss cutting-edge research advances in map representations and explore how these innovations can be integrated into end-to-end autonomous 

### An Ensemble Deep Learning Framework for Real-Time Queue Length Estimation at Signalized Intersections
- 年份：2025；日期：2025-07-18；引用数（OpenAlex）：7；类型：article
- 作者：Wanuji Abewickrema, Mehmet Yildirimoḡlu, Jiwon Kim
- 来源：Data Science for Transportation；链接：https://doi.org/10.1007/s42421-025-00129-1
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Optimal traffic control and signal planning can considerably reduce intersection congestion and delays. To accomplish this, it is essential to have accurate knowledge of the current and prospective vehicle queue lengths. This paper proposes a novel ensemble deep learning approach to estimate and predict the cycle-based maximum queue length in real time. The proposed data-driven framework is built on high resolution traffic data obtained from a single loop detector. In contrast to traditional traffic flow theory-based approaches which depend on deterministic models, this methodology relies on learning the traffic patterns and queue length variations from data, allowing it to capture discrepan

### A Review of Research on Coordinated Control of Traffic Signals at Urban Road Intersection Groups
- 年份：2025；日期：2025-10-27；引用数（OpenAlex）：7；类型：article
- 作者：Changxi Ma, Yan LIU, Xuecai Xu, Hongxing ZHAO
- 来源：PROMET - Traffic&Transportation；链接：https://doi.org/10.7307/ptt.v37i6.892
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Effective traffic signal coordination is essential for urban intersection groups, helping reduce delays and improve throughput efficiency. This paper systematically reviews the progress in intersection group signal coordination control, focusing on four main aspects. First, an overview of partitioning methods is provided from both static and dynamic perspectives. Next, optimisation-based signal coordination is classified into two main approaches: single-objective and multi-objective control. We then present advanced adaptive signal control strategies, with a focus on deep reinforcement learning techniques. Finally, signal coordination in intelligent and connected environments is explored, ad

### MamV2XCalib: V2X-based Target-Less Infrastructure Camera Calibration with State Space Model
- 年份：2025；日期：2025-10-19；引用数（OpenAlex）：6；类型：conference-paper
- 作者：Zhu Y, Zhe Wang, Yan Wang
- 来源：IEEE/CVF International Conference on Computer Vision (ICCV)；链接：https://doi.org/10.1109/iccv51701.2025.02478
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：As cooperative systems that leverage roadside cameras to assist autonomous vehicle perception become increasingly widespread, large-scale precise calibration of infrastructure cameras has become a critical issue. Traditional manual calibration methods are often time-consuming, labor-intensive, and may require road closures. This paper proposes MamV2XCalib, the first V2X-based infrastructure camera calibration method with the assistance of vehicle-side LiDAR. MamV2XCalib only requires autonomous vehicles equipped with LiDAR to drive near the cameras to be calibrated in the infrastructure, without the need for specific reference objects or manual intervention. We also introduce a new targetles

### TopView: vectorising road users in a bird’s eye view from uncalibrated street-level imagery with deep learning
- 年份：2025；日期：2025-03-24；引用数（OpenAlex）：6；类型：article
- 作者：Mohamed R. Ibrahim
- 来源：Neural Computing and Applications；链接：https://doi.org/10.1007/s00521-025-11152-2
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Generating a bird’s eye view of road users is beneficial for a variety of applications, including navigation, detecting agent conflicts, and measuring space occupancy, as well as the ability to utilise the metric system to measure distances between different objects. In this research, we introduce a simple approach for estimating a bird’s eye view from images without prior knowledge of a given camera’s intrinsic and extrinsic parameters. The model is based on the orthogonal projection of objects from various fields of view to a bird’s eye view by learning the vanishing point of a given scene. Additionally, we utilised the learned vanishing point alongside the trajectory line to transform the

### Experimental dataset of video and radar detection for cooperative perception in urban environment
- 年份：2025；日期：2025-09-23；引用数（OpenAlex）：6；类型：data-paper
- 作者：Andreia B. Figueiredo, Joao P. Amaral, Marcos Mendes, Rodrigo Rosmaninho, Duarte Dias, Pedro Rito, Miguel Luís, Duarte Raposo
- 来源：Data in Brief；链接：https://doi.org/10.1016/j.dib.2025.112091
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Cooperative perception is an emerging concept in intelligent transportation systems that enhances situational awareness by allowing vehicles and infrastructure nodes to share sensor information. By extending the sensing range beyond the line of sight of a single agent, cooperative perception enables safer and more informed decision-making in complex traffic situations. To support research in this area, especially from the perspective of infrastructure-based sensing, high-quality datasets are essential. This article presents a dataset that combines radar and camera-based object detection data in standardized Collective Perception Messages (CPMs), collected in a real vehicular environment. The

### WI-DT: A Wireless ITS Digital Twin Platform for Urban V2X Systems
- 年份：2025；日期：2025-12-08；引用数（OpenAlex）：6；类型：conference-paper
- 作者：Jin Nakazato, Tomoki Murakami, Hiroaki Shimmiya, Jun-Hwan Huh, Mikio Hasegawa
- 来源：IEEE Globecom Workshops (GC Wkshps)；链接：https://doi.org/10.1109/gcwkshps68340.2025.11591246
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Most existing digital twin (DT) frameworks for urban systems treat wireless networks as passive conduits, lacking adaptability to the application-level contexts. This poses challenges in intelligent transportation systems (ITS), where real-time wireless optimization is vital. To address this, we propose a wireless ITS DT (WI-DT) architecture that integrates propagation modeling, mobility information, and applicationaware control. We implemented a prototype using the Simulation of Urban Mobility (SUMO) traffic flow, 3D city models, and Sionna RT within Unreal Engine 5 (UE5), enabling synchronized mobility and wireless simulation. The WI-DT platform supports early stage exploration of vision-a

### Calibration-Free Roadside BEV Perception with V2X-Enabled Vehicle Position Assistance
- 年份：2025；日期：2025-06-24；引用数（OpenAlex）：5；类型：article
- 作者：Wei Zhang, Yilin Gao, Zhiyuan Jiang, Ruiqing Mao, Sheng Zhou
- 来源：Sensors；链接：https://doi.org/10.3390/s25133919
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Roadside bird's eye view (BEV) perception can enhance the comprehensive environmental awareness required for autonomous driving systems. Current approaches typically concentrate on BEV perception from the perspective of the vehicle, requiring precise camera calibration or depth estimation, leading to potential inaccuracies. We introduce a calibration-free roadside BEV perception architecture, which utilizes elevated roadside cameras in conjunction with the vehicle position transmitted via cellular vehicle-to-everything (C-V2X) independently of camera calibration parameters. To enhance robustness against practical issues such as V2X communication delay, packet loss, and positioning noise, we 

### Fusion calib: azimuth angle and multi frame tracking for online extrinsic radar-camera calibration
- 年份：2025；日期：2025-12-05；引用数（OpenAlex）：5；类型：article
- 作者：Lan Cao, Haiyang Zhu, Tianiyi Gu, Guangrong Xi, Leilei Wang, Jia Luo, Zefeng Feng
- 来源：Scientific Reports；链接：https://doi.org/10.1038/s41598-025-27309-x
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Traditional radar-camera calibration requires manual intervention and excessive computational resources, resulting in high labor costs for maintenance in roadside perception scenarios. Thus, we propose a continuous online calibration method for roadside integrated radar-camera device. The method is based on azimuth angle and multi frame tracking. Firstly, the radar-camera corresponding points are matched by the target azimuth angle and its rate of change, thus achieving coarse calibration. It doesn't need manual roadside parameter measurement, only need the camera intrinsic parameters obtained in the laboratory. Secondly, the Hungarian tracking algorithm is used to match camera-radar point p

### Novel Calibration Strategy for Kalman Filter‐Based Measurement Fusion Operation to Enhance Aging Monitoring
- 年份：2025；日期：2025-04-20；引用数（OpenAlex）：5；类型：article
- 作者：Emre Genis, Duygu Bayram
- 来源：Quality and Reliability Engineering International；链接：https://doi.org/10.1002/qre.3789
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：This study introduces a novel calibration strategy for the linear Kalman filter (LKF) fusion application in condition monitoring, specifically utilizing accelerated aging data. Unlike the existing literature that often focuses on complex nonlinear Kalman filter variants, this research delves into the calibration of LKF. By using experimental data comprising current and vibration signals that represent various aging stages of an induction motor (IM), the study evaluates LKF's feature combination capabilities. The accelerated aging data provide a solid foundation for analyzing degradation patterns and reliability. Emphasis is placed on the importance of measurement normalization and the config

### Decentralized Cycle-Free Game-Theoretic Adaptive Traffic Signal Control: Model Enhancement and Testing on Isolated Signalized Intersections
- 年份：2025；日期：2025-10-14；引用数（OpenAlex）：5；类型：article
- 作者：Amr K. Shafik, Hesham A. Rakha
- 来源：Sensors；链接：https://doi.org/10.3390/s25206339
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：This research enhances and evaluates the performance of a Decentralized Nash Bargaining (DNB) adaptive traffic signal controller that operates a flexible National Electrical Manufacturers Association (NEMA) phasing and timing scheme responding dynamically to fluctuating traffic demands. The DNB controller is enhanced to (1) use traffic density estimates instead of queues to optimize signal timings; (2) to consider the eight-phase two-ring NEMA controller configuration within the game-theoretic approach; and (3) to consider dynamically adaptable control time steps. The enhanced DNB controller is benchmarked against (1) a fixed-time traffic signal control using the state-of-practice Webster's 

### Real-Time Detection of Vehicle Queue States in Urban Traffic Using Deep Learning
- 年份：2025；日期：2025-09-30；引用数（OpenAlex）：5；类型：article
- 作者：Ahsen Battal, Yunus Emre Avcı, Adem Tuncer
- 来源：El-Cezeri Fen ve Mühendislik Dergisi；链接：https://doi.org/10.31202/ecjse.1755333
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Traffic congestion and vehicle queue formation at signalized intersections represent critical challenges in modern urban transportation systems, requiring accurate real-time detection methods for effective traffic management. This study presents a deep learning-based approach for real-time vehicle queue state classification that integrates You Only Look Once (YOLO) object detection with Simple Online Real-time Tracking (SORT) algorithms using standard traffic camera footage. The proposed system performs multi-class vehicle classification, real-time vehicle tracking with unique ID assignment, and speed estimation through camera calibration techniques, achieving 16.42 FPS average processing sp

### Constructing Digital-Twin Roadways for Testing and Evaluation of Autonomous Roadside Mowing Vehicles
- 年份：2025；日期：2025-01-14；引用数（OpenAlex）：5；类型：preprint
- 作者：Michael A Mardikes, Michael A Mardikes, John T Evans, Ethan M Brown, Nathan C Sprague, Timothy J Wiegman, Gregory M. Shaver
- 来源：TechRxiv；链接：https://doi.org/10.36227/techrxiv.173687650.09495419/v2
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：In Indiana, roadside mowing operations span over 11,000 miles and are performed by contracted crews using tractors and hand-held trimmers, exposing workers to significant safety risks, including reported casualties. Autonomous mowers offer a promising solution to enhance safety, but large-scale deployment requires rigorous testing to ensure reliability. This study addresses this need by developing digital-twin roadside environments to evaluate autonomous mowing systems. The method generates realistic roadways that accurately replicate real-world conditions, achieving single-float rounding planar accuracy over tens of meters, enabling risk-free and comprehensive testing. Leveraging remote sen

### 2.5D Object Detection for Intelligent Roadside Infrastructure
- 年份：2025；日期：2025-11-18；引用数（OpenAlex）：4；类型：conference-paper
- 作者：Nikolai Polley, Yacin Boualili, Ferdinand Mütsch, Maximilian Zipft, Tobias Fleck, J. Marius Zöllner
- 来源：IEEE International Conference on Intelligent Transportation Systems (ITSC)；链接：https://doi.org/10.1109/itsc60802.2025.11423245
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：On-board sensors of autonomous vehicles can be obstructed, occluded, or limited by restricted fields of view, complicating downstream driving decisions. Intelligent roadside infrastructure perception systems, installed at elevated vantage points, can provide wide, unobstructed intersection coverage, supplying a complementary information stream to autonomous vehicles via vehicle-to-everything (V2X) communication. However, conventional 3D object-detection algorithms struggle to generalize to the domain shift introduced by top-down perspectives and steep camera angles. We introduce a 2.5D object detection framework, tailored specifically for roadside infrastructure cameras. Unlike conventional 

### BEVRoad: A Cross-Modal and Temporary-Recurrent 3D Object Detector for Infrastructure Perception
- 年份：2025；日期：2025-07-22；引用数（OpenAlex）：4；类型：conference-paper
- 作者：Xiaohai Li, Jieyao Zhang, Jiaming Gu, Xiaoyuan Lu, Liang Zhang
- 来源：Lecture notes in computer science；链接：https://doi.org/10.1007/978-981-96-6594-5_20
- 命中检索式：roadside camera BEV 3D object detection

### Seeing is Deceiving: Mirror-Based LiDAR Spoofing for Autonomous Vehicle Deception
- 年份：2025；日期：2025-09-21；引用数（OpenAlex）：4；类型：preprint
- 作者：Selma Yahia, Ildi Alla, Mohan, Girija Bangalore, Rau, Daniel, Mridula Singh, Valéria Loscrì
- 来源：arXiv；链接：http://arxiv.org/abs/2509.17253
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Autonomous vehicles (AVs) rely heavily on LiDAR sensors for accurate 3D perception. We show a novel class of low-cost, passive LiDAR spoofing attacks that exploit mirror-like surfaces to inject or remove objects from an AV's perception. Using planar mirrors to redirect LiDAR beams, these attacks require no electronics or custom fabrication and can be deployed in real settings. We define two adversarial goals: Object Addition Attacks (OAA), which create phantom obstacles, and Object Removal Attacks (ORA), which conceal real hazards. We develop geometric optics models, validate them with controlled outdoor experiments using a commercial LiDAR and an Autoware-equipped vehicle, and implement a C

### PDDepth: Pose Decoupled Monocular Depth Estimation for Roadside Perception System
- 年份：2025；日期：2025-02-13；引用数（OpenAlex）：4；类型：article
- 作者：Huanan Wang, Xinyu Zhang, Zhengxian Chen, Jun Li, Huaping Liu
- 来源：IEEE Transactions on Circuits and Systems for Video Technology；链接：https://doi.org/10.1109/tcsvt.2025.3541313
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Accurate depth information is crucial for roadside perception in Cooperative Vehicle Infrastructure Systems. Beyond existing radar and LiDAR solutions, monocular depth estimation using surveillance cameras is emerging as a superior approach due to its cost-effectiveness and dense depth output. Unlike onboard cameras, roadside cameras are relatively fixed in position. Many existing monocular depth estimation methods, which do not independently model camera pose, tend to overfit to training data and produce suboptimal results when confronted with slight variations in camera poses, which may be caused by external forces within the same camera or across different cameras. To address this issue, 

### AI - DRIVEN ADAPTIVE TRAFFIC SIGNAL OPTIMIZATION SYSTEM WITH EMERGENCY VEHICLE
- 年份：2025；日期：2025-01-01；引用数（OpenAlex）：4；类型：article
- 作者：Mrs. A. Mohanadevi, M. Poornika, R. Keerthana
- 来源：International Journal of Engineering Applied Sciences and Technology；链接：https://doi.org/10.33564/ijeast.2025.v09i09.006
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：The AI Enhanced Adaptive Traffic Flow Management System is able to adjust traffic signal timings based on the real-time traffic situation. The system uses computer vision and deep learning technologies, specifically YOLO (You Only Look Once) vehicle detection, in live streaming videos from traffic cameras to determine traffic volume. In order to improve traffic control effectiveness and reduce delays, the system adjusts the green signal time based on the density of cars in the monitored area. Standard traffic control systems use fixed timers for traffic lights, so the flow of traffic is not as efficient as it could be.The method adjusts the green signal period based on the number of vehicles

### Synthesizing perceived trajectory for placing cooperative roadside LiDAR: A hybrid simulation-deep learning framework
- 年份：2025；日期：2025-11-25；引用数（OpenAlex）：4；类型：article
- 作者：Yang Ma, Yubing Zheng, Yang Liu, Zhongxiang Feng, Said M. Easa, Yiik Diew Wong
- 来源：Transportation Research Part C Emerging Technologies；链接：https://doi.org/10.1016/j.trc.2025.105473
- 命中检索式：traffic digital twin roadside perception world model

### Training-Free Late Fusion across Geometry and BEV for Edge-Deployable LiDAR–Camera 3D Perception
- 年份：2025；日期：2025-12-03；引用数（OpenAlex）：3；类型：conference-paper
- 作者：Y Zhang, Sidi Lu
- 来源：ACM/IEEE Symposium on Edge Computing (SEC)；链接：https://doi.org/10.1145/3769102.3774641
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Autonomous driving depends on accurate and reliable 3D perception, and LiDAR-camera fusion is central to that goal. However, most multisensor fusion pipelines limit portability and hinder real-world deployment. To understand the strengths of dominant LiDAR-camera fusion paradigms compared to single-sensor perception, we present a unified benchmark comparing three representative 3D perception pipelines: CenterPoint (LiDAR only), a geometry-level fusion model (MVP) that injects image cues into point space, and a bird's-eye view (BEV)-level fusion model (BEV-Fusion) that aggregates multimodal features in BEV. We further propose a training-free late fusion module that applies consensus and de-no

### Vehicle Counting and Classification from a traffic scene
- 年份：2025；日期：2025-05-06；引用数（OpenAlex）：3；类型：article
- 作者：M. Pancharatnam
- 来源：REST Journal on Data Analytics and Artificial Intelligence；链接：https://doi.org/10.46632/jdaai/4/1/76
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：The detection and tracking approach is as follows. The moving vehicles are first extracted from the traffic scene by applying the adoptive background subtraction technique. After the background subtraction, using threshold and median filters, isolated image blobs are identified as individual vehicles. The preliminary results show that the developed system can efficiently and reliably track vehicles when unobstructed view of the traffic scene can be obtained. For optimal camera calibration, an accuracy better than 80% in counting vehicles was observed. The present system performs better with video data in which the vehicles are moving away from the camera compared to the video data in which t

### Research on Multi-Target Detection and Tracking of Intelligent Vehicles in Complex Traffic Environments Based on Deep Learning Theory
- 年份：2025；日期：2025-06-11；引用数（OpenAlex）：3；类型：article
- 作者：Xuewen Chen, Shilong Yan, Chenxi Xia
- 来源：World Electric Vehicle Journal；链接：https://doi.org/10.3390/wevj16060325
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：To address the issues of missed detections and false detections of small target missed detections caused by dense occlusion in complex traffic environments, a non-maximum suppression method, Bot-NMS, is proposed to achieve accurate prediction and localization of occluded targets. In the backbone network of YOLOv7, the Ghost module, the ECA attention mechanism, and the multi-scale feature detection structure are introduced to enhance the network’s capacity to learn small target features. The SCSTD and KITTI datasets were used to train and test the improved YOLOv7 target detection network model. The results demonstrate that the improved YOLOv7 method significantly enhances the recall rate and 

### UrbanTwin: Building High-Fidelity Digital Twins for Sim2Real LiDAR Perception and Evaluation
- 年份：2025；日期：2025-09-03；引用数（OpenAlex）：3；类型：preprint
- 作者：Shahbaz, Muhammad, Shaurya Agarwal
- 来源：arXiv；链接：http://arxiv.org/abs/2509.02903
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：LiDAR-based perception in intelligent transportation systems (ITS) relies on deep neural networks trained with large-scale labeled datasets. However, creating such datasets is expensive, time-consuming, and labor-intensive, limiting the scalability of perception systems. Sim2Real learning offers a scalable alternative, but its success depends on the simulation's fidelity to real-world environments, dynamics, and sensors. This tutorial introduces a reproducible workflow for building high-fidelity digital twins (HiFi DTs) to generate realistic synthetic datasets. We outline practical steps for modeling static geometry, road infrastructure, and dynamic traffic using open-source resources such a

### Modeling the Effects of Speed and Red-Light Cameras and Traffic Signal Countdown Timers at Pre-Timed Controlled Intersections on Traffic Flow
- 年份：2025；日期：2025-08-15；引用数（OpenAlex）：2；类型：article
- 作者：Omar Almutairi, Muhammad Imran Khan
- 来源：Mathematics；链接：https://doi.org/10.3390/math13162615
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：In this study, the effects of speed and red-light cameras (SRLCs) and traffic signal countdown timers (TSCTs) on the operation of pre-timed signalized intersections were studied through startup lost times (SLTs) and saturation time headways (STHs). The study used the beanplots package version 1.3.1 in R statistical software to graph and find the first STH that occurred in a queue. Then, one-way analysis of variance was used twice to explore the effects of the separate and joint use of SRLCs and TSCTs on the operation of pre-timed signalized intersections. The results show that SRLC use does not have a significant direct impact on the operation of pre-timed signalized intersections, but SRLC 

### Traffic flow optimization in smart cities using queueing theory and dynamical system analysis
- 年份：2025；日期：2025-01-01；引用数（OpenAlex）：2；类型：article
- 作者：Shraddha Gendlal Vaidya, Sulakshana Sagar Malwade, Vivek Deshpande, Saurabh Bhattacharya, Sagar V. Joshi, Ramesh Adireddy
- 来源：Journal of Information and Optimization Sciences；链接：https://doi.org/10.47974/jios-1992
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Controlling urban traffic flow is very essential in smart city design; so, advanced analytical tools are needed to lower congestion and increase mobility. This work explores the use of dynamical system analysis along with queuing theory to maximize traffic flow in smart cities. We expand a mathematical version combining dynamical system analysis to assess the responsiveness and stability of traffic systems beneath distinctive conditions with queuing concept to control the stochastic nature of site visitors glide. Several simulations illustrate how nicely our approach predicts visitor’s patterns and optimize signal timings, therefore lowering wait times and raising universal visitors’ through

### Design and Evaluation of Optimization Algorithms for Adaptive Traffic Signal Control and Scalable Simulation of Large-Scale Traffic Networks
- 年份：2025；日期：2025-08-27；引用数（OpenAlex）：2；类型：article
- 作者：Jared Nyaberi Bosire, Bulinda Vincent Major, Obogi Robert Karieko, Abraham Osogo Nyakebogo
- 来源：Earthline Journal of Mathematical Sciences；链接：https://doi.org/10.34198/ejms.15525.889903
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：This study presents the design, implementation, and performance evaluation of optimization algorithms for adaptive traffic signal control within the context of large-scale traffic network simulation. The rapid urbanization and increasing vehicle density demand intelligent traffic management systems that can adapt in real-time to fluctuating traffic conditions. To address this challenge, we propose a set of model-driven optimization techniques aimed at minimizing delays, reducing congestion, and improving traffic throughput by dynamically adjusting signal timings based on prevailing traffic states. The core framework integrates adaptive signal control logic with scalable simulation methodolog

### Dispersion Adaptive Convolution: Robust Multi-Modal 3D Object Detection by Incorporating Sensor Characteristics
- 年份：2025；日期：2025-03-03；引用数（OpenAlex）：1；类型：article
- 作者：Yaqing Chen, Huaming Wang
- 来源：Journal of Circuits Systems and Computers；链接：https://doi.org/10.1142/s0218126625501336
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Multi-modal three-dimensional (3D) roadside object detection is a challenging yet critical topic for Vehicle-Infrastructure Cooperated Autonomous Driving (VICAD). Recently, the Birds-Eye View (BEV) framework has emerged as a promising solution. However, current approaches that process BEV features with isotropic convolutions fail to account for the error characteristics of sensors, leading to inefficiency and instability in disturbed scenarios. This paper addresses this issue by developing the Sensor Characteristics Adaptive Bird’s Eye View (SCA-BEV), a simple yet effective roadside 3D object detection framework based on improved deformable convolution and anisotropic attention mechanism. Sp

### Edge Assisted Multi-Camera Vehicle Tracking Framework for Real-Time and Scalable Deployment
- 年份：2025；日期：2025-11-17；引用数（OpenAlex）：1；类型：preprint
- 作者：Lin, Yuqiang, Lockyer, Sam, Zhang, Shucheng, Stanek, Florian, Zarbock, Markus, Evans, Adrian, Wenbin Li, Wang, Yinhai
- 来源：arXiv；链接：https://arxiv.org/abs/2511.13904
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Cameras are a core sensing modality in modern intelligent transportation systems (ITS), providing rich visual information on road-user activities. Multi-Camera Vehicle Tracking (MCVT) uses this data to reconstruct vehicle trajectories across camera networks, supporting applications such as traffic flow prediction and optimisation. However, most existing MCVT studies emphasise tracking accuracy while paying limited attention to real-time performance and scalability, both essential for real-world and city-scale deployment. To address this gap, we propose Edge-Assisted, Scalable and Efficient MCVT (EASE-MCVT), a distributed edge--server framework designed for real-time throughput and scalable o

### A centroid-based algorithm for measuring and tracking vehicle speed from a monocular camera using the YOLOv8 object detector
- 年份：2025；日期：2025-10-01；引用数（OpenAlex）：1；类型：article
- 作者：Pankaj Kumar Gautam, Sanjeev Kumar
- 来源：Indonesian Journal of Electrical Engineering and Computer Science；链接：https://doi.org/10.11591/ijeecs.v40.i1.pp437-449
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Accurate real-time vehicle speed measurement is crucial for enhancing road safety and advance intelligent transportation systems (ITS). This paper proposes a centroid-based tracking algorithm that integrates YOLOv8, a state-of-the-art object detector, with DeepSORT for robust multi-object tracking. By leveraging YOLOv8’s anchor-free detection and DeepSORT’s appearance-based association, the proposed method effectively mitigates occlusions and minimizes identity switches. Evaluations on the VS13 benchmark dataset reveal a 2–5% improvement in measurement accuracy as compared to existing solutions, while maintaining real-time performance at 30 FPS. The method demonstrates consistent reliability

### Weak-Cue Mixed Similarity Matrix and Boundary Expansion Clustering for Multi-Target Multi-Camera Tracking Systems in Highway Scenarios
- 年份：2025；日期：2025-05-07；引用数（OpenAlex）：1；类型：article
- 作者：Sixian Chan, Shenghao Ni, Zheng Wang, Yuan Yao, Jie Hu, Xiaoxiang Chen, Suqiang Li
- 来源：Electronics；链接：https://doi.org/10.3390/electronics14091896
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：In highway scenarios, factors such as high-speed vehicle movement, lighting conditions, and positional changes significantly affect the quality of trajectories in multi-object tracking. This, in turn, impacts the trajectory clustering process within the multi-target multi-camera tracking (MTMCT) system. To address this challenge, we present the weak-cue mixed similarity matrix and boundary expansion clustering (WCBE) MTMCT system. First, the weak-cue mixed similarity matrix (WCMSM) enhances the original trajectory features by incorporating weak cues. Then, considering the practical scene and incorporating richer information, the boundary expansion clustering (BEC) algorithm improves trajecto

### MSMFAM-VoxelNeXt: LiDAR-Camera Fusion for Highway Traffic Perception
- 年份：2025；日期：2025-09-06；引用数（OpenAlex）：1；类型：article
- 作者：Zhang, Chunsheng, Liu, Bibo, Wang, Changwei
- 来源：Tehnicki vjesnik - Technical Gazette；链接：https://doi.org/10.17559/tv-20240730001888
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Roadside perception is critical for intelligent transportation systems, but faces challenges in sensor fusion and data processing.This paper proposes an enhanced perception scheme integrating LiDAR and camera data.We introduce a multi-scale multi-feature attention module (MSMFAM) to enrich voxel features, addressing issues of voxel size and semantic information extraction.Point cloud levelling and data simulation augmentation techniques improve detection accuracy across varying sensor heights.Our fusion algorithm combines LiDAR and image results with elliptical matching for enhanced target detection and classification.Experimental results show significant improvements over baseline algorithm

### Smart Traffic Signal with Emergency Response Optimization
- 年份：2025；日期：2025-10-04；引用数（OpenAlex）：1；类型：book-chapter
- 作者：Khan Mohammad Moin, Antuley Aman Siraj, Khalife Abdul Sami, Khan Mohd Irfan, Tabassum Maktum
- 来源：Advances in intelligent systems research/Advances in Intelligent Systems Research；链接：https://doi.org/10.2991/978-94-6463-852-3_27
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：This integrated smart traffic signal and emergency response optimization system increases the efficiency of urban traffic and also reduces emergency response time. Every signal has two Artificial Intelligence models powered by YOLO for detecting accidents and counting vehicles during the red phases of the traffic signal. Based on vehicle counts, adaptive traffic control is done by making dynamic green-signal timing through Webster’s formula. The computed timings are stored and managed in the server, which enables the real-time update and persistence of the data. Two applications are designed that support the entire workflow of the system. The first allows users to call for ambulances, wherea

### Evaluation of traffic signals for daily traffic pattern
- 年份：2025；日期：2025-07-11；引用数（OpenAlex）：1；类型：article
- 作者：Mohammad Shokrolah Shirazi, Hung–Fu Chang
- 来源：Journal of Smart Cities and Society；链接：https://doi.org/10.1177/27723577251356791
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：The turning movement count (TMC) data is crucial for traffic signal design, intersection planning, and congestion analysis. This work proposes three methods called dynamic, static, and hybrid configuration for TMC-based traffic signals. A vision-based tracking system is developed to estimate the TMC of six intersections in Las Vegas using traffic cameras. The intersection design, route, and signal configuration files with compatible formats are synthesized and imported into simulation of urban mobility (SUMO) for signal evaluation with realistic data. Four intersections show better performance for dynamic signal timing configuration, and the other two with lower performance have a lower rati

### Traffic Optimization Through Waiting Prediction and Evolutive Algorithms.
- 年份：2025；日期：2025-06-01；引用数（OpenAlex）：1；类型：article
- 作者：Francisco García, Helena Hernández, María N. Moreno García, Juan F. De Paz, Vivian F. López, Javier Bajo
- 来源：International Journal of Interactive Multimedia and Artificial Intelligence；链接：https://doi.org/10.9781/ijimai.2023.12.001
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Traffic optimization systems require optimization procedures to optimize traffic light timing settings in order to improve pedestrian and vehicle mobility. Traffic simulators allow obtaining accurate estimates of traffic behavior by applying different timing configurations, but require considerable computational time to perform validation tests. For this reason, this project proposes the development of traffic optimizations based on the estimation of vehicle waiting times through the use of different prediction techniques and the use of this estimation to subsequently apply evolutionary algorithms that allow the optimizations to be carried out. The combination of these two techniques leads t

### Roadside 3D Object Detection Enhanced by Spatial Location for Intelligent Traffic System
- 年份：2025；日期：2025-12-17；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Si Xu, Hongjuan Zhang, Zhenqiang Ma, Disheng Zhange, Zhibo Zhao, Bijun Li
- 来源：Ubiquitous Positioning, Indoor Navigation, and Location Based Service；链接：https://doi.org/10.1109/upinlbs68186.2025.11468422
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：With the development of BDS high-precision positioning technology, Intelligent Transportation Systems (ITS) have achieved centimeter-level positioning, but vehicles in traffic scenarios do not possess active positioning capabilities and require roadside systems for auxiliary positioning. Recently, roadside BEV-based 3D object detection technology has achieved significant progress and is widely applied in positioning and navigation, autonomous driving, and other fields, which provides the foundation for auxiliary positioning. However, large sensing ranges from the roadside result in sparse BEV features for foreground objects, which easily leads to missing detections of objects at the BEV leve

### Enhancing Roadside 3D Detection with Height-Depth Fusion in Camera-Only Collaborative Perception
- 年份：2025；日期：2025-11-28；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Zichen Chao, Anning Hu, Changhao Yu, Zhiheng Tu, Weitao Wu
- 来源：International Conference on Mechanical Engineering, Intelligent Manufacturing, and Automation Technology (MEMAT)；链接：https://doi.org/10.1109/memat68155.2025.11433945
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Roadside cameras, with their fixed positions and broad coverage, offer stable and scalable infrastructure for 3D object detection in road traffic automation and autonomous driving systems. As intelligent driving technology rapidly advances in the broader automation domain, the demand for accurate infrastructure-based perception is increasing. However, single-view roadside 3D detection suffers from limited spatial context and BEV projection distortion, especially for distant or occluded objects, and prior methods that refine projection geometry remain constrained by the depth ambiguity of monocular perception. To address these challenges, we propose RoCo-HD, the first collaborative roadside 3

### BEVFog: Enhancing Vision-Based Roadside 3D Object Detection Robustness Under Foggy Conditions
- 年份：2025；日期：2025-10-21；引用数（OpenAlex）：0；类型：book-chapter
- 作者：Gaoyuan Miao, Wentong Li, Rong Quan, Jie Qin
- 来源：Frontiers in artificial intelligence and applications；链接：https://doi.org/10.3233/faia251235
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Roadside cameras play a crucial role in extending the perception range of intelligent transportation infrastructures, offering a cost-effective means for long-range 3D object detection. However, under foggy conditions, the visibility degradation severely diminishes the performance of vision-based roadside perception systems, as reduced contrast and distorted monocular cues impair bird’s-eye-view (BEV) depth estimation. To address this critical challenge, we propose BEVFog, a novel end-to-end framework that simultaneously restores fog-degraded semantic features and leverages fog density as an auxiliary depth prior to enhance detection robustness. BEVFog integrates two key components: a lightw

### IROAM: Improving Roadside Monocular 3D Object Detection Learning from Autonomous Vehicle Data Domain
- 年份：2025；日期：2025-05-19；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Zhe Wang, Xiaoliang Huo, Siqi Fan, Jingjing Liu, Ya-Qin Zhang, Yan Wang
- 来源：Proceedings - IEEE International Conference on Robotics and Automation/Proceedings；链接：https://doi.org/10.1109/icra55743.2025.11127814
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：In autonomous driving, The perception capabilities of the ego-vehicle can be improved with roadside sensors, which can provide a holistic view of the environment. However, existing monocular detection methods designed for vehicle cameras are not suitable for roadside cameras due to viewpoint domain gaps. To bridge this gap and Improve ROAdside Monocular 3D object detection, we propose IROAM, a semantic-geometry decoupled contrastive learning framework, which takes vehicle-side and roadside data as input simultaneously. IROAM has two significant modules. In-Domain Query Interaction module utilizes a transformer to learn content and depth information for each domain and outputs object queries.

### Survey Paper on Smart Vehicle Safety System.
- 年份：2025；日期：2025-04-01；引用数（OpenAlex）：0；类型：article
- 作者：Premkumar Chithaluru, Madas Aryan, Vadanapalle Reshma
- 来源：International Journal of Research Publication and Reviews；链接：https://doi.org/10.55248/gengpi.6.0425.14120
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：This paper presents an innovative approach to enhancing vehicular safety through the development of a weather-aware car speed control system.The system utilizes advanced sensors to detect adverse weather conditions, such as fog, and dynamically adjusts the vehicle's speed to ensure compliance with safe thresh-olds.It incorporates GPS tracking for location monitoring, accident coverage for emergency response, and proximity sensors leveraging ultrasonic or LiDAR technology to measure the distance to nearby vehicles.The proximity-based mechanism dynamically adjusts the speed and braking system, preventing colli-sions and maintaining safe driving conditions.By integrating these technologies, the

### Matching RFID and image‐based vehicle identification data to detect illegal road use
- 年份：2025；日期：2025-01-01；引用数（OpenAlex）：0；类型：dissertation
- 作者：MS Fiorita
- 来源：Boloka Institutional Repository (North-west University)；链接：http://hdl.handle.net/10394/46499
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Dissertation, Master of Engineering in Computer and Electronic Engineering, North-West University, 2025

### Finding Stolen Vehicles Using Traffic Cameras
- 年份：2025；日期：2025-05-31；引用数（OpenAlex）：0；类型：article
- 作者：Karthikeyan R
- 来源：International Journal for Research in Applied Science and Engineering Technology；链接：https://doi.org/10.22214/ijraset.2025.71285
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：A modern tracking system based on traffic cameras will be detailed in this document to improve vehicle theft recovery rates particularly during plate obscuring or removal situations. The standard stolen vehicle detection system experiencing difficulties with license plate recognition relies primarily on Automatic License Plate Recognition (ALPR). The proposed system connects ALPR technology with contemporary machine learning and computer vision features to enable detections of vehicles by model-specific attributes like vehicle shape and color type. lượt động cơ yếu tố dissipation from a wide network of traffic cameras enables the system to provide instant location updates to law enforcement 

### Multi-camera multi-person tracking with DeepSORT and MySQL
- 年份：2025；日期：2025-05-01；引用数（OpenAlex）：0；类型：article
- 作者：Shashank Horakodige Raghavendra, Yashasvi Sorapalli, Nehashri Poojar S. V., Hrithik Maddirala, Ramakanth Kumar P., Azra Nasreen, Neeta Trivedi, Ashish Agarwal
- 来源：Indonesian Journal of Electrical Engineering and Computer Science；链接：https://doi.org/10.11591/ijeecs.v38.i2.pp997-1009
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Multi-camera multi-object tracking refers to the process of simultaneously tracking numerous objects using a network of connected cameras. Constructing an accurate depiction of an object’s movements requires the analysis of video data from many camera feeds, detection of items of interest, and their association across various camera perspectives. The objective is to accurately estimate the trajectories of the objects as they navigate through a monitored area. It has several uses, including surveillance, robotics, self-driving cars, and augmented reality. The current version of an object tracking algorithm, DeepSORT, doesn’t account for errors caused by occlusion or implementation of multiple

### Multi-Step Object Re-Identification on Edge Devices: A Pipeline for Vehicle Re-Identification
- 年份：2025；日期：2025-12-23；引用数（OpenAlex）：0；类型：book-chapter
- 作者：Tomass Zutis, Peteris Racinskis, Anzelika Bureka, Jānis Judvaitis, Jānis Ārents, Modris Greitāns
- 来源：River Publishers eBooks；链接：https://doi.org/10.1201/9788743808862-11
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：In modem computer vision tasks, the ability to identify and track objects across different scenes and environments has become important for numerous applications, especially in transportation. Inspired by this need, we propose a method that leverages a multi-step process focused on extracting and using object features for object re-identification. The proposed pipeline includes the following steps: detecting an object, converting its features into a vector embedding, storing this embedding in a vector database, and then querying the database to find the same or similar objects based on their feature embeddings. This approach enables us to identify the same object across different images or c

### A Unified Framework for Camera-based Automated Traffic Analysis in Unstructured Environments
- 年份：2025；日期：2025-11-18；引用数（OpenAlex）：0；类型：article
- 作者：Vivek Kumar Paswan, Ayesha Choudhary
- 来源：International Journal of Computer Applications；链接：https://doi.org/10.5120/ijca2025925968
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：In this paper, we propose a camera-based unified framework for automated traffic analysis in unstructured environments.The proposed framework utilizes computer vision and deep learning-based algorithms on the camera feed of an infrastructure camera observing a traffic scene.Detection and tracking of vehicles infer information regarding their spatial position over time.This information is further utilized to perform crucial tasks such as class-wise and direction-wise vehicle detection and counting, traffic density and volume estimation, and the detection of wrongly parked vehicles as well as wrong-side driving.The experimentation leverages an real-world traffic dataset of an unstructured driv

### TRACER: Efficient Object Re-Identification in Networked Cameras through Adaptive Query Processing
- 年份：2025；日期：2025-07-13；引用数（OpenAlex）：0；类型：preprint
- 作者：Pramod Chunduri, Yao Lu, Joy James Prabhu Arulraj
- 来源：arXiv；链接：http://arxiv.org/abs/2507.09448
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Efficiently re-identifying and tracking objects across a network of cameras is crucial for applications like traffic surveillance. Spatula is the state-of-the-art video database management system (VDBMS) for processing Re-ID queries. However, it suffers from two limitations. Its spatio-temporal filtering scheme has limited accuracy on large camera networks due to localized camera history. It is not suitable for critical video analytics applications that require high recall due to a lack of support for adaptive query processing. In this paper, we present Tracer, a novel VDBMS for efficiently processing Re-ID queries using an adaptive query processing framework. Tracer selects the optimal came

### The TEDDY Framework: An Efficient Framework for Target Tracking Using Edge-Based Distributed Smart Cameras with Dynamic Camera Selection
- 年份：2025；日期：2025-03-12；引用数（OpenAlex）：0；类型：article
- 作者：Jaemin Yang, Jongwoo Lee, Ilju Lee, Yaesop Lee
- 来源：Applied Sciences；链接：https://doi.org/10.3390/app15063052
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Multi-camera target tracking is a critical technology for continuous monitoring in large-scale environments, with applications in smart cities, security surveillance, and emergency response. However, existing tracking systems often suffer from high computational costs and energy inefficiencies, particularly in resource-constrained edge computing environments. Traditional methods typically rely on static or heuristic-based camera selection, leading to redundant computations and suboptimal resource allocation. This paper introduces a novel framework for efficient single-target tracking using edge-based distributed smart cameras with dynamic camera selection. The proposed framework employs cont

### Roadside 3-D Extended Object Tracking by Fusing Sparse Radar Points and Pixel Keypoints
- 年份：2025；日期：2025-05-21；引用数（OpenAlex）：0；类型：article
- 作者：Jiayin Deng, Zhiqun Hu, Yuxuan Xia, Zhaoming Lu, Xiangming Wen
- 来源：IEEE Sensors Journal；链接：https://doi.org/10.1109/jsen.2025.3570470
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Roadside perception is a key component in intelligent transportation systems. In this paper, we present a novel three-dimensional (3D) extended object tracking (EOT) method, which simultaneously estimates the object kinematics and extent state, in roadside perception using both the radar and camera data. Because of the influence of sensor viewing angle and limited angle resolution, radar measurements from objects are sparse and non-uniformly distributed, leading to inaccuracies in object extent and position estimation. To address this problem, we present a novel spherical Gaussian function weighted Gaussian mixture model. This model assumes that radar measurements originate from a series of 

### Adaptive and Intelligent Urban Traffic Control: An Integrated Framework Combining Swarm Reinforcement Learning, Fuzzy Logic, and Sensor-driven Rerouting for Resilient Expressway Management
- 年份：2025；日期：2025-11-30；引用数（OpenAlex）：0；类型：article
- 作者：Maya Thompson
- 来源：European International Journal of Multidisciplinary Research and Management Studies；链接：https://eipublication.com/index.php/eijmrms/article/view/3628
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：This paper presents an integrated, theoretically grounded framework for adaptive urban traffic control that synthesizes swarm reinforcement learning, fuzzy logic control, wireless sensor network inputs, and dynamic vehicle rerouting to reduce incident frequency and congestion on urban expressways. The proposed approach is motivated by empirical findings that environmental and traffic conditions significantly influence incident occurrence on expressways (Zhanga, Chen & Tu, 2013), and by converging literature showing the promise of multi-agent reinforcement learning for coordinated signal control (Tahifa, Boumhidi & Yahyaouy, 2015), and fuzzy/neuro-fuzzy strategies for isolated intersection ma

### A Review of Techniques, Indicators and Devices for Traffic Congestion Monitoring
- 年份：2025；日期：2025-12-20；引用数（OpenAlex）：0；类型：article
- 作者：Shahad mahmood Khalil, Hamid Ahmed Awad, Hasan Mosa Al-Mosawe
- 来源：Al-Nahrain Journal for Engineering Sciences；链接：https://doi.org/10.29194/njes.28040622
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Road transport undeniably constitutes the predominant mechanism for facilitating the transportation of both goods and individuals on a global scale, serving as an essential backbone for economic and social interactions across diverse regions and cultures. The noticeable decrease in the flow of vehicles, which can be attributed to a plethora of internal and external factors, with a particular emphasis on the phenomenon of congestion, has profound implications that significantly influence fuel consumption rates, contribute to pollution associated with emissions, adversely affect the health and well-being of bystanders, and culminate in a considerable loss of time for individuals navigating the

### Optimizing traffic lights at unbalanced intersections using deep reinforcement learning
- 年份：2025；日期：2025-08-01；引用数（OpenAlex）：0；类型：article
- 作者：Duman Care Khrisne, Made Sudarma, Ida Ayu Dwi Giriantari, Dewa Made Wiharta
- 来源：IAES International Journal of Artificial Intelligence；链接：https://doi.org/10.11591/ijai.v14.i4.pp2991-3002
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Unbalanced intersectional traffic flow increases vehicle delays, fuel consumption, and pollution. This study investigates the application of deep reinforcement learning (DRL) to optimize traffic signal timing at the Pamelisan intersection in Denpasar, Indonesia. Real-world traffic data were incorporated into a SUMO microsimulation environment to train DRL agents using the deep Q-network (DQN) algorithm. Experimental results show that DRL-based optimization reduced the average vehicle waiting time from 594.49 seconds (static control) to 169.44 seconds and 173.10 seconds for agents trained without and with noise, respectively. The average vehicle speed remained stable at 5.6–5.97 m/s across al

### Optimization of Urban Traffic Flow: Capacity Analysis and Signal Timing Design at Pulchowk–Narayangadh
- 年份：2025；日期：2025-12-01；引用数（OpenAlex）：0；类型：preprint
- 作者：Anurodh Subedi, Jung K.C. Kushal, Ramesh Baral, Nirmal Pokhrel, Amrit Poudel, Kapil Chhetri, Niraj Bohora
- 来源：Research Square；链接：https://doi.org/10.21203/rs.3.rs-8196075/v1
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：This study presents a comprehensive capacity analysis and signal timing design for the Pulchowk–Narayangadh intersection, a vital and heavily congested junction connecting key areas such as Gaidakot, Aaptari, Shahid Chowk, and Newroad in Chitwan, Nepal. Selected for its high traffic volumes and geometric complexity, this intersection typifies the challenges faced by many unsignalized intersections across the country. Using methodologies from the Indian Highway Capacity Manual (Indo-HCM, 2010) and the Indonesian Highway Capacity Manual (IHCM), peak-hour manual traffic counts were analyzed to assess current conditions and determine the Level of Service (LOS) following IHCM standards. Signal ti

### Integration of a Real-time Traffic State Estimation and a Decentralized Game-Theoretic Traffic Signal Controller
- 年份：2025；日期：2025-01-01；引用数（OpenAlex）：0；类型：article
- 作者：Amr Shafik, Hesham A. Rakha
- 来源：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/86632
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：The report presents an integrated approach to adaptive traffic signal control by combining advanced traffic state estimation and adaptive optimization techniques. A two-stage adaptive Kalman filter (KF) algorithm is proposed to estimate turning movements and refine upstream density and queue sizes using probe vehicle data and detector measurements. Tested on data from Orlando, the method improves estimation accuracy significantly—reducing turning movement estimation error by up to 50% and queue size errors by 32.8%. The estimation algorithm is then integrated with a Decentralized Nash-Bargaining (DNB) traffic signal controller to optimize signal timings, even with incomplete vehicle trajecto

### Research on the Optimisation Method of Intersection Signal Phase Duration Based on Dynamic Traffic Demand
- 年份：2025；日期：2025-07-01；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Tianci Wang
- 来源：Academic Conferences Series；链接：https://doi.org/10.62381/acs.fssd2025.47
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：With the acceleration of urbanisation and the growth of motor vehicle ownership, the problem of traffic congestion at intersections is becoming more and more prominent, and the traditional traffic signal timing scheme is difficult to cope with the dynamic fluctuation of traffic flow and other complex situations. This paper focuses on the integration of intelligent transportation system and artificial intelligence technology, and aims to solve the traffic signal timing optimisation problem by establishing a real-time evaluation and prediction model. The research includes constructing a dynamic timing optimisation model based on real-time traffic flow, developing intelligent regulation algorit

### Battle of the YOLOs - Augmenting and Benchmarking Fisheye Camera YOLO Models for Traffic Intersection Object Detection
- 年份：2025；日期：2025-11-05；引用数（OpenAlex）：0；类型：article
- 作者：Jacques Fleischer, Julián Domínguez, Artur Kumik, Supriya Nilesh Thakur, Gregor von Laszewski, Sanjay Ranka
- 来源：UF Journal of Undergraduate Research；链接：https://doi.org/10.32473/ufjur.27.139103
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Our data pipeline, which leverages a computer vision model, can ingest fisheye camera footage and compute statistics such as car volume and the near miss rate per intersection. However, accurate metrics are dependent on the model’s class detection accuracy. As new versions of Darknet/YOLO (You Only Look Once) are released and changes to the intersection are completed, the model must be retrained and benchmarked to improve accuracy. We report on a new, integrated process that automates model training from annotation to deployment, producing a YOLOv4 model with 99.10% mAP (mean average precision) across all classes within a fisheye traffic camera environment. The training is containerized and 

### Evaluation and Enhancement of Al-Warda Signalized Intersection Using Traffic Simulation Software
- 年份：2025；日期：2025-06-29；引用数（OpenAlex）：0；类型：article
- 作者：Esraa R. Al-gurah
- 来源：Journal of University of Babylon for Engineering Sciences；链接：https://journalofbabylon.com/index.php/JUBES/article/view/5758
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Urban intersection is essential to the effectiveness of road networks, particularly in regions that are close to important services like government buildings, schools, and hospitals. A crucial intersection with frequent traffic jams and operational inefficiencies is the Al-Warda signalized intersection, which is situated in the center of Samawah city. The intersection still operates at an inadequate Level of Service (LOS F) even with fixed-time traffic lights, indicating the urgent need for action. This study fills this gap by using a simulation-based methodology to assess and enhance the Al-Warda intersection's performance. Two well-known traffic simulation programs are used in the study: V

### A Virtual Method for Assessing Risk Monitoring Performance of Cooperative Roadside Sensing Units at Intersections
- 年份：2025；日期：2025-10-23；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Yubing Zheng, Buyi Zhao, Yang Ma, Zhongxiang Feng
- 来源：COTA International Conference of Transportation Professionals (CICTP)；链接：https://doi.org/10.1061/9780784486269.096
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：The performance of Roadside Sensing Units (RSUs) in monitoring traffic safety risks varies significantly with placements. This study proposes a framework for virtually assessing risk monitoring capabilities of multiple RSUs at intersections. Initially, real-world trajectory data were integrated with a static three-dimensional environment model to reconstruct offline digital twin scenarios. Then, a procedure was established to simulate cooperative trajectory perception under sensing constraints. To overcome the evaluation inefficiency of continuous simulation, a deep neural network (DNN) was employed to generate co-perceived trajectories for any specified RSU placement. A TTC-based cross-entr

### An Auto-Labeling tool for Occupancy Grid and BEV in Autonomous Driving Dataset
- 年份：2025；日期：2025-10-05；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Khean Thye Bea, Yu Chen Yang, Shih Chi Tseng, Chieh-Sheng Huang, Yen-Lin Chen
- 来源：Conference proceedings/Conference proceedings - IEEE International Conference on Systems, Man, and Cybernetics；链接：https://doi.org/10.1109/smc58881.2025.11343566
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Accurate 3D semantic labeling is critical for scene understanding and navigation in autonomous driving systems. However, manual annotation of 3D point clouds is labor-intensive and difficult to scale across diverse environments. To address this challenge, we propose a modular-based automated labeling framework that leverages 2D semantic cues to facilitate 3D scene understanding. The system integrates state-of-the-art models—Grounding DINO, SAM2, YOLOv7, and Generative AI (GAI) —to perform high-quality 2D semantic segmentation, which is then processing into semantic LiDAR point clouds. Afterward, the framework employs multi-frame fusion and static-dynamic scene separation to construct dense 3

### 3D Semantic Occupancy Prediction for Autonomous Driving Using Improved GaussionFormer Models
- 年份：2025；日期：2025-03-26；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Yi-Yang Kuo, Wenhui Chen, Yu‐Chen Lin
- 来源：IIAE International Conference on Industrial Application Engineering (ICIAE)；链接：https://doi.org/10.12792/iciae2025.012
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：3D semantic occupancy prediction is an active research topic in autonomous driving as it offers a superior representation of complex environments compared to traditional detection methods. Unlike conventional approaches limited to predefined objects, occupancy prediction provides a comprehensive environmental representation, enhancing scene understanding. This capability addresses key limitations in object detection, making it critical for robust autonomous systems. However, generating dense, high-resolution 3D maps remains computationally demanding, particularly for real-time applications. This study introduces an improved occupancy model leveraging an efficient feature extraction backbone 

### HintOcc: Enhancing Bev-to-3D Reconstruction in Occupancy Prediction with Spatial-Awareness and Dynamic Class Balancing
- 年份：2025；日期：2025-12-03；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Che-Wei Lee, Yi Chen, Chih-Yuan Hsu, HSIN-Tung Ma, Hsiao Pei-Yung, Li‐Chen Fu
- 来源：International Conference on Digital Image Computing: Techniques and Applications (DICTA)；链接：https://doi.org/10.1109/dicta68720.2025.11302464
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：With the rapid advancement of autonomous driving, 3D perception has become essential for intelligent vehicles. In complex and dynamic traffic scenes, accurate and efficient object detection is critical for ensuring safety. Recent methods leverage bird's-eye view (BEV) representations for their computational efficiency, but lifting 2D BEV features back into 3D voxel space remains a fundamental challenge due to the loss of vertical information during the encoding process. This often leads to degraded reconstruction performance. Additionally, class imbalance in real-world 3D occupancy datasets-where safety-critical classes such as pedestrians and bicycles are severely underrepresented compared 

### A Review of the Development of BEV Perception Algorithms for Autonomous Driving Applications
- 年份：2025；日期：2025-01-01；引用数（OpenAlex）：0；类型：article
- 作者：<p>Wen Su<sup>1</sup>, Guifang Guo<sup>1</sup></p>
- 来源：Academic Journal of Computing & Information Science；链接：https://doi.org/10.25236/ajcis.2025.080704
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：With the advancement of driver assistance technology and intelligent vehicle technology, navigation-assisted driving (NOA) technology has become a popular research and development and commercially sought-after technology hotspot in the automotive industry in order to make driving easier and more convenient when driving on urban roads.NOA is an automated driving technology that enables vehicles to drive on urban roads automatically with the help of high-precision navigation technology and automated driving technology, and its emergence is attributed to the development and progress of BEV technology solutions. The rise of NOA is due to the development and advancement of BEV technology, which c

### End-to-End Autonomous Driving: Challenges and Frontiers
- 年份：2024；日期：2024-07-30；引用数（OpenAlex）：1307；类型：article
- 作者：Li Chen, Penghao Wu, Kashyap Chitta, Bernhard Jaeger, Andreas Geiger, Hongyang Li
- 来源：IEEE Transactions on Pattern Analysis and Machine Intelligence；链接：https://doi.org/10.1109/tpami.2024.3435937
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：The autonomous driving community has witnessed a rapid growth in approaches that embrace an end-to-end algorithm framework, utilizing raw sensor input to generate vehicle motion plans, instead of concentrating on individual tasks such as detection and motion prediction. End-to-end systems, in comparison to modular pipelines, benefit from joint feature optimization for perception and planning. This field has flourished due to the availability of large-scale datasets, closed-loop evaluation, and the increasing need for autonomous driving algorithms to perform effectively in challenging scenarios. In this survey, we provide a comprehensive analysis of more than 270 papers, covering the motivati

### A Survey on Multimodal Large Language Models for Autonomous Driving
- 年份：2024；日期：2024-01-01；引用数（OpenAlex）：794；类型：conference-paper
- 作者：Can Cui, Yunsheng Ma, Xu Cao, Wenqian Ye, Yang Zhou, Kaizhao Liang, Jintai Chen, Juanwu Lu
- 来源：IEEE/CVF Winter Conference on Applications of Computer Vision Workshops (WACVW)；链接：https://doi.org/10.1109/wacvw60836.2024.00106
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：With the emergence of Large Language Models (LLMs) and Vision Foundation Models (VFMs), multimodal AI systems benefiting from large models have the potential to equally perceive the real world, make decisions, and control tools as humans. In recent months, LLMs have shown widespread attention in autonomous driving and map systems. Despite its immense potential, there is still a lack of a comprehensive understanding of key challenges, opportunities, and future endeavors to apply in LLM driving systems. In this paper, we present a systematic investigation in this field. We first introduce the background of Multimodal Large Language Models (MLLMs), the multimodal models development using LLMs, 

### Vision Language Models in Autonomous Driving: A Survey and Outlook
- 年份：2024；日期：2024-05-16；引用数（OpenAlex）：404；类型：article
- 作者：Xingcheng Zhou, Mingyu Liu, Ekim Yurtsever, Bare Luka Žagar, Walter M. X. Zimmer, Hu Cao, Alois Knoll
- 来源：IEEE Transactions on Intelligent Vehicles；链接：https://doi.org/10.1109/tiv.2024.3402136
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：The applications of Vision-Language Models (VLMs) in the field of Autonomous Driving (AD) have attracted widespread attention due to their outstanding performance and the ability to leverage Large Language Models (LLMs). By integrating language data, the driving systems can be able to deeply understand real-world environments, improving driving safety and efficiency. In this work, we present a comprehensive and systematic survey of the advances in language models in this domain, encompassing perception and understanding, navigation and planning, decision-making and control, end-to-end autonomous driving, and data generation. We introduce the mainstream VLM tasks and the commonly utilized met

### OccWorld: Learning a 3D Occupancy World Model for Autonomous Driving
- 年份：2024；日期：2024-10-26；引用数（OpenAlex）：394；类型：conference-paper
- 作者：Wenzhao Zheng, Weiliang Chen, Yuanhui Huang, Borui Zhang, Yueqi Duan, Jiwen Lu
- 来源：Lecture notes in computer science；链接：https://doi.org/10.1007/978-3-031-72624-8_4
- 命中检索式：3D occupancy world model autonomous driving BEV

### Robustness-Aware 3D Object Detection in Autonomous Driving: A Review and Outlook
- 年份：2024；日期：2024-08-16；引用数（OpenAlex）：274；类型：article
- 作者：Ziying Song, Lin Liu, Feiyang Jia, Yadan Luo, Caiyan Jia, Guoxin Zhang, Lei Yang, Li Wang
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2024.3439557
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：In the realm of modern autonomous driving, the perception system is indispensable for accurately assessing the state of the surrounding environment, thereby enabling informed prediction and planning. The key step to this system is related to 3D object detection that utilizes vehicle-mounted sensors such as LiDAR and cameras to identify the size, the category, and the location of nearby objects. Despite the surge in 3D object detection methods aimed at enhancing detection precision and efficiency, there is a gap in the literature that systematically examines their resilience against environmental variations, noise, and weather changes. This study emphasizes the importance of robustness, along

### TUMTraf V2X Cooperative Perception Dataset
- 年份：2024；日期：2024-06-16；引用数（OpenAlex）：240；类型：conference-paper
- 作者：Walter M. X. Zimmer, Gerhard Arya Wardana, Suren Sritharan, Xingcheng Zhou, Rui Song, Alois Knoll
- 来源：IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings；链接：https://doi.org/10.1109/cvpr52733.2024.02139
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Cooperative perception offers several benefits for en-hancing the capabilities of autonomous vehicles and im-proving road safety. Using roadside sensors in addition to onboard sensors increases reliability and extends the sensor range. External sensors offer higher situational awareness for automated vehicles and prevent occlusions. We propose CoopDet3D, a cooperative multi-modal fusion model, and TUMTraf- V2X, a perception dataset, for the cooperative 3D object detection and tracking task. Our dataset contains 2,000 labeled point clouds and 5,000 labeled images from five roadside and four onboard sensors. It includes 30k 3D boxes with track IDs and precise GPS and IMU data. We labeled nine 

### Generalized Predictive Model for Autonomous Driving
- 年份：2024；日期：2024-06-16；引用数（OpenAlex）：236；类型：conference-paper
- 作者：Jiazhi Yang, Shenyuan Gao, Yihang Qiu, Li Chen, Tianyu Li, Bo Dai, Kashyap Chitta, Penghao Wu
- 来源：IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings；链接：https://doi.org/10.1109/cvpr52733.2024.01389
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：In this paper, we introduce the first large-scale video prediction model in the autonomous driving discipline. To eliminate the restriction of high-cost data collection and empower the generalization ability of our model, we ac-quire massive data from the web and pair it with diverse and high-quality text descriptions. The resultant dataset accumulates over 2000 hours of driving videos, spanning areas all over the world with diverse weather conditions and traffic scenarios. Inheriting the merits from recent latent diffusion models, our model, dubbed GenAD, handles the challenging dynamics in driving scenes with novel tem-poral reasoning blocks. We showcase that it can general-ize to various 

### World Models for Autonomous Driving: An Initial Survey
- 年份：2024；日期：2024-05-08；引用数（OpenAlex）：198；类型：article
- 作者：Yanchen Guan, Haicheng Liao, Zhenning Li, Jia Sheng Hu, Runze Yuan, Guohui Zhang, Chengzhong Xu
- 来源：IEEE Transactions on Intelligent Vehicles；链接：https://doi.org/10.1109/tiv.2024.3398357
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：In the rapidly evolving landscape of autonomous driving, the capability to accurately predict future events and assess their implications is paramount for both safety and efficiency, critically aiding the decision-making process. World models have emerged as a transformative approach, enabling autonomous driving systems to synthesize and interpret vast amounts of sensor data, thereby predicting potential future scenarios and compensating for information gaps. This paper provides an initial review of the current state and prospective advancements of world models in autonomous driving, spanning their theoretical underpinnings, practical applications, and ongoing research efforts aimed at overc

### GraphBEV: Towards Robust BEV Feature Alignment for Multi-modal 3D Object Detection
- 年份：2024；日期：2024-10-29；引用数（OpenAlex）：179；类型：conference-paper
- 作者：Ziying Song, Lei Yang, Shaoqing Xu, Lin Liu, Dongyang Xu, Caiyan Jia, Feiyang Jia, Li Wang
- 来源：Lecture notes in computer science；链接：https://doi.org/10.1007/978-3-031-73347-5_20
- 命中检索式：roadside camera BEV 3D object detection

### V2X-Real: A Largs-Scale Dataset for Vehicle-to-Everything Cooperative Perception
- 年份：2024；日期：2024-11-29；引用数（OpenAlex）：178；类型：conference-paper
- 作者：Hao Xiang, Zhaoliang Zheng, Xin Xia, Runsheng Xu, Letian Gao, Zewei Zhou, Xu Han, Xinkai Ji
- 来源：Lecture notes in computer science；链接：https://doi.org/10.1007/978-3-031-72943-0_26
- 命中检索式：roadside cooperative perception camera lidar radar

### DriveWorld: 4D Pre-Trained Scene Understanding via World Models for Autonomous Driving
- 年份：2024；日期：2024-06-16；引用数（OpenAlex）：166；类型：conference-paper
- 作者：Chen Min, Dawei Zhao, Xiao Liang, Jian Cun Zhao, Xinli Xu, Zheng Dong Zhu, Lei Jin, Jianshu Li
- 来源：IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings；链接：https://doi.org/10.1109/cvpr52733.2024.01470
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Vision-centric autonomous driving has recently raised wide attention due to its lower cost. Pretraining is essential for extracting a universal representation. However, current vision-centric pretraining typically relies on either 2D or 3D pre-text tasks, overlooking the temporal characteristics of autonomous driving as a 4D scene understanding task. In this paper, we address this challenge by introducing a world model-based autonomous driving 4D representation learning framework, dubbed DriveWorld, which is capable of pretraining from multi-camera driving videos in a spatiotemporal fashion. Specifically, we propose a Memory State-Space Model for spatiotemporal modelling, which consists of a

### Traffic light optimization with low penetration rate vehicle trajectory data
- 年份：2024；日期：2024-02-20；引用数（OpenAlex）：152；类型：article
- 作者：Xingmin Wang, Zachary Jerome, Zihao Wang, Chenhao Zhang, Shengyin Shen, Vivek Vijaya Kumar, Fan Bai, Paul E. Krajewski
- 来源：Nature Communications；链接：https://doi.org/10.1038/s41467-024-45427-4
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Traffic light optimization is known to be a cost-effective method for reducing congestion and energy consumption in urban areas without changing physical road infrastructure. However, due to the high installation and maintenance costs of vehicle detectors, most intersections are controlled by fixed-time traffic signals that are not regularly optimized. To alleviate traffic congestion at intersections, we present a large-scale traffic signal re-timing system that uses a small percentage of vehicle trajectories as the only input without reliance on any detectors. We develop the probabilistic time-space diagram, which establishes the connection between a stochastic point-queue model and vehicle

### Fully Sparse 3D Occupancy Prediction
- 年份：2024；日期：2024-10-26；引用数（OpenAlex）：151；类型：conference-paper
- 作者：Haisong Liu, Yang Chen, Haiguang Wang, Zetong Yang, Tianyu Li, Jia Zeng, Li Chen, Hongyang Li
- 来源：Lecture notes in computer science；链接：https://doi.org/10.1007/978-3-031-72698-9_4
- 命中检索式：3D occupancy world model autonomous driving BEV

### Copilot4D: Learning Unsupervised World Models for Autonomous Driving via Discrete Diffusion
- 年份：2024；日期：2024-05-31；引用数（OpenAlex）：136；类型：conference-paper
- 作者：Lunjun Zhang, Yuwen Xiong, Ze Yang, Sergio Casas, Hu, Rui, Raquel Urtasun
- 来源：International Conference on Learning Representations；链接：https://proceedings.iclr.cc/paper_files/paper/2024/hash/1d41343cf93afd6456db3d1820ce1a58-Abstract-Conference.html
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Learning world models can teach an agent how the world works in an unsupervised manner. Even though it can be viewed as a special case of sequence modeling, progress for scaling world models on robotic applications such as autonomous driving has been somewhat less rapid than scaling language models with Generative Pre-trained Transformers (GPT). We identify two reasons as major bottlenecks: dealing with complex and unstructured observation space, and having a scalable generative model. Consequently, we propose Copilot4D, a novel world modeling approach that first tokenizes sensor observations with VQVAE, then predicts the future via discrete diffusion. To efficiently decode and denoise token

### Artificial Intelligence-Based Adaptive Traffic Signal Control System: A Comprehensive Review
- 年份：2024；日期：2024-09-30；引用数（OpenAlex）：130；类型：article
- 作者：Anurag Agrahari, Meera M. Dhabu, Parag S Deshpande, Ashish Tiwari, Mogal Aftab Baig, Ankush D. Sawarkar
- 来源：Electronics；链接：https://doi.org/10.3390/electronics13193875
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：The exponential increase in vehicles, quick urbanization, and rising demand for transportation are straining the world’s road infrastructure today. To have a sustainable transportation system with dynamic traffic volume, an Adaptive Traffic Signal Control system (ATSC) should be contemplated to reduce urban traffic congestion and, thus, help reduce the carbon footprints/emissions of greenhouse gases. With dynamic cleave, the ATSC system can adapt the signal timing settings in real-time according to seasonal and short-term variations in traffic demand, enhancing the effectiveness of traffic operations on urban road networks. This paper provides a comprehensive study on the insights, technical

### OccLLaMA: An Occupancy-Language-Action Generative World Model for Autonomous Driving
- 年份：2024；日期：2024-09-05；引用数（OpenAlex）：117；类型：preprint
- 作者：Julong Wei, Yuan, Shanshuai, Pengfei Li, Qingda Hu, Zhongxue Gan, Wenchao Ding
- 来源：arXiv；链接：http://arxiv.org/abs/2409.03272
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：The rise of multi-modal large language models(MLLMs) has spurred their applications in autonomous driving. Recent MLLM-based methods perform action by learning a direct mapping from perception to action, neglecting the dynamics of the world and the relations between action and world dynamics. In contrast, human beings possess world model that enables them to simulate the future states based on 3D internal visual representation and plan actions accordingly. To this end, we propose OccLLaMA, an occupancy-language-action generative world model, which uses semantic occupancy as a general visual representation and unifies vision-language-action(VLA) modalities through an autoregressive model. Spe

### A Survey and Framework of Cooperative Perception: From Heterogeneous Singleton to Hierarchical Cooperation
- 年份：2024；日期：2024-09-30；引用数（OpenAlex）：114；类型：article
- 作者：Zhengwei Bai, Guoyuan Wu, Matthew Barth, Yongkang Liu, Emrah Akin Sisbot, Kentaro Oguchi, Zhitong Huang
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2024.3436012
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Perceiving the environment is one of the most fundamental keys to enabling Cooperative Driving Automation, which is regarded as the revolutionary solution to addressing the safety, mobility, and sustainability issues of contemporary transportation systems. Although an unprecedented evolution is now happening in the area of computer vision for object perception, state-of-the-art perception methods are still struggling with sophisticated real-world traffic environments due to the inevitable physical occlusion and limited receptive field of single-vehicle systems. Based on multiple spatially separated perception nodes, Cooperative Perception (CP) is born to unlock the bottleneck of perception f

### Deep learning based approaches from semantic point clouds to semantic BIM models for heritage digital twin
- 年份：2024；日期：2024-02-21；引用数（OpenAlex）：106；类型：article
- 作者：Xiang Pan, Qing Mei Lin, Siyi Ye, Li Li, Li Guo, Brendan Alexander Harmon
- 来源：Heritage Science；链接：https://doi.org/10.1186/s40494-024-01179-4
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：This study focuses on the application of deep learning for transforming semantic point clouds into semantic Building Information Models (BIM) to create a Heritage Digital Twin, centering on Taoping Village, a site of historical and cultural significance in Sichuan, China. Utilizing advanced technologies such as unmanned aerial vehicles and terrestrial laser scanning, we capture detailed point cloud data of the village. A pivotal element of our methodology is the KP-SG neural network, which exhibits outstanding overall performance, particularly excelling in accurately identifying 11 categories. Among those categories, buildings and vegetation, achieves recognition rates of 81% and 83% respect

### A survey on occupancy perception for autonomous driving: The information fusion perspective
- 年份：2024；日期：2024-09-06；引用数（OpenAlex）：100；类型：article
- 作者：Huaiyuan Xu, Junliang Chen, Shiyu Meng, Yi Wang, Lap‐Pui Chau
- 来源：Information Fusion；链接：https://doi.org/10.1016/j.inffus.2024.102671
- 命中检索式：3D occupancy world model autonomous driving BEV

### Smart Mobility Digital Twin Based Automated Vehicle Navigation System: A Proof of Concept
- 年份：2024；日期：2024-02-21；引用数（OpenAlex）：97；类型：article
- 作者：K. C. Wang, Zongdian Li, Kazuma Nonomura, Tao Yu, Kei Sakaguchi, Omar Hashash, Walid Saad
- 来源：IEEE Transactions on Intelligent Vehicles；链接：https://doi.org/10.1109/tiv.2024.3368109
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Digital twins (DTs) have driven major advancements across various industrial domains over the past two decades. With the rapid advancements in autonomous driving and vehicle-to-everything (V2X) technologies, integrating DTs into vehicular platforms is anticipated to further revolutionize smart mobility systems. In this paper, a new smart mobility DT (SMDT) platform is proposed for the control of connected and automated vehicles (CAVs) over next-generation wireless networks. In particular, the proposed platform enables cloud services to leverage the abilities of DTs to promote the autonomous driving experience. To enhance traffic efficiency and road safety measures, a novel navigation system 

### Cam4DOcc: Benchmark for Camera-Only 4D Occupancy Forecasting in Autonomous Driving Applications
- 年份：2024；日期：2024-06-16；引用数（OpenAlex）：94；类型：conference-paper
- 作者：Junyi Ma, Xieyuanli Chen, Jiawei Huang, Jingyi Xu, Zhen Luo, Jintao Xu, Weihao Gu, Rui Ai
- 来源：IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings；链接：https://doi.org/10.1109/cvpr52733.2024.02030
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Understanding how the surrounding environment changes is crucial for performing downstream tasks safely and reliably in autonomous driving applications. Recent occupancy estimation techniques using only camera images as input can provide dense occupancy representations of large-scale scenes based on the current observation. However, they are mostly limited to representing the current 3D space and do not consider the future state of surrounding objects along the time axis. To extend camera-only occupancy estimation into spatiotemporal prediction, we propose Cam4DOcc, a new benchmark for camera-only 4D occupancy forecasting, evaluating the surrounding scene changes in a near future. We build o

### BEVWorld: A Multimodal World Simulator for Autonomous Driving via Scene-Level BEV Latents
- 年份：2024；日期：2024-07-08；引用数（OpenAlex）：72；类型：preprint
- 作者：Yumeng Zhang, Shi Gong, Kaixin Xiong, Xiaoqing Ye, Li, Xiaofan, Xiao Tan, Wang, Fan, Jizhou Huang
- 来源：arXiv；链接：http://arxiv.org/abs/2407.05679
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：World models have attracted increasing attention in autonomous driving for their ability to forecast potential future scenarios. In this paper, we propose BEVWorld, a novel framework that transforms multimodal sensor inputs into a unified and compact Bird's Eye View (BEV) latent space for holistic environment modeling. The proposed world model consists of two main components: a multi-modal tokenizer and a latent BEV sequence diffusion model. The multi-modal tokenizer first encodes heterogeneous sensory data, and its decoder reconstructs the latent BEV tokens into LiDAR and surround-view image observations via ray-casting rendering in a self-supervised manner. This enables joint modeling and 

### OccGen: Generative Multi-modal 3D Occupancy Prediction for Autonomous Driving
- 年份：2024；日期：2024-11-27；引用数（OpenAlex）：72；类型：conference-paper
- 作者：Guoqing Wang, Zhongdao Wang, Tang Pin, Jilai Zheng, Xiangxuan Ren, Bailan Feng, Chao Ma
- 来源：Lecture notes in computer science；链接：https://doi.org/10.1007/978-3-031-72661-3_6
- 命中检索式：3D occupancy world model autonomous driving BEV

### ADA-Track: End-to-End Multi-Camera 3D Multi-Object Tracking with Alternating Detection and Association
- 年份：2024；日期：2024-06-16；引用数（OpenAlex）：69；类型：conference-paper
- 作者：Shuxiao Ding, Lukas Schneider, Marius Cordts, Jüergen Gall
- 来源：IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings；链接：https://doi.org/10.1109/cvpr52733.2024.01438
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Many query-based approaches for 3D Multi-Object Tracking (MOT) adopt the tracking-by-attention paradigm, utilizing track queries for identity-consistent detection and object queries for identity-agnostic track spawning. Tracking-by-attention, however, entangles detection and tracking queries in one embedding for both the detection and tracking task, which is sub-optimal. Other approaches resemble the tracking-by-detection paradigm, detecting objects using decoupled track and detection queries followed by a subsequent association. These methods, however, do not leverage synergies between the detection and association task. Combining the strengths of both paradigms, we introduce ADA-Track, a n

### MonoGAE: Roadside Monocular 3D Object Detection With Ground-Aware Embeddings
- 年份：2024；日期：2024-06-21；引用数（OpenAlex）：68；类型：article
- 作者：Lei Yang, Xinyu Zhang, Jiaxin Yu, Jun Li, Tong Zhao, Li Wang, Yi Huang, Chuang Zhang
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2024.3412759
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Although the majority of recent autonomous driving systems concentrate on developing perception methods based on ego-vehicle sensors, there is an overlooked alternative approach that involves leveraging intelligent roadside cameras to help extend the ego-vehicle perception ability beyond the visual range. We discover that most existing monocular 3D object detectors rely on the ego-vehicle prior assumption that the optical axis of the camera is parallel to the ground. However, the roadside camera is installed on a pole with a pitched angle, which makes the existing methods not optimal for roadside scenes. In this paper, we introduce a novel framework for Roadside Monocular 3D object detection

### Triboelectric Nanogenerator‐Enabled Digital Twins in Civil Engineering Infrastructure 4.0: A Comprehensive Review
- 年份：2024；日期：2024-03-22；引用数（OpenAlex）：67；类型：review
- 作者：Yafeng Pang, Tianyiyi He, Shuainian Liu, Xingyi Zhu, Chengkuo Lee
- 来源：Advanced Science；链接：https://doi.org/10.1002/advs.202306574
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：The emergence of digital twins has ushered in a new era in civil engineering with a focus on achieving sustainable energy supply, real-time sensing, and rapid warning systems. These key development goals mean the arrival of Civil Engineering 4.0.The advent of triboelectric nanogenerators (TENGs) demonstrates the feasibility of energy harvesting and self-powered sensing. This review aims to provide a comprehensive analysis of the fundamental elements comprising civil infrastructure, encompassing various structures such as buildings, pavements, rail tracks, bridges, tunnels, and ports. First, an elaboration is provided on smart engineering structures with digital twins. Following that, the pap

### A Comprehensive Review on Deep Learning-Based Motion Planning and End-to-End Learning for Self-Driving Vehicle
- 年份：2024；日期：2024-01-01；引用数（OpenAlex）：66；类型：article
- 作者：Manikandan Ganesan, Sivanathan Kandhasamy, C. Bharatiraja, Lucian Mihet‐Popa
- 来源：IEEE Access；链接：https://doi.org/10.1109/access.2024.3394869
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Self-Driving Vehicles (SDVs) are increasingly popular, with companies like Google, Uber, and Tesla investing significantly in self-driving technology. These vehicles could transform commuting, offering safer, and efficient transport. A key SDV aspect is motion planning, generating secure, and efficient routes. This ensures safe navigation and prevents collisions with obstacles, pedestrians, and other vehicles. Deep Learning (DL) could aid SDV motion planning. AI tools and algorithms, like Artificial Neural Networks (ANNs), Machine Learning (ML) and DL can learn from data to create effective driving strategies, enhancing SDV adaptability to changing conditions for improved safety and efficien

### Doe-1: Closed-Loop Autonomous Driving with Large World Model
- 年份：2024；日期：2024-12-12；引用数（OpenAlex）：61；类型：preprint
- 作者：Wenzhao Zheng, Xia, Zetian, Yuanhui Huang, Sicheng Zuo, Jie Zhou, Jiwen Lu
- 来源：arXiv；链接：http://arxiv.org/abs/2412.09627
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：End-to-end autonomous driving has received increasing attention due to its potential to learn from large amounts of data. However, most existing methods are still open-loop and suffer from weak scalability, lack of high-order interactions, and inefficient decision-making. In this paper, we explore a closed-loop framework for autonomous driving and propose a large Driving wOrld modEl (Doe-1) for unified perception, prediction, and planning. We formulate autonomous driving as a next-token generation problem and use multi-modal tokens to accomplish different tasks. Specifically, we use free-form texts (i.e., scene descriptions) for perception and generate future predictions directly in the RGB 

### Deep Reinforcement Learning in Autonomous Car Path Planning and Control: A Survey
- 年份：2024；日期：2024-03-30；引用数（OpenAlex）：58；类型：preprint
- 作者：Yiyang Chen, Chao Ji, Yunrui Cai, Yan Tong, Bo Su
- 来源：arXiv；链接：http://arxiv.org/abs/2404.00340
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Combining data-driven applications with control systems plays a key role in recent Autonomous Car research. This thesis offers a structured review of the latest literature on Deep Reinforcement Learning (DRL) within the realm of autonomous vehicle Path Planning and Control. It collects a series of DRL methodologies and algorithms and their applications in the field, focusing notably on their roles in trajectory planning and dynamic control. In this review, we delve into the application outcomes of DRL technologies in this domain. By summarizing these literatures, we highlight potential challenges, aiming to offer insights that might aid researchers engaged in related fields.

### CoBEV: Elevating Roadside 3D Object Detection With Depth and Height Complementarity
- 年份：2024；日期：2024-09-24；引用数（OpenAlex）：54；类型：article
- 作者：Hao Shi, Chengshan Pang, Jiaming Zhang, Kailun Yang, Yuhao Wu, Huajian Ni, Yining Lin, Rainer Stiefelhagen
- 来源：IEEE Transactions on Image Processing；链接：https://doi.org/10.1109/tip.2024.3463409
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Roadside camera-driven 3D object detection is a crucial task in intelligent transportation systems, which extends the perception range beyond the limitations of vision-centric vehicles and enhances road safety. While previous studies have limitations in using only depth or height information, we find both depth and height matter and they are in fact complementary. The depth feature encompasses precise geometric cues, whereas the height feature is primarily focused on distinguishing between various categories of height intervals, essentially providing semantic context. This insight motivates the development of Complementary-BEV (CoBEV), a novel end-to-end monocular 3D object detection framewo

### Spatio-temporal envolutional graph neural network for traffic flow prediction in UAV-based urban traffic monitoring system
- 年份：2024；日期：2024-11-05；引用数（OpenAlex）：54；类型：article
- 作者：Wenming Ma, Zihao Chu, Hao Chen, Mingqi Li
- 来源：Scientific Reports；链接：https://doi.org/10.1038/s41598-024-78335-0
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：With the advancement of modern UAV technology, UAVs have become integral to creating traffic management monitoring systems. Additionally, UAV-based traffic monitoring systems can predict traffic flow by integrating machine learning methods. Specifically, traffic flow data contains both spatial and temporal information, which can be effectively processed by graph neural networks (GNNs). However, GNNs often face the challenge of oversmoothing, which hinders their ability to capture complex structures in the data. The Spatio-Temporal Graph Ordinary Differential Equations (STGODE) model addresses this issue by introducing Neural Ordinary Differential Equations (NODEs) to construct deeper GNNs. D

### A Comprehensive Framework for 3D Occupancy Estimation in Autonomous Driving
- 年份：2024；日期：2024-05-20；引用数（OpenAlex）：54；类型：article
- 作者：Wanshui Gan, Ningkai Mo, Hongbin Xu, Naoto Yokoya
- 来源：IEEE Transactions on Intelligent Vehicles；链接：https://doi.org/10.1109/tiv.2024.3403134
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：3D occupancy estimation from surrounding-view images is an exciting task in autonomous driving, following the success of Bird's Eye View (BEV) perception. In this work, we present a comprehensive framework for 3D occupancy estimation, which reveals several key components for 3D occupancy estimation, such as network design, optimization, and evaluation. In addition, we explore the relationship between 3D occupancy estimation and other related tasks, such as monocular depth estimation and 3D reconstruction, which could advance the study of 3D perception in autonomous driving. For evaluation, we propose a simple sampling strategy to define the metric for occupancy evaluation, which is flexible 

### Modeling of traffic at a road crossing and optimization of waiting time of the vehicles
- 年份：2024；日期：2024-05-02；引用数（OpenAlex）：53；类型：article
- 作者：Sushil Chandra Dimri, Richa Indu, Mohit Bajaj, Rajkumar Singh Rathore, Vojtěch Blažek, Ashit Kumar Dutta, Shtwai Alsubai
- 来源：Alexandria Engineering Journal；链接：https://doi.org/10.1016/j.aej.2024.04.050
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Traffic management is a critical activity, the population is increasing day by day and so the traffic on the road is also increasing. Traffic jams and long waiting queues of vehicles at the road crossing are now part of everyone's life. The traffic lights used at the crossing to regulate the traffic play a vital role in the smooth functioning of traffic movement. At a crossing of four roads, it has been observed that giving an equal amount of green light to all roads is meaningless since the arrival of traffic on different paths is different. Importantly, the arrival rate is responsible for all traffic jams, long queues, and increased waiting time. Therefore, this paper suggests a green ligh

### Integration of Decentralized Graph-Based Multi-Agent Reinforcement Learning with Digital Twin for Traffic Signal Optimization
- 年份：2024；日期：2024-04-07；引用数（OpenAlex）：53；类型：article
- 作者：Vijayalakshmi K Kumarasamy, Abhilasha Saroj, Yu Liang, Dalei Wu, Michael P Hunter, Angshuman Guin, Mina Sartipi
- 来源：Symmetry；链接：https://doi.org/10.3390/sym16040448
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Machine learning (ML) methods, particularly Reinforcement Learning (RL), have gained widespread attention for optimizing traffic signal control in intelligent transportation systems. However, existing ML approaches often exhibit limitations in scalability and adaptability, particularly within large traffic networks. This paper introduces an innovative solution by integrating decentralized graph-based multi-agent reinforcement learning (DGMARL) with a Digital Twin to enhance traffic signal optimization, targeting the reduction of traffic congestion and network-wide fuel consumption associated with vehicle stops and stop delays. In this approach, DGMARL agents are employed to learn traffic sta

### Digital Twin: Architectures, Networks, and Applications
- 年份：2024；日期：2024-01-01；引用数（OpenAlex）：49；类型：book
- 作者：Yan Zhang
- 来源：Simula SpringerBriefs on computing；链接：https://doi.org/10.1007/978-3-031-51819-5
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：This is an open access book. Simula Springer Briefs on Digital Twin, Edge Computing, Machine Learning, 6G, Internet of Things.

### Internet of Federated Digital Twins: Connecting Twins Beyond Borders for Society 5.0
- 年份：2024；日期：2024-07-03；引用数（OpenAlex）：48；类型：article
- 作者：Tao Yu, Zongdian Li, Omar Hashash, Kei Sakaguchi, Walid Saad, Merouane Abdelkader Debbah
- 来源：IEEE Internet of Things Magazine；链接：https://doi.org/10.1109/iotm.001.2300279
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：The concept of digital twin (DT), which enables the creation of a programmable, digital representation of physical systems, is expected to revolutionize future industries and will lie at the heart of the vision of a future smart society, namely, Society 5.0, in which high integration between cyber (digital) and physical spaces is exploited to bring economic and societal advancements. However, the success of such a DT-driven Society 5.0 requires a synergistic convergence of artificial intelligence and networking technologies into an integrated, programmable system that can coordinate DT networks to effectively deliver diverse Society 5.0 services. Prior works remain restricted to either quali

### BEVSpread: Spread Voxel Pooling for Bird's-Eye-View Representation in Vision-Based Roadside 3D Object Detection
- 年份：2024；日期：2024-06-16；引用数（OpenAlex）：45；类型：conference-paper
- 作者：Wenjie Wang, Yehao Lu, Guangcong Zheng, Shuigen Zhan, Xiaoqing Ye, Zichang Tan, Jingdong Wang, Gaoang Wang
- 来源：IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings；链接：https://doi.org/10.1109/cvpr52733.2024.01394
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Vision-based roadside 3D object detection has attracted rising attention in autonomous driving domain, since it en-compasses inherent advantages in reducing blind spots and expanding perception range. While previous work mainly focuses on accurately estimating depth or height for 2D-to-3D mapping, ignoring the position approximation error in the voxel pooling process. Inspired by this insight, we propose a novel voxel pooling strategy to reduce such error, dubbed BEVSpread. Specifically, instead of bringing the image features contained in a frustum point to a single BEV grid, BEVSpread considers each frustum point as a source and spreads the image features to the surrounding BEV grids with a

### Digital Twin-Enabled Internet of Vehicles Applications
- 年份：2024；日期：2024-03-28；引用数（OpenAlex）：44；类型：article
- 作者：Junting Gao, Chunrong Peng, Tsutomu Yoshinaga, Guorong Han, Siri Guleng, Celimuge Wu
- 来源：Electronics；链接：https://doi.org/10.3390/electronics13071263
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：The digital twin (DT) paradigm represents a groundbreaking shift in the Internet of Vehicles (IoV) landscape, acting as an instantaneous digital replica of physical entities. This synthesis not only refines vehicular design but also substantially augments driver support systems and streamlines traffic governance. Diverging from the prevalent research which predominantly examines DT’s technical assimilation within IoV infrastructures, this review focuses on the specific deployments and goals of DT within the IoV sphere. Through an extensive review of scholarly works from the past 5 years, this paper provides a fresh and detailed perspective on the significance of DT in the realm of IoV. The a

### A survey on 3D object detection in real time for autonomous driving
- 年份：2024；日期：2024-03-06；引用数（OpenAlex）：43；类型：review
- 作者：Marcelo Contreras, Aayush Jain, Neel Pratik Bhatt, Arunava Banerjee, Ehsan Hashemi
- 来源：Frontiers in Robotics and AI；链接：https://doi.org/10.3389/frobt.2024.1212070
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：This survey reviews advances in 3D object detection approaches for autonomous driving. A brief introduction to 2D object detection is first discussed and drawbacks of the existing methodologies are identified for highly dynamic environments. Subsequently, this paper reviews the state-of-the-art 3D object detection techniques that utilizes monocular and stereo vision for reliable detection in urban settings. Based on depth inference basis, learning schemes, and internal representation, this work presents a method taxonomy of three classes: model-based and geometrically constrained approaches, end-to-end learning methodologies, and hybrid methods. There is highlighted segment for current trend

### HoloVic:Large-scale Dataset and Benchmark for Multi-Sensor Holographic Intersection and Vehicle-Infrastructure Cooperative
- 年份：2024；日期：2024-06-16；引用数（OpenAlex）：42；类型：conference-paper
- 作者：Cong Ma, Lei Qiao, Chengkai Zhu, Kai Liu, Zelong Kong, Qing Li, Xueqi Zhou, Yuheng Kan
- 来源：IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings；链接：https://doi.org/10.1109/cvpr52733.2024.02089
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Vehicle-to-everything (V2X) is a popular topic in the field of Autonomous Driving in recent years. Vehicle-infrastructure cooperation (VIC) becomes one of the important research area. Due to the complexity of traffic conditions such as blind spots and occlusion, it greatly limits the perception capabilities of single-view roadside sensing sys-tems. To further enhance the accuracy of roadside perception and provide better information to the vehicle side, in this paper, we constructed holographic intersections with various layouts to build a large-scale multi-sensor holo-graphic vehicle-infrastructure cooperation dataset, called HoloVic. Our dataset includes 3 different types of sen-sors (Came

### Learning Multi-Intersection Traffic Signal Control via Coevolutionary Multi-Agent Reinforcement Learning
- 年份：2024；日期：2024-06-13；引用数（OpenAlex）：41；类型：article
- 作者：Wubing Chen, Shangdong Yang, Wenbin Li, Yujing Hu, Xiao Liu, Yang Gao
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2024.3410023
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Effective management of multi-intersection traffic signal control (MTSC) is vital for intelligent transportation systems. Multi-agent reinforcement learning (MARL) has shown promise in achieving MTSC. However, existing MARL-based MTSC algorithms have primarily focused on capturing the spatial relationship between multi-intersection traffic signals but have overlooking the importance of the temporally stable traffic pattern. This pattern refers to the fixed positions and relatively stable traffic flow between intersections over short periods in real-world MTSC scenarios, which indicates that the learned spatial relationships between traffic signals should co-evolve over time. To this end, we 

### HeightFormer: Explicit Height Modeling Without Extra Data for Camera-Only 3D Object Detection in Bird’s Eye View
- 年份：2024；日期：2024-09-09；引用数（OpenAlex）：39；类型：article
- 作者：Yiming Wu, Ruixiang Li, Zequn Qin, Xinhai Zhao, Xi Li
- 来源：IEEE Transactions on Image Processing；链接：https://doi.org/10.1109/tip.2024.3427701
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Vision-based Bird's Eye View (BEV) representation is an emerging perception formulation for autonomous driving. The core challenge is to construct BEV space with multi-camera features, which is a one-to-many ill-posed problem. Diving into all previous BEV representation generation methods, we found that most of them fall into two types: modeling depths in image views or modeling heights in the BEV space, mostly in an implicit way. In this work, we propose to explicitly model heights in the BEV space, which needs no extra data like LiDAR and can fit arbitrary camera rigs and types compared to modeling depths. Theoretically, we give proof of the equivalence between height-based methods and dep

### Enhanced Object Detection in Autonomous Vehicles through LiDAR—Camera Sensor Fusion
- 年份：2024；日期：2024-07-03；引用数（OpenAlex）：38；类型：article
- 作者：Zhongmou Dai, Zhiwei Guan, Qiang Chen, Yi Tian Xu, Fengyi Sun
- 来源：World Electric Vehicle Journal；链接：https://doi.org/10.3390/wevj15070297
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：To realize accurate environment perception, which is the technological key to enabling autonomous vehicles to interact with their external environments, it is primarily necessary to solve the issues of object detection and tracking in the vehicle-movement process. Multi-sensor fusion has become an essential process in efforts to overcome the shortcomings of individual sensor types and improve the efficiency and reliability of autonomous vehicles. This paper puts forward moving object detection and tracking methods based on LiDAR—camera fusion. Operating based on the calibration of the camera and LiDAR technology, this paper uses YOLO and PointPillars network models to perform object detectio

### CoBEVFusion Cooperative Perception with LiDAR-Camera Bird's Eye View Fusion
- 年份：2024；日期：2024-11-27；引用数（OpenAlex）：35；类型：conference-paper
- 作者：Donghao Qiao, Farhana H. Zulkernine, Aman Anand
- 来源：International Conference on Digital Image Computing: Techniques and Applications (DICTA)；链接：https://doi.org/10.1109/dicta63115.2024.00064
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Autonomous Vehicles (AVs) use multiple sensors to gather information about their surroundings. Connected Autonomous Vehicles (CAVs) share sensor data for increased safety and reliability through cooperative perception. However, most recent approaches in cooperative perception share unimodal information perceived using a single sensor such as only camera video data or only LiDAR point cloud data or perform multi-modal data fusion at the early or late stage. In this research, we explore vehicular perception utilizing intermediate fusion of mul-timodal camera video and LiDAR point cloud data. We propose the Dual Window-based Cross-Attention (DWCA) model which extracts and fuses selected camera 

### Advancements in UAV-Enabled Intelligent Transportation Systems: A Three-Layered Framework and Future Directions
- 年份：2024；日期：2024-10-16；引用数（OpenAlex）：35；类型：article
- 作者：Tanzina Afrin, Nita Yodo, Arup Dey, Lucy G. Aragon
- 来源：Applied Sciences；链接：https://doi.org/10.3390/app14209455
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Integrating unmanned aerial vehicles (UAVs) into intelligent transportation systems (ITSs) will be pivotal in shaping next-generation smart cities. This paper proposes a novel three-layered framework for integrating UAVs into intelligent transportation systems (ITSs) and reviews the current developments, challenges, and future directions in this emerging field. This framework provides a comprehensive overview of the key components of UAV-integrated ITSs, encompassing UAV specifications and deployment strategies, communication networks, and data utilization for traffic management. The first layer explores UAVs’ technical specifications, deployment strategies, and trajectory optimization, esse

### MACP: Efficient Model Adaptation for Cooperative Perception
- 年份：2024；日期：2024-01-03；引用数（OpenAlex）：34；类型：conference-paper
- 作者：Yunsheng Ma, Juanwu Lu, Can Cui, Sicheng Zhao, Xu Cao, Wenqian Ye, Ziran Wang
- 来源：IEEE Winter Conference on Applications of Computer Vision；链接：https://doi.org/10.1109/wacv57701.2024.00334
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Vehicle-to-vehicle (V2V) communications have greatly enhanced the perception capabilities of connected and automated vehicles (CAVs) by enabling information sharing to "see through the occlusions", resulting in significant performance improvements. However, developing and training complex multi-agent perception models from scratch can be expensive and unnecessary when existing single-agent models show remarkable generalization capabilities. In this paper, we propose a new framework termed MACP, which equips a single-agent pre-trained model with cooperation capabilities. We approach this objective by identifying the key challenges of shifting from single-agent to cooperative settings, adaptin

### Infrared and Visible Camera Integration for Detection and Tracking of Small UAVs: Systematic Evaluation
- 年份：2024；日期：2024-11-06；引用数（OpenAlex）：32；类型：article
- 作者：Ana Pereira, Stephen Warwick, Alexandra Moutinho, Afzal Suleman
- 来源：Drones；链接：https://doi.org/10.3390/drones8110650
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Given the recent proliferation of Unmanned Aerial Systems (UASs) and the consequent importance of counter-UASs, this project aims to perform the detection and tracking of small non-cooperative UASs using Electro-optical (EO) and Infrared (IR) sensors. Two data integration techniques, at the decision and pixel levels, are compared with the use of each sensor independently to evaluate the system robustness in different operational conditions. The data are submitted to a YOLOv7 detector merged with a ByteTrack tracker. For training and validation, additional efforts are made towards creating datasets of spatially and temporally aligned EO and IR annotated Unmanned Aerial Vehicle (UAV) frames an

### HoloDrive: Holistic 2D-3D Multi-Modal Street Scene Generation for Autonomous Driving
- 年份：2024；日期：2024-12-02；引用数（OpenAlex）：32；类型：preprint
- 作者：Zehuan Wu, Jingcheng Ni, Wang, Xiaodong, Yuxin Guo, Rui Chen, Lewei Lu, Jifeng Dai, Yuwen Xiong
- 来源：arXiv；链接：http://arxiv.org/abs/2412.01407
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Generative models have significantly improved the generation and prediction quality on either camera images or LiDAR point clouds for autonomous driving. However, a real-world autonomous driving system uses multiple kinds of input modality, usually cameras and LiDARs, where they contain complementary information for generation, while existing generation methods ignore this crucial feature, resulting in the generated results only covering separate 2D or 3D information. In order to fill the gap in 2D-3D multi-modal joint generation for autonomous driving, in this paper, we propose our framework, \emph{HoloDrive}, to jointly generate the camera images and LiDAR point clouds. We employ BEV-to-Ca

### Graph Matching-Based Spatiotemporal Calibration of Roadside Sensors in Cooperative Vehicle-Infrastructure Systems
- 年份：2024；日期：2024-03-19；引用数（OpenAlex）：31；类型：article
- 作者：Cong Zhao, Delong Ding, Yupeng Shi, Yuxiong Ji, Yuchuan Du
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2024.3374281
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Sensors, such as cameras, millimeter-wave radar, and LiDAR, are widely deployed in cooperative vehicle-infrastructure systems. The demand for calibration of initial installation, damage replacements, and unstable installation has risen dramatically. Traditional methods require on-site operation and road closure; thus, repeated calibration can severely affect traffic conditions and expose operational personnel to potential safety threats. As more and more autonomous vehicles (AVs) flood the roads, this paper proposes an automatic calibration framework of roadside sensors by leveraging the high-precision positioning and perception data of AVs. First, we design a graph-based target-matching alg

### Computer Vision-Based Real-Time Identification of Vehicle Loads for Structural Health Monitoring of Bridges
- 年份：2024；日期：2024-01-26；引用数（OpenAlex）：29；类型：article
- 作者：Jiaxin Yang, Yan Bao, Zhe Sun, Xiaolin Meng
- 来源：Sustainability；链接：https://doi.org/10.3390/su16031081
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Coupling effects of various loading conditions can cause deflections, settlements and even failure of in-service bridges. Although it is one of the most critical loads, unfortunately, loading conditions of moving vehicles are difficult to capture in real time by bridge monitoring systems currently in place for sustainable operation. To fully understand the status of a bridge, it is essential to obtain instantaneous vehicle load distributions in a dynamic traffic environment. Although there are some methods that can identify overweight vehicles, the captured vehicle-related information is scattered and incomplete and thus cannot support effective bridge structural health monitoring (BSHM). Th

### On the Federated Learning Framework for Cooperative Perception
- 年份：2024；日期：2024-09-10；引用数（OpenAlex）：28；类型：article
- 作者：Zhenrong Zhang, Jianan Liu, Xi Zhou, Tao Huang, Qing‐Long Han, Jingxin Liu, Hongbin Liu
- 来源：IEEE Robotics and Automation Letters；链接：https://doi.org/10.1109/lra.2024.3457374
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Cooperative perception (CP) is essential to enhance the efficiency and safety of future transportation systems, requiring extensive data sharing among vehicles on the road, which raises significant privacy concerns. Federated learning offers a promising solution by enabling data privacy-preserving collaborative enhancements in perception, decision-making, and planning among connected and autonomous vehicles (CAVs). However, federated learning is impeded by significant challenges arising from data heterogeneity across diverse clients, potentially diminishing model accuracy and prolonging convergence periods. This study introduces a specialized federated learning framework for CP, termed the f

### Enhanced YOLOv5s + DeepSORT method for highway vehicle speed detection and multi-sensor verification
- 年份：2024；日期：2024-02-19；引用数（OpenAlex）：26；类型：article
- 作者：Zhongbin Luo, Yanqiu Bi, Xun Yang, Yong Li, Shanchuan Yu, Mengjun Wu, Qing Ye
- 来源：Frontiers in Physics；链接：https://doi.org/10.3389/fphy.2024.1371320
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Addressing the need for vehicle speed measurement in traffic surveillance, this study introduces an enhanced scheme combining YOLOv5s detection with Deep SORT tracking. Tailored to the characteristics of highway traffic and vehicle features, the dataset data augmentation process was initially optimized. To improve the detector’s recognition capabilities, the Swin Transformer Block module was incorporated, enhancing the model’s ability to capture local regions of interest. C I o U loss was employed as the loss function for the vehicle detection network, accelerating model convergence and achieving higher regression accuracy. The Mish activation function was utilized to reduce computational ov

### Analysing the Value of Digital Twinning Opportunities in Infrastructure Asset Management
- 年份：2024；日期：2024-09-11；引用数（OpenAlex）：26；类型：article
- 作者：João Vieira, Nuno Marques Almeida, João Poças Martins, Hugo Patrício, João Gomes Morgado
- 来源：Infrastructures；链接：https://doi.org/10.3390/infrastructures9090158
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Many studies and technology companies highlight the actual or potential value of Digital Twins, but they often fail to demonstrate this value or how it can be realised. This gap constitutes a barrier for infrastructure asset management organisations in their attempt to innovate and incorporate digital twinning opportunities in their decision-making processes and their asset management planning activities. Asset management planning activities often make use of existing value-based decision-support tools to select and prioritise investments in physical assets. However, these tools were not originally designed to consider digital twinning investments that also compete for funding. This paper ad

### LaMMOn: language model combined graph neural network for multi-target multi-camera tracking in online scenarios
- 年份：2024；日期：2024-07-15；引用数（OpenAlex）：25；类型：article
- 作者：Tuan T. Nguyen, Hoang H. Nguyen, Mina Sartipi, Marco Fisichella
- 来源：Machine Learning；链接：https://doi.org/10.1007/s10994-024-06592-1
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Multi-target multi-camera tracking is crucial to intelligent transportation systems. Numerous recent studies have been undertaken to address this issue. Nevertheless, using the approaches in real-world situations is challenging due to the scarcity of publicly available data and the laborious process of manually annotating the new dataset and creating a tailored rule-based matching system for each camera scenario. To address this issue, we present a novel solution termed LaMMOn, an end-to-end transformer and graph neural network-based multi-camera tracking model. LaMMOn consists of three main modules: (1) Language Model Detection (LMD) for object detection; (2) Language and Graph Model Associ

### Patterns of vehicle lights: Addressing complexities of camera-based vehicle light datasets and metrics
- 年份：2024；日期：2024-01-08；引用数（OpenAlex）：24；类型：article
- 作者：Ross Greer, Akshay Gopalkrishnan, Maitrayee Keskar, Mohan Manubhai Trivedi
- 来源：Pattern Recognition Letters；链接：https://doi.org/10.1016/j.patrec.2024.01.003
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：This paper explores the representation of vehicle lights in computer vision and its implications for various pattern recognition tasks in autonomous driving. Different representations for vehicle lights, including bounding boxes, center points, corner points, and segmentation masks, are discussed in terms of their strengths and weaknesses toward a variety of domain tasks, as well as associated data collection and annotation challenges. This leads to the introduction of the LISA Vehicle Lights Dataset, providing light annotations related to position, state, color, and signal, specifically designed for downstream applications in vehicle detection, intent and trajectory prediction, and safe pat

### Multi-level traffic-responsive tilt camera surveillance through predictive correlated online learning
- 年份：2024；日期：2024-08-14；引用数（OpenAlex）：22；类型：article
- 作者：Tao Li, Zilin Bian, Haozhe Lei, Fan Zuo, Ya-Ting Carolyn Yang, Quanyan Zhu, Zhenning Li, Kaan M. A. Özbay
- 来源：Transportation Research Part C Emerging Technologies；链接：https://doi.org/10.1016/j.trc.2024.104804
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection

### Digital Twin-Enhanced Adaptive Traffic Signal Framework under Limited Synchronization Conditions
- 年份：2024；日期：2024-06-27；引用数（OpenAlex）：22；类型：article
- 作者：Hong Zhu, Fengmei Sun, Keshuang Tang, Hao Wu, Jialong Feng, Zhixian Tang
- 来源：Sustainability；链接：https://doi.org/10.3390/su16135502
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：Unmanned traffic signal control is regarded as a sustainable intelligent management methodology. However, it faces the challenge of unpredictable traffic flow due to stochastic arrivals. The digital twin (DT) has emerged as a promising approach to address the challenges of time-varying traffic demand in urban transportation. Previous studies of DT-based adaptive traffic signal control (ATSC) methods all assume ideal synchronization conditions between the DT and the physical twin (PT). It means that the DT can immediately figure out the next neglecting limitation of realistic conditions, i.e., discrepancies between the DT and PT and computational ability. This paper proposes a DT-ATSC framewo

### Argus: Enabling Cross-Camera Collaboration for Video Analytics on Distributed Smart Cameras
- 年份：2024；日期：2024-09-18；引用数（OpenAlex）：20；类型：article
- 作者：Juheon Yi, Utku Günay Acer, Fahim Kawsar, Chulhong Min
- 来源：IEEE Transactions on Mobile Computing；链接：https://doi.org/10.1109/tmc.2024.3459409
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Overlapping cameras offer exciting opportunities to view a scene from different angles, allowing for more advanced, comprehensive and robust analysis. However, existing video analytics systems for multi-camera streams are mostly limited to (i) per-camera processing and aggregation and (ii) workload-agnostic centralized processing architectures. In this paper, we present Argus, a distributed video analytics system withcross-camera collaborationon smart cameras. We identify multi-camera, multi-target tracking as the primary task of multi-camera video analytics and develop a novel technique that avoids redundant, processing-heavy identification tasks by leveraging object-wise spatio-temporal as

### A survey on person and vehicle re‐identification
- 年份：2024；日期：2024-10-28；引用数（OpenAlex）：20；类型：article
- 作者：Zhaofa Wang, Liyang Wang, Zhiping Shi, Miaomiao Zhang, Qichuan Geng, Na Jiang
- 来源：IET Computer Vision；链接：https://doi.org/10.1049/cvi2.12316
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Person/vehicle re‐identification aims to use technologies such as cross‐camera retrieval to associate the same person (same vehicle) in the surveillance videos at different locations, different times, and images captured by different cameras so as to achieve cross‐surveillance image matching, person retrieval and trajectory tracking. It plays an extremely important role in the fields of intelligent security, criminal investigation etc. In recent years, the rapid development of deep learning technology has significantly propelled the advancement of re‐identification (Re‐ID) technology. An increasing number of technical methods have emerged, aiming to enhance Re‐ID performance. This paper summ

### RoScenes: A Large-Scale Multi-view 3D Dataset for Roadside Perception
- 年份：2024；日期：2024-11-17；引用数（OpenAlex）：19；类型：conference-paper
- 作者：Xiaosu Zhu, Hualian Sheng, Sijia Cai, Bing Deng, Shaopeng Yang, Qiao Liang, Ken Chen, Lianli Gao
- 来源：Lecture notes in computer science；链接：https://doi.org/10.1007/978-3-031-72940-9_19
- 命中检索式：traffic digital twin roadside perception world model

### Proposing an Efficient Deep Learning Algorithm Based on Segment Anything Model for Detection and Tracking of Vehicles through Uncalibrated Urban Traffic Surveillance Cameras
- 年份：2024；日期：2024-07-22；引用数（OpenAlex）：18；类型：article
- 作者：Danesh Shokri, Christian Larouche, Saeid Homayouni
- 来源：Electronics；链接：https://doi.org/10.3390/electronics13142883
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：In this study, we present a novel approach leveraging the segment anything model (SAM) for the efficient detection and tracking of vehicles in urban traffic surveillance systems by utilizing uncalibrated low-resolution highway cameras. This research addresses the critical need for accurate vehicle monitoring in intelligent transportation systems (ITS) and smart city infrastructure. Traditional methods often struggle with the variability and complexity of urban environments, leading to suboptimal performance. Our approach harnesses the power of SAM, an advanced deep learning-based image segmentation algorithm, to significantly enhance the detection accuracy and tracking robustness. Through ex

### Digital Twins for Autonomous Driving: A Comprehensive Implementation and Demonstration
- 年份：2024；日期：2024-01-17；引用数（OpenAlex）：18；类型：conference-paper
- 作者：K. C. Wang, Tao Yu, Zongdian Li, Kei Sakaguchi, Omar Hashash, Walid Saad
- 来源：International Conference on Information Networking；链接：https://doi.org/10.1109/icoin59985.2024.10572108
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：The concept of a digital twin (DT) plays a pivotal role in the ongoing digital transformation and has achieved significant strides for various wireless applications in recent years. In particular, the field of autonomous vehicles is a domain that is ripe for exploiting the concept of DT. Nevertheless, there are many challenges that include holistic consideration and integration of hardware, software, communication methods, and collaboration of edge/cloud computing. In this paper, an end-to-end (E2E) real-world smart mobility DT is designed and implemented for the purpose of autonomous driving. The proposed system utilizes roadside units (RSUs) and edge computing to capture real-world traffic

### Capturing the true bounding boxes: vehicle kinematic data extraction using unmanned aerial vehicles
- 年份：2024；日期：2024-04-18；引用数（OpenAlex）：16；类型：article
- 作者：Mi Tian, Dénes Takács, Henry  X. Liu, Gábor Orosz
- 来源：Journal of Intelligent Transportation Systems；链接：https://doi.org/10.1080/15472450.2024.2341395
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：This paper presents a methodology by which kinematic variables of road vehicles can be extracted from unmanned aerial vehicle (UAV) footage. The oriented bounding boxes of the vehicles are identified based on the aerial view of the intersection, and the kinematic variables, such as position, longitudinal velocity, lateral velocity, yaw angle and yaw rate, are determined. The bounding boxes are converted to the perspective of a roadside camera using homography, to generate labeled data sets for training the machine learning-based perception systems of smart intersections. Compared to ordinary GPS data-based technology, the proposed method provides smoother data and more information about the 

### MalLight: Influence-Aware Coordinated Traffic Signal Control for Traffic Signal Malfunctions
- 年份：2024；日期：2024-10-21；引用数（OpenAlex）：16；类型：conference-paper
- 作者：Qinchen Yang, Zejun Xie, Hua Wei, Desheng Zhang, Yu Yang
- 来源：ACM International Conference on Information and Knowledge Management (CIKM)；链接：https://doi.org/10.1145/3627673.3679605
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Urban traffic is subject to disruptions that cause extended waiting time and safety issues at signalized intersections. While numerous studies have addressed the issue of intelligent traffic systems in the context of various disturbances, traffic signal malfunction, a common real-world occurrence with significant repercussions, has received comparatively limited attention. The primary objective of this research is to mitigate the adverse effects of traffic signal malfunction, such as traffic congestion and collision, by optimizing the control of neighboring functioning signals. To achieve this goal, this paper presents a novel traffic signal control framework (MalLight), which leverages an I

### A Study on Reducing Traffic Congestion in the Roadside Unit for Autonomous Vehicles Using BSM and PVD
- 年份：2024；日期：2024-03-18；引用数（OpenAlex）：16；类型：article
- 作者：Sang‐Min Lee, Jinhyeok Oh, Minchul Kim, Myongcheol Lim, Keon Yun, Heesun Yun, ChanMin Kim, Juntaek Lee
- 来源：World Electric Vehicle Journal；链接：https://doi.org/10.3390/wevj15030117
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：With the rapid advancement of autonomous vehicles reshaping urban transportation, the importance of innovative traffic management solutions has escalated. This research addresses these challenges through the deployment of roadside units (RSUs), aimed at enhancing traffic flow and safety within the autonomous driving era. Our research, conducted in diverse road settings such as straight and traffic circle roads, delves into the RSUs’ capacity to diminish traffic density and alleviate congestion. Employing vehicle-to-infrastructure communication, we can scrutinize its essential role in navigating autonomous vehicles, incorporating basic safety messages (BSMs) and probe vehicle data (PVD) to ac

### Smart City Community Watch—Camera-Based Community Watch for Traffic and Illegal Dumping
- 年份：2024；日期：2024-08-07；引用数（OpenAlex）：15；类型：article
- 作者：Nupur Pathak, Gangotri Biswal, Megha Goushal, Vraj Mistry, Palak Mayur Shah, Fenglian Li, Jerry Zeyu Gao
- 来源：Smart Cities；链接：https://doi.org/10.3390/smartcities7040088
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：The United States is the second-largest waste generator in the world, generating 4.9 pounds (2.2 kg) of Municipal Solid Waste (MSW) per person each day. The excessive amount of waste generated poses serious health and environmental risks, especially because of the prevalence of illegal dumping practices, including improper waste disposal in unauthorized areas. To clean up illegal dumping, the government spends approximately USD 600 per ton, which amounts to USD 178 billion per year. Municipalities face a critical challenge to detect and prevent illegal dumping activities. Current techniques to detect illegal dumping have limited accuracy in detection and do not support an integrated solution

### Recent Progress on Digital Twins in Intelligent Connected Vehicles: A Review
- 年份：2024；日期：2024-04-26；引用数（OpenAlex）：15；类型：article
- 作者：Xingkai Chai, Jiaqiang Yan, Wei Zhang, Maciej Sułowicz, Yichi Feng
- 来源：Elektronika ir Elektrotechnika；链接：https://doi.org/10.5755/j02.eie.36209
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：As an important enabling technology in the era of Industry 4.0, the intelligent connected vehicle (ICV) facilitates robust data interaction with the outside through sensors and communication technologies, ultimately making scientific decisions based on environmental perception information. However, due to constraints such as limited communication bandwidth and computing resources, the influx of data simultaneously impedes the sustainable optimisation of the vehicle decision making process at the same time. As a novel technology that effectively connects physical and virtual space, the special ability of the digital twin (DT) is to identify characteristics within a certain lifecycle, thereby 

### OCC-VO: Dense Mapping via 3D Occupancy-Based Visual Odometry for Autonomous Driving
- 年份：2024；日期：2024-05-13；引用数（OpenAlex）：15；类型：conference-paper
- 作者：Heng Li, Yifan Duan, Xinran Zhang, Haiyi Liu, Jianmin Ji, Yanyong Zhang
- 来源：Proceedings - IEEE International Conference on Robotics and Automation/Proceedings；链接：https://doi.org/10.1109/icra57147.2024.10611516
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Visual Odometry (VO) plays a pivotal role in autonomous systems, with a principal challenge being the lack of depth information in camera images. This paper introduces OCC-VO, a novel framework that capitalizes on recent advances in deep learning to transform 2D camera images into 3D semantic occupancy, thereby circumventing the traditional need for concurrent estimation of ego poses and landmark locations. Within this framework, we utilize the TPV-Former to convert surround view cameras’ images into 3D semantic occupancy. Addressing the challenges presented by this transformation, we have specifically tailored a pose estimation and mapping algorithm that incorporates Semantic Label Filter, 

### CollabMOT Stereo Camera Collaborative Multi Object Tracking
- 年份：2024；日期：2024-01-01；引用数（OpenAlex）：14；类型：article
- 作者：Phu Phong Ninh, HyungWon Kim
- 来源：IEEE Access；链接：https://doi.org/10.1109/access.2024.3356864
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：The recent advances in deep learning techniques enable 2D Multi-object tracking (MOT) to achieve remarkable performance over traditional methods. However, most 2D MOT algorithms primarily utilize only single-camera view. Therefore, they are prone to frequent tracking losses and track-ID switching under conditions due to limited viewpoints and occluded objects. To alleviate this problem, we propose a stereo-camera-based collaborated multi-object tracking (CollabMOT) method that performs online and dynamic association of multiple tracklets from baseline MOT algorithms in overlapping views of stereo cameras. CollabMOT utilizes appearance similarity to generate global tracking IDs that unify the

### Extracting Vehicle Trajectories from Partially Overlapping Roadside Radar
- 年份：2024；日期：2024-07-17；引用数（OpenAlex）：14；类型：article
- 作者：Max Schrader, Alexander M. Hainen, Joshua A. Bittle
- 来源：Sensors；链接：https://doi.org/10.3390/s24144640
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：This work presents a methodology for extracting vehicle trajectories from six partially-overlapping roadside radars through a signalized corridor. The methodology incorporates radar calibration, transformation to the Frenet space, Kalman filtering, short-term prediction, lane-classification, trajectory association, and a covariance intersection-based approach to track fusion. The resulting dataset contains 79,000 fused radar trajectories over a 26-h period, capturing diverse driving scenarios including signalized intersections, merging behavior, and a wide range of speeds. Compared to popular trajectory datasets such as NGSIM and highD, this dataset offers extended temporal coverage, a large

### Adaptive Point-Line Fusion: A Targetless LiDAR–Camera Calibration Method with Scheme Selection for Autonomous Driving
- 年份：2024；日期：2024-02-08；引用数（OpenAlex）：13；类型：article
- 作者：Yingtong Zhou, Tiansi Han, Qiong Nie, Yuxuan Zhu, LI Ming-hu, Ning Bian, Zhiheng Li
- 来源：Sensors；链接：https://doi.org/10.3390/s24041127
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Accurate calibration between LiDAR and camera sensors is crucial for autonomous driving systems to perceive and understand the environment effectively. Typically, LiDAR-camera extrinsic calibration requires feature alignment and overlapping fields of view. Aligning features from different modalities can be challenging due to noise influence. Therefore, this paper proposes a targetless extrinsic calibration method for monocular cameras and LiDAR sensors that have a non-overlapping field of view. The proposed solution uses pose transformation to establish data association across different modalities. This conversion turns the calibration problem into an optimization problem within a visual SLA

### Augmented Millimeter Wave Radar and Vision Fusion Simulator for Roadside Perception
- 年份：2024；日期：2024-07-11；引用数（OpenAlex）：13；类型：article
- 作者：Haodong Liu, Jian Wan, Peng Zhou, Shanshan Ding, Wei Huang
- 来源：Electronics；链接：https://doi.org/10.3390/electronics13142729
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Millimeter-wave radar has the advantages of strong penetration, high-precision speed detection and low power consumption. It can be used to conduct robust object detection in abnormal lighting and severe weather conditions. The emerging 4D millimeter-wave radar has improved the quality and quantity of generated point clouds. Adding radar–camera fusion enhances the tracking reliability of transportation system operation. However, it is challenging due to the absence of standardized testing methods. Hence, this paper proposes a radar–camera fusion algorithm testing framework in a highway roadside scenario using SUMO and CARLA simulators. First, we propose a 4D millimeter-wave radar simulation 

### Semi-Automatic Annotation of 3D Radar and Camera for Smart Infrastructure-Based Perception
- 年份：2024；日期：2024-01-01；引用数（OpenAlex）：12；类型：article
- 作者：Shiva Agrawal, Savankumar Bhanderi, Gordon Elger
- 来源：IEEE Access；链接：https://doi.org/10.1109/access.2024.3373310
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Environment perception using camera, radar, and/or lidar sensors has significantly improved in the last few years because of deep learning-based methods. However, a large group of these methods fall into the category of supervised learning, which requires a considerable amount of annotated data. Due to uncertainties in multi-sensor data, automating the data labeling process is extremely challenging; hence, it is performed manually to a large extent. Even though full automation of such a process is difficult, semi-automation can be a significant step to ease this process. However, the available work in this regard is still very limited; hence, in this paper, a novel semi-automatic annotation 

### Real-Time Deep Learning Framework for Accurate Speed Estimation of Surrounding Vehicles in Autonomous Driving
- 年份：2024；日期：2024-07-16；引用数（OpenAlex）：11；类型：article
- 作者：Iván García‐Aguilar, Jorge García-González, Enrique Domínguez, Ezequiel López‐Rubio, Rafael Marcos Luque‐Baena
- 来源：Electronics；链接：https://doi.org/10.3390/electronics13142790
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Accurate speed estimation of surrounding vehicles is of paramount importance for autonomous driving to prevent potential hazards. This paper emphasizes the critical role of precise speed estimation and presents a novel real-time framework based on deep learning to achieve this from images captured by an onboard camera. The system detects and tracks vehicles using convolutional neural networks and analyzes their trajectories with a tracking algorithm. Vehicle speeds are then accurately estimated using a regression model based on random sample consensus. A synthetic dataset using the CARLA simulator has been generated to validate the presented methodology. The system can simultaneously estimat

### Experimental Study of Multi-Camera Infrastructure Perception for V2X-Assisted Automated Driving in Highway Merging
- 年份：2024；日期：2024-07-15；引用数（OpenAlex）：11；类型：article
- 作者：Kang Shan, Matteo Penlington, Sebastian Gunner, Konstantinos Koufos, Mehrdad Dianati, Andrew Fairgrieve, Ian Kirwan
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2024.3424673
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Accurate and reliable perception of the surrounding environment, e.g., detection and classification of nearby objects, is the primary and most important function of automated/autonomous vehicles. However, onboard perception systems face challenges in complex road segments due to various environmental effects, such as occlusions, or high sensor noise. A potential enhancement is to equip such environments with cost-effective infrastructures that perceive the environment and provide additional perception support to autonomous vehicles through vehicle-to-everything (V2X) communication technologies. This paper develops an experimental study of vehicle detection and tracking on a bird’s eye view (

### FARFusion V2: A Geometry-based Radar-Camera Fusion Method on the Ground for Roadside Far-Range 3D Object Detection
- 年份：2024；日期：2024-10-28；引用数（OpenAlex）：10；类型：conference-paper
- 作者：Yao Li, Jiajun Deng, Yuxuan Xiao, Yingjie Wang, Xiaomeng Chu, Jianmin Ji, Yanyong Zhang
- 来源：ACM International Conference on Multimedia (ACM MM)；链接：https://doi.org/10.1145/3664647.3681128
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Fusing the data of millimeter-wave Radar sensors and high-definition cameras has emerged as a viable approach to achieving precise 3D object detection for roadside traffic surveillance. For roadside perception systems, earlier studies have pointed out that it is better to perform the fusion on the 2D image plane than on the BEV plane (which is popular for on-car perception systems), especially when the perception range is large (e.g., >150m). Image-plane fusion requires critical transformations, like perspective projection from the Radar's BEV to the camera's 2D plane and reverse IPM. However, real-world issues like uneven terrain and sensor movement degrade these transformations' precision,

### Automatic calibration and association for roadside radar and camera based on fluctuating traffic volume
- 年份：2024；日期：2024-02-22；引用数（OpenAlex）：10；类型：article
- 作者：Cheng Jin, Boning Zhu, Jiayin Deng, Zhiqun Hu, Xiangming Wen
- 来源：Measurement Science and Technology；链接：https://doi.org/10.1088/1361-6501/ad29e6
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Accurate perception of the movement and appearance of vehicles depends on the robustness and reliability of the extrinsic parameters calibration in a multi-sensor fusion scenario. However, conventional calibration methods require manual acquisition of prior information, leading to high labor costs and low calibration accuracy. Therefore, we proposed an automatic coarse-to-fine calibration method for roadside radar and camera sensors to lower costs and improve accuracy. Next, an association strategy based on fluctuating traffic volumes was also developed to assist in robust target matching during the coarse-to-fine calibration process. Finally, extrinsic parameters between the radar coordinat

### RopeBEV: A Multi-Camera Roadside Perception Network in Bird's-Eye-View
- 年份：2024；日期：2024-09-18；引用数（OpenAlex）：10；类型：preprint
- 作者：Jinrang Jia, Guangqi Yi, Shi, Yifeng
- 来源：arXiv；链接：http://arxiv.org/abs/2409.11706
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Multi-camera perception methods in Bird's-Eye-View (BEV) have gained wide application in autonomous driving. However, due to the differences between roadside and vehicle-side scenarios, there currently lacks a multi-camera BEV solution in roadside. This paper systematically analyzes the key challenges in multi-camera BEV perception for roadside scenarios compared to vehicle-side. These challenges include the diversity in camera poses, the uncertainty in Camera numbers, the sparsity in perception regions, and the ambiguity in orientation angles. In response, we introduce RopeBEV, the first dense multi-camera BEV approach. RopeBEV introduces BEV augmentation to address the training balance iss

### Scaling Multi-Camera 3D Object Detection through Weak-to-Strong Eliciting
- 年份：2024；日期：2024-04-10；引用数（OpenAlex）：9；类型：preprint
- 作者：Hao Feng Lu, Jiaqi Tang, Xinli Xu, Xu Cao, Yunpeng Zhang, Guoqing Wang, Dalong Du, Hao Chen
- 来源：arXiv；链接：http://arxiv.org/abs/2404.06700
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：The emergence of Multi-Camera 3D Object Detection (MC3D-Det), facilitated by bird's-eye view (BEV) representation, signifies a notable progression in 3D object detection. Scaling MC3D-Det training effectively accommodates varied camera parameters and urban landscapes, paving the way for the MC3D-Det foundation model. However, the multi-view fusion stage of the MC3D-Det method relies on the ill-posed monocular perception during training rather than surround refinement ability, leading to what we term "surround refinement degradation". To this end, our study presents a weak-to-strong eliciting framework aimed at enhancing surround refinement while maintaining robust monocular perception. Speci

### A Review of Key Technologies for Environment Sensing in Driverless Vehicles
- 年份：2024；日期：2024-06-29；引用数（OpenAlex）：9；类型：article
- 作者：Yuansheng Huo, Chengwei Zhang
- 来源：World Electric Vehicle Journal；链接：https://doi.org/10.3390/wevj15070290
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Environment perception technology is the most important part of driverless technology, and driverless vehicles need to realize decision planning and control by virtue of perception feedback. This paper summarizes the most promising technology methods in the field of perception, namely visual perception technology, radar perception technology, state perception technology, and information fusion technology. Regarding the current development status in the field, the development of the main perception technology is mainly the innovation of information fusion technology and the optimization of algorithms. Multimodal perception and deep learning are becoming popular. The future of the field can be

### RLCFormer: Automatic roadside LiDAR-Camera calibration framework with transformer
- 年份：2024；日期：2024-09-26；引用数（OpenAlex）：9；类型：article
- 作者：Rui Tian, Xuefeng Bao, Yunli Chen, Feng Liu, Yiqiang Zhen, Yong Li
- 来源：Heliyon；链接：https://doi.org/10.1016/j.heliyon.2024.e38506
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：LiDAR-Camera fusion is pivotal for perceiving and understanding complex traffic environments, particularly valuable in autonomous driving and traffic monitoring. Traditional calibration algorithms, primarily designed for onboard sensors, are inadequate for roadside setups where sensors are positioned higher and more dispersed. To address this challenge, we introduce the RLCFormer, a Transformer-based network specifically tailored for precise calibration of roadside sensors. This method innovatively integrates depth and RGB features, utilizing correlation layers and a Transformer decoder to accurately match features across modalities. Evaluated on the DAIR-V2X-I Roadside 3D detection dataset,

### Optimizing Traffic at Intersections With Deep Reinforcement Learning
- 年份：2024；日期：2024-01-01；引用数（OpenAlex）：9；类型：article
- 作者：Nataliya I. Boyko, Yaroslav Mokryk
- 来源：Journal of Engineering；链接：https://doi.org/10.1155/2024/6509852
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Background: The purpose of this work is to develop a method of traffic optimization at intersections using deep reinforcement learning (DRL) by creating models for controlling autonomous vehicles and traffic lights in a simulated environment. The practical value of the research is to compare the performance of existing algorithms at both traffic light control and autonomous vehicle control tasks, compare their results in different scenarios, and create a framework for testing more such methods in the future. Methods: The goal of the research is achieved by using DQN, SAC, A2C, and PPO algorithms for the task of driving vehicles across the intersection and for the task of controlling the traf

### Digital Twin Assisted Intelligent Network Management for Vehicular Applications
- 年份：2024；日期：2024-08-01；引用数（OpenAlex）：9；类型：article
- 作者：Kaige Qu, Weihua Zhuang
- 来源：IEEE Wireless Communications；链接：https://doi.org/10.1109/mwc.013.2300441
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：The emerging data-driven methods based on artificial intelligence (AI) have paved the way for intelligent, flexible, and adaptive network management in vehicular applications. To enhance network management toward network automation, this article presents a digital twin (DT) assisted two-tier learning framework, which facilitates the automated life-cycle management of machine learning based intelligent network management functions (INMFs). Specifically, at a high tier, meta learning is employed to capture different levels of general features for the INMFs under nonstationary network conditions. At a low tier, individual learning models are customized for local networks based on fast model ada

### MOSE: Boosting Vision-based Roadside 3D Object Detection with Scene Cues
- 年份：2024；日期：2024-04-08；引用数（OpenAlex）：8；类型：preprint
- 作者：Xiahan Chen, Mingjian Chen, Sanli Tang, Yi Feng Niu, Jiang Zhu
- 来源：arXiv；链接：http://arxiv.org/abs/2404.05280
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：3D object detection based on roadside cameras is an additional way for autonomous driving to alleviate the challenges of occlusion and short perception range from vehicle cameras. Previous methods for roadside 3D object detection mainly focus on modeling the depth or height of objects, neglecting the stationary of cameras and the characteristic of inter-frame consistency. In this work, we propose a novel framework, namely MOSE, for MOnocular 3D object detection with Scene cuEs. The scene cues are the frame-invariant scene-specific features, which are crucial for object localization and can be intuitively regarded as the height between the surface of the real road and the virtual ground plane

### Spatial-Temporal Multi-Cuts for Online Multiple-Camera Vehicle Tracking
- 年份：2024；日期：2024-10-03；引用数（OpenAlex）：8；类型：preprint
- 作者：Fabian Herzog, Johannes Gilg, Wolters, Philipp, Torben Teepe, Gerhard Rigoll
- 来源：arXiv；链接：http://arxiv.org/abs/2410.02638
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Accurate online multiple-camera vehicle tracking is essential for intelligent transportation systems, autonomous driving, and smart city applications. Like single-camera multiple-object tracking, it is commonly formulated as a graph problem of tracking-by-detection. Within this framework, existing online methods usually consist of two-stage procedures that cluster temporally first, then spatially, or vice versa. This is computationally expensive and prone to error accumulation. We introduce a graph representation that allows spatial-temporal clustering in a single, combined step: New detections are spatially and temporally connected with existing clusters. By keeping sparse appearance and po

### Rendering-Enhanced Automatic Image-to-Point Cloud Registration for Roadside Scenes
- 年份：2024；日期：2024-04-08；引用数（OpenAlex）：7；类型：preprint
- 作者：Yu Sheng, Lu Zhang, Xingchen Li, Yifan Duan, Yanyong Zhang, Yu Zhang, Jianmin Ji
- 来源：arXiv；链接：http://arxiv.org/abs/2404.05164
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Prior point cloud provides 3D environmental context, which enhances the capabilities of monocular camera in downstream vision tasks, such as 3D object detection, via data fusion. However, the absence of accurate and automated registration methods for estimating camera extrinsic parameters in roadside scene point clouds notably constrains the potential applications of roadside cameras. This paper proposes a novel approach for the automatic registration between prior point clouds and images from roadside scenes. The main idea involves rendering photorealistic grayscale views taken at specific perspectives from the prior point cloud with the help of their features like RGB or intensity values. 

### CORP: A Multi-Modal Dataset for Campus-Oriented Roadside Perception Tasks
- 年份：2024；日期：2024-04-04；引用数（OpenAlex）：7；类型：preprint
- 作者：Beibei Wang, Zijian Yu, Lu Zhang, Jingjing Huang, Yao Li, Ren, Haojie, Y H Xiao, Y Peng
- 来源：arXiv；链接：https://arxiv.org/abs/2404.03191
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：Numerous roadside perception datasets have been introduced to propel advancements in autonomous driving and intelligent transportation systems research and development. However, it has been observed that the majority of their concentrates is on urban arterial roads, inadvertently overlooking residential areas such as parks and campuses that exhibit entirely distinct characteristics. In light of this gap, we propose CORP, which stands as the first public benchmark dataset tailored for multi-modal roadside perception tasks under campus scenarios. Collected in a university campus, CORP consists of over 205k images plus 102k point clouds captured from 18 cameras and 9 LiDAR sensors. These sensor

### A Multi-Scene Roadside Lidar Benchmark towards Digital Twins of Road Intersections
- 年份：2024；日期：2024-10-18；引用数（OpenAlex）：7；类型：article
- 作者：Miao Tang, Dianyu Yu, Peiguang Li, Chengwen Song, Pu Zhao, Xiao Wen, Nengcheng Chen
- 来源：ISPRS annals of the photogrammetry, remote sensing and spatial information sciences；链接：https://doi.org/10.5194/isprs-annals-x-4-2024-341-2024
- 命中检索式：traffic digital twin roadside perception world model
- 摘要片段：In recent years, the evolution of digital twin technology has paved the way for the construction of intelligent holographic intersections. This can be facilitated by utilizing precise point clouds from roadside lidar. With its capability of real-time monitoring, lidar plays a crucial role in enhancing intersection perception, enabling precise detection and tracking of road objects, as well as providing accurate speed estimates. Despite the introduction of few roadside lidar datasets aimed at enhancing supervised learning algorithms, their applicability to intelligent intersection monitoring remains limited. To address this, this paper presents an Intelligent Intersections (Int2sec) dataset, 

### Open 3D World in Autonomous Driving
- 年份：2024；日期：2024-08-20；引用数（OpenAlex）：6；类型：preprint
- 作者：Xinlong Cheng, Lei Li
- 来源：arXiv；链接：http://arxiv.org/abs/2408.10880
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：The capability for open vocabulary perception represents a significant advancement in autonomous driving systems, facilitating the comprehension and interpretation of a wide array of textual inputs in real-time. Despite extensive research in open vocabulary tasks within 2D computer vision, the application of such methodologies to 3D environments, particularly within large-scale outdoor contexts, remains relatively underdeveloped. This paper presents a novel approach that integrates 3D point cloud data, acquired from LIDAR sensors, with textual information. The primary focus is on the utilization of textual data to directly localize and identify objects within the autonomous driving context. 

### Scalable Radar-based Roadside Perception: Self-localization and Occupancy Heat Map for Traffic Analysis
- 年份：2024；日期：2024-06-02；引用数（OpenAlex）：5；类型：conference-paper
- 作者：Longfei Han, Qiuyu Xu, Klaus Kefferpütz, Ying Lü, Gordon Elger, Jürgen Beyerer
- 来源：IEEE Intelligent Vehicles Symposium；链接：https://doi.org/10.1109/iv55156.2024.10588397
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：4D mmWave radar sensors are suitable for roadside perception in city-scale Intelligent Transportation Systems (ITS) due to their long sensing range, weatherproof functionality, simple mechanical design, and low manufacturing cost. In this work, we investigate radar-based ITS for scalable traffic analysis. Localization of these radar sensors at city scale is a fundamental task in ITS. For flexible sensor setups, it requires even more effort. To address this task, we propose a self-localization approach that matches two descriptions of the "road": the one from the geometry of the motion trajectories of cumulatively observed vehicles, and the other one from the aerial laser scan. An Iterative C

### Adaptive Traffic Management Model for Signalised Intersections
- 年份：2024；日期：2024-06-18；引用数（OpenAlex）：5；类型：article
- 作者：Fuat Yalçınlı, Bayram Akdemïr, Akif Durdu
- 来源：Elektronika ir Elektrotechnika；链接：https://doi.org/10.5755/j02.eie.36536
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：As population increases, one of the factors affecting life is traffic. Efficient traffic management has a direct positive impact on issues such as time, carbon dioxide emissions, and fuel consumption. Today, an important parameter under the heading of traffic is the signalling systems for intersections, which are operated with fixed-time, semi-actuated, fully actuated, and fully adaptive control methods. In this study, an adaptive traffic management model is developed for signalised intersections. The adaptive traffic management model developed includes phase extension with minimum and maximum time intervals dependent on density and phase skip features. Additionally, the most distinctive fea

### Cooperative Visual-LiDAR Extrinsic Calibration Technology for Intersection Vehicle-Infrastructure: A review
- 年份：2024；日期：2024-05-16；引用数（OpenAlex）：4；类型：preprint
- 作者：Xinyu Zhang, Yijin Xiong, Qianxin Qu, Wang, Renjie, Xinwen Gao, Jing Liu, Shichun Guo, Jun Li
- 来源：arXiv；链接：http://arxiv.org/abs/2405.10132
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：In the typical urban intersection scenario, both vehicles and infrastructures are equipped with visual and LiDAR sensors. By successfully integrating the data from vehicle-side and road monitoring devices, a more comprehensive and accurate environmental perception and information acquisition can be achieved. The Calibration of sensors, as an essential component of autonomous driving technology, has consistently drawn significant attention. Particularly in scenarios involving multiple sensors collaboratively perceiving and addressing localization challenges, the requirement for inter-sensor calibration becomes crucial. Recent years have witnessed the emergence of the concept of multi-end coop

### AFRNet: Anchor-Free Object Detection Using Roadside LiDAR in Urban Scenes
- 年份：2024；日期：2024-02-24；引用数（OpenAlex）：4；类型：article
- 作者：Luyang Wang, Jinhui Lan, Min Li
- 来源：Remote Sensing；链接：https://doi.org/10.3390/rs16050782
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：In urban settings, roadside infrastructure LiDAR is a ground-based remote sensing system that collects 3D sparse point clouds for the traffic object detection of vehicles, pedestrians, and cyclists. Current anchor-free algorithms for 3D point cloud object detection based on roadside infrastructure face challenges related to inadequate feature extraction, disregard for spatial information in large 3D scenes, and inaccurate object detection. In this study, we propose AFRNet, a two-stage anchor-free detection network, to address the aforementioned challenges. We propose a 3D feature extraction backbone based on the large sparse kernel convolution (LSKC) feature set abstraction module, and incor

### Att-BEVFusion: An Object Detection Algorithm for Camera and LiDAR Fusion Under BEV Features
- 年份：2024；日期：2024-11-20；引用数（OpenAlex）：3；类型：article
- 作者：Peicheng Shi, Mengru Zhou, Xinlong Dong, Aixi Yang
- 来源：World Electric Vehicle Journal；链接：https://doi.org/10.3390/wevj15110539
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：To improve the accuracy of detecting small and long-distance objects while self-driving cars are in motion, in this paper, we propose a 3D object detection method, Att-BEVFusion, which fuses camera and LiDAR data in a bird’s-eye view (BEV). First, the transformation from the camera view to the BEV space is achieved through an implicit supervision-based method, and then the LiDAR BEV feature point cloud is voxelized and converted into BEV features. Then, a channel attention mechanism is introduced to design a BEV feature fusion network to realize the fusion of camera BEV feature space and LiDAR BEV feature space. Finally, regarding the issue of insufficient global reasoning in the BEV fusion 

### Vehicle Detection and Tracking Techniques Based on Deep Learning in Road Traffic Surveillance
- 年份：2024；日期：2024-04-27；引用数（OpenAlex）：3；类型：article
- 作者：Xiaolong Liu, Nelson C. Rodelas
- 来源：Academic Journal of Science and Technology；链接：https://doi.org/10.54097/86akec97
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：This article discusses the application of deep learning in vehicle detection and tracking technology, elaborating on the basic concepts of deep learning and its advantages in vehicle target detection. Deep learning models such as Convolutional Neural Networks (CNNs) overcome the reliance on manual feature engineering by automatically learning image features. The article focuses on two deep learning detection frameworks, Faster R-CNN and YOLO. The former combines region proposal networks with region classification networks to achieve end-to-end optimization, while the latter transforms the detection task into a regression problem, enabling real-time detection in a single forward pass. Regardi

### Kaninfradet3D:A Road-side Camera-LiDAR Fusion 3D Perception Model based on Nonlinear Feature Extraction and Intrinsic Correlation
- 年份：2024；日期：2024-10-21；引用数（OpenAlex）：3；类型：preprint
- 作者：Peng Liu, Nanfang Zheng, Yiqun Li, Junlan Chen, Ziyuan Pu
- 来源：arXiv；链接：http://arxiv.org/abs/2410.15814
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：With the development of AI-assisted driving, numerous methods have emerged for ego-vehicle 3D perception tasks, but there has been limited research on roadside perception. With its ability to provide a global view and a broader sensing range, the roadside perspective is worth developing. LiDAR provides precise three-dimensional spatial information, while cameras offer semantic information. These two modalities are complementary in 3D detection. However, adding camera data does not increase accuracy in some studies since the information extraction and fusion procedure is not sufficiently reliable. Recently, Kolmogorov-Arnold Networks (KANs) have been proposed as replacements for MLPs, which a

### HeightFormer: A Semantic Alignment Monocular 3D Object Detection Method from Roadside Perspective
- 年份：2024；日期：2024-10-10；引用数（OpenAlex）：2；类型：preprint
- 作者：Pei Liu, Zihao Zhang, Haipeng Liu, Nanfang Zheng, Meixin Zhu, Ziyuan Pu
- 来源：arXiv；链接：http://arxiv.org/abs/2410.07758
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：The on-board 3D object detection technology has received extensive attention as a critical technology for autonomous driving, while few studies have focused on applying roadside sensors in 3D traffic object detection. Existing studies achieve the projection of 2D image features to 3D features through height estimation based on the frustum. However, they did not consider the height alignment and the extraction efficiency of bird's-eye-view features. We propose a novel 3D object detection framework integrating Spatial Former and Voxel Pooling Former to enhance 2D-to-3D projection based on height estimation. Extensive experiments were conducted using the Rope3D and DAIR-V2X-I dataset, and the r

### Memory-Augmented 3D Point Cloud Semantic Segmentation Network for Intelligent Mining Shovels
- 年份：2024；日期：2024-07-05；引用数（OpenAlex）：2；类型：article
- 作者：Yunhao Cui, Zhihui Zhang, Yi An, Zhidan Zhong, Fang Yang, Junhua Wang, Kui He
- 来源：Sensors；链接：https://doi.org/10.3390/s24134364
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：The semantic segmentation of the 3D operating environment represents the key to intelligent mining shovels' autonomous digging and loading operation. However, the complexity of the operating environment of intelligent mining shovels presents challenges, including the variety of scene targets and the uneven number of samples. This results in low accuracy of 3D semantic segmentation and reduces the autonomous operation accuracy of the intelligent mine shovels. To solve these issues, this paper proposes a 3D point cloud semantic segmentation network based on memory enhancement and lightweight attention mechanisms. This model addresses the challenges of an uneven number of sampled scene targets,

### Spatiotemporal Automatic Calibration of Infrastructure Lidar, Radar, and Camera with a Global Navigation Satellite System: Preprint
- 年份：2024；日期：2024-08-28；引用数（OpenAlex）：2；类型：article
- 作者：Faizan Mir, Stanley Young, Rimple Sandhu, Qichao Wang
- 来源：OSTI OAI (U.S. Department of Energy Office of Scientific and Technical Information)；链接：https://www.osti.gov/biblio/2437663
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Robust and accurate perception is important for modern intelligent transportation systems (ITS), which use sensors of various modalities for data fusion to create a digital twin of an intersection. Sensor calibration is an important process that creates a unified coordinate frame for the sensor output data so that it can be used for data fusion. Classical approaches for sensor calibration are time-consuming, require an overlapping field of view for feature matching, and are not feasible for ITS application as they cause disruptions in the flow of traffic. In this paper, we present a spatiotemporal automatic calibration approach to calibrate multiple infrastructure lidar, radar, and cameras i

### Infrastructure-Based Cooperative Perception at a Traffic Intersection: Overview and Challenges: Preprint
- 年份：2024；日期：2024-12-04；引用数（OpenAlex）：2；类型：article
- 作者：Faizan Mir, Stanley Young, Rimple Sandhu, Qichao Wang, Charles Tripp, Todd Osborn
- 来源：OSTI OAI (U.S. Department of Energy Office of Scientific and Technical Information)；链接：https://www.osti.gov/biblio/2479131
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Recent advancement in autonomous driving vehicles and V2X communication has attracted increasing attention towards Intelligent Transportation Systems to build a safe and reliable traffic intersection. However, most of the systems are still at the initial stages and require significant progress to become a reality. This paper presents an overview of NREL Infrastructure Perception and Control (IPC) framework which is an open-source track-data fusion engine which takes input from infrastructure-based perception sensors and cooperatively shared messages from Connected Autonomous Vehicles (CAVs) and Connected Vehicle (CVs) and the challenges associated with deploying such cooperative perception f

### Deep Learning Algorithm for Optimization of Wait Time at a Traffic Signal Controlled Intersection for Smart Traffic Management
- 年份：2024；日期：2024-01-31；引用数（OpenAlex）：2；类型：article
- 作者：Sahil Sura, Himmi Gupta
- 来源：International Journal for Research in Applied Science and Engineering Technology；链接：https://doi.org/10.22214/ijraset.2024.57950
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：The urban landscape is constantly shifting and adapting as a result of factors such as population increase, immigration, and changes in the economy, politics, and culture. Concerns like growing road obstruction, transit delays, pollution levels, consumption of gasoline, etc. have resulted from higher traffic volumes in metropolitan areas. Life expectancy, road safety, environmental quality, and commute times are all impacted by traffic congestion. At junctions, traffic lights play a crucial role in regulating vehicular flow. The traditional pre-timed traffic systems have been ineffective due to the dramatic growth in lights become insufficient in managing traffic clearance which leads to hea

### Investigating the Effectiveness of 3D Monocular Object Detection Methods for Roadside Scenarios
- 年份：2024；日期：2024-04-08；引用数（OpenAlex）：1；类型：conference-paper
- 作者：Silvio Barra, Mirko Marras, Sondos Mohamed, Alessandro Sebastian Podda, Roberto Saia
- 来源：ACM Symposium on Applied Computing；链接：https://doi.org/10.1145/3605098.3636179
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：Urban environments are demanding effective and efficient detection in 3D of objects using monocular cameras, e.g., for intelligent monitoring or decision support. The limited availability of large-scale roadside camera datasets and the mere focus of existing 3D object detection methods on autonomous driving scenarios pose significant challenges for their practical adoption, unfortunately. In this paper, we conduct a systematic analysis of 3D object detection methods, originally applied to autonomous driving scenarios, on monocular roadside images. Under a common evaluation protocol, based on a synthetic dataset with images from monocular roadside cameras located at intersection areas, we ana

### Traffic Signal Optimization using Computer Vision
- 年份：2024；日期：2024-10-19；引用数（OpenAlex）：1；类型：article
- 作者：
- 来源：International Research Journal of Modernization in Engineering Technology and Science；链接：https://doi.org/10.56726/irjmets62496
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Traffic control is essential for assuring secure and effective traffic flow, but conventional traffic light systems frequently have trouble adjusting to current circumstances, which causes congestion.Based on actual vehicle count, this study presents an intelligent software solution that improves traffic signal timings at metropolitan and regular crossroads with camera enabled.This system determines two and four-wheeler counts precisely from high-resolution video footage by utilizing AI-powered computer vision and machine learning techniques, including deep learning models like YOLOv8.The timing of traffic lights is then dynamically adjusted using reinforcement learning algorithms, leading t

### BEVal: A Cross-dataset Evaluation Study of BEV Segmentation Models for Autonomous Driving
- 年份：2024；日期：2024-12-12；引用数（OpenAlex）：1；类型：conference-paper
- 作者：Manuel Diaz-Zapata, Wenqian Liu, Robin Baruffa, Christian Laugier
- 来源：International Conference on Control, Automation, Robotics and Vision (ICARCV)；链接：https://doi.org/10.1109/icarcv63323.2024.10821590
- 命中检索式：3D occupancy world model autonomous driving BEV
- 摘要片段：Current research in semantic bird's-eye view segmentation for autonomous driving focuses solely on optimizing neural network models using a single dataset, typically nuScenes. This practice leads to the development of highly specialized models that may fail when faced with different environments or sensor setups, a problem known as domain shift. In this paper, we conduct a comprehensive cross-dataset evaluation of state-of-the-art BEV segmentation models to assess their performance across different training and testing datasets and setups, as well as different semantic categories. We investigate the influence of different sensors, such as cameras and LiDAR, on the models' ability to generali

### PhD Forum Abstract: Sensor Fusion for Vehicle-side and Roadside 3D Object Detection and Tracking
- 年份：2024；日期：2024-05-13；引用数（OpenAlex）：0；类型：conference-paper
- 作者：Yao Li
- 来源：ACM/IEEE International Conference on Information Processing in Sensor Networks (IPSN)；链接：http://dx.doi.org/10.1109/ipsn61024.2024.00061
- 命中检索式：roadside camera BEV 3D object detection
- 摘要片段：We focus on the sensor fusion for vehicle-side and roadside 3D object detection and tracking. Although quite a few sensor fusion algorithms have been proposed, some of which are top-ranked on various leaderboards, a systematic study on how to integrate three crucial sensors (LiDAR, camera and millimeter-wave Radar sensors) to develop effective multi-modal 3D object detection and tracking for vehicle-side perception is still missing. Therefore, we first study the three sensors’ strengths and weaknesses carefully, then compare several different fusion strategies to maximize their utility. Finally, based on the lessons learnt, we propose a simple yet effective multi-modal 3D object detection an

### A Review of Traffic Scene Reconstruction Based on Images and Point Clouds
- 年份：2024；日期：2024-06-15；引用数（OpenAlex）：0；类型：article
- 作者：Xiaoning Dong
- 来源：International Journal of Computer Science and Information Technology；链接：http://dx.doi.org/10.62051/ijcsit.v3n1.13
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要片段：This paper elaborates on a three-dimensional scene reconstruction method based on point clouds, images, and the fusion of images and point clouds. Relevant evaluation indicators are used to evaluate the performance of traffic scene reconstruction technology. The problems in traffic reconstruction under image and point cloud elements are analyzed and summarized. Finally, the challenges and future research directions in the field of traffic scene reconstruction based on images and point clouds are pointed out.

### Multi-camera Vehicle Tracking and Recognition with Multimodal Contrastive Domain Sharing GAN and Topological Embeddings
- 年份：2024；日期：2024-04-04；引用数（OpenAlex）：0；类型：article
- 作者：D.S. Rao Rakhi Madhukararao Joshi
- 来源：Journal of Electrical Systems；链接：http://dx.doi.org/10.52783/jes.1532
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要片段：Tracking vehicles across a city using a network of multiple cameras are pivotal for enhancing urban and traffic management systems. However, this task is riddled with challenges such as wide geographical coverage, frequent view obstructions, and the diverse appearances of vehicles from various angles. To address these complexities, the proposed solution, dubbed Overlapped Vehicle Detection and Tracking using Multimodal Contrastive Domain Sharing Generative Adversarial Network optimized with Efficient Multi-camera system (MCDS-GAN), leverages cutting-edge techniques from computer vision, image processing, machine learning, and sensor fusion. This advanced system detects and tracks vehicles ev

### Testing and Application of Expressway Roadside Perception Method Based on Camera-Radar Fusion
- 年份：2024；日期：2024-01-31；引用数（OpenAlex）：0；类型：book-chapter
- 作者：Xin You, Wenbao Gao, Jinghui Lu, Jinyin Xue, Xuting Duan, Daxin Tian
- 来源：Advances in transdisciplinary engineering；链接：http://dx.doi.org/10.3233/atde231283
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：In order to test the performance and application effect of roadside perception method based on camera-radar fusion in the multi-source heterogeneous data environment of expressways, a camera-radar fusion perception algorithm is implemented and deployed in the Yanqing-Chongli intelligent expressway of China. Firstly, a fusion perception and positioning algorithm based on mmWave radar and camera was developed and deployed in the test nodes on the roadside facilities of the expressway. Secondly, the positioning accuracy of the algorithm was tested and analysed. Then the structured data results of the fusion perception algorithm are further analysed and processed to realize the management of tar

### A CAMERA-LIDAR FUSION FRAMEWORK
- 年份：2024；日期：2024-01-01；引用数（OpenAlex）：0；类型：dissertation
- 作者：Sochaniwsky, Adrian
- 来源：MacSphere (McMaster University)；链接：http://hdl.handle.net/11375/29905
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要片段：Intelligent Transportation Systems are advanced technologies used to reduce traffic and increase road safety for vulnerable road users. Real-time traffic monitoring is an important technology for collecting and reporting the information required to achieve these goals through the detection and tracking of road users inside an intersection. To be effective, these systems must be robust to all environmental conditions. This thesis explores the fusion of camera and Light Detection and Ranging (LiDAR) sensors to create an accurate and real-time traffic monitoring system. Sensor fusion leverages complimentary characteristics of the sensors to increase system performance in low- light and inclemen

### Designing and Planning for Safe Pedestrian Paths at Rail Transit Stations Serving RITI Communities
- 年份：2024；日期：2024-01-01；引用数（OpenAlex）：0；类型：article
- 作者：Roger B. Chen, Xiazhi Zhang, Poya Harirchi, Marissa Chun
- 来源：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/76927
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：In this study, we focus on pedestrian network construction and pedestrian route choice analysis. We developed a GIS based framework for pedestrian network construction, which takes multiple data sources, such as open source networks, satellite imagery, and pedestrian GPS traces. The pedestrian route choice study examines the impact from tradeoffs between environmental and infrastructure attributes, such as ambient noise, tree canopy shade, and surface characteristics (e.g., sidewalk, grass, etc.). We investigate these in a university campus setting, where walking trips comprise about 25% of all commute trips, with a greater percentage expected for within campus OD trips. We collect and analy

### Practical Validation of UAV-Based Observations in Vertical Air Quality Assessment
- 年份：2024；日期：2024-11-01；引用数（OpenAlex）：0；类型：dissertation
- 作者：Suvin Chandula Fernando
- 来源：TSpace (University of Toronto)；链接：http://hdl.handle.net/1807/141148
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：Uncrewed Aerial Vehicles (UAVs) equipped with handheld air quality monitors offer a novel approach to capturing vertical profiles of pollutants, bridging the gap between ground-level and satellite-based measurements. This thesis investigates the reliability of UAV-based observations for assessing air quality, addressing the potential impact of UAV movement and turbulence on sensor readings, the consistency of UAV-based measurements with ground-level measurements, and the influence of atmospheric dispersion on pollutant transport. Experimentation in Chapter 3 demonstrates that neither movement nor turbulence significantly affect the sensor’s ability to capture reliable carbon dioxide (CO2) me

### Scanning the Issue
- 年份：2024；日期：2024-05-01；引用数（OpenAlex）：0；类型：article
- 作者：Simona Sacone
- 来源：IEEE Transactions on Intelligent Transportation Systems；链接：http://dx.doi.org/10.1109/tits.2024.3394729
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要片段：It covers the fundamental analysis of sensors and sensor fusion techniques for autonomous vehicles. It focuses on the current challenges in sensor fusion and recent achievements of sensor fusion in the light of technical evaluations. It explains the different sensors on the base of the advantages and disadvantages of AVs. It includes deep learning and traditional approaches for surrounding object detection, object recognition, and other vehicle movement detection using different sensors. It also provides cutting-edge assessment matrices for comparing quantitative and qualitative characteristics of various techniques.

### Comprehensive Optimization Strategy of Traffic Signal Control System.
- 年份：2024；日期：2024-11-12；引用数（OpenAlex）：0；类型：article
- 作者：Min Wei
- 来源：Science and Technology of Engineering Chemistry and Environmental Protection；链接：https://doi.org/10.61173/b4sv1v92
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Traffic jams have become a worldwide presence where urban centers are concerned, and it is clearly seen that traditional fixed-time control systems are not as flexible. The systems fail to have some ability to react to realtime traffic conditions, situations that bring a lot of inefficiencies, more fuel consumption, and more emissions. This paper forwards a new data-driven traffic signal control optimization technique, which deploys historical data analysis and real-time adaptive control. Supplying historical traffic pattern data, the presented system estimates traffic volume and makes use of intelligent signal control plans that advocate for movable vehicles and clean lungs. Dynamic control

### Comprehensive Optimization Strategy of Traffic Signal Control System
- 年份：2024；日期：2024-12-31；引用数（OpenAlex）：0；类型：article
- 作者：Min Wei
- 来源：Science and Technology of Engineering Chemistry and Environmental Protection；链接：https://doi.org/10.61173/qdr5j215
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要片段：Traffic jams have become a worldwide presence where urban centers are concerned, and it is clearly seen that traditional fixed-time control systems are not as flexible. The systems fail to have some ability to react to real-time traffic conditions, situations that bring a lot of inefficiencies, more fuel consumption, and more emissions. This paper forwards a new data-driven traffic signal control optimization technique, which deploys historical data analysis and real-time adaptive control. Supplying historical traffic pattern data, the presented system estimates traffic volume and makes use of intelligent signal control plans that advocate for movable vehicles and clean lungs. Dynamic contro
