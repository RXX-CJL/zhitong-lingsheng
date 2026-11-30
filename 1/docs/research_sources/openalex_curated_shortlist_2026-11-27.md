# OpenAlex 人工复核候选清单（2026-11-27）

来源：同日 OpenAlex scoping search，8 个检索式、370 条去重记录。此处使用标题/摘要关键词做启发式分流，不是模型质量排名，也不是系统综述纳入结论。共列出 45 条直接相关候选与 20 条可迁移候选。

## A. 直接相关候选（路侧、路口、交通数字孪生、标定、跨摄像头）

### InfraOcc: An Infrastructure Occupancy Benchmark with Static-to-Dynamic Reasoning
- 相关性筛选分：35（启发式）；年份：2026；日期：2026-08-31；OpenAlex cited_by：2
- 作者：Lei Yang, Xiaokai Bai, Boqi Li, Chunmian Lin, Li Wang, Ziying Song, Jiahuan Zhang, Enhui Ma
- 期刊/会议：arXiv；链接：https://arxiv.org/abs/2608.30657
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要：Fixed-viewpoint infrastructure sensors repeatedly observe the same traffic space, making roadside 3D occupancy structurally different from ego-vehicle perception: a near-persistent static scaffold is overlaid with sparse, short-lived dynamic events. Existing occupancy benchmarks and methods, however, are built around moving ego vehicles and neither measure nor exploit this structure, instead treating occupancy as flat one-shot voxel classification. We address this gap from both data and model perspectives. We build InfraOcc, to our knowledge, the first real-world infrastructure-side semantic occupancy benchmark, with dense voxel annotations for 290 multi-modal sequences in a fixed roadside frame, a static-dynamic decoupled annotation pipeline, unified camera-only, LiDAR-only, and multi-modal evaluation, and diagnostics for static and dynamic occupancy. InfraOcc shows that static infrastructure fills 97.3% of occupied voxels and persists across frames, whereas dynamic participants have 

### Physical Parameters Estimation Using Roadside Monocular Vision
- 相关性筛选分：19（启发式）；年份：2026；日期：2026-01-01；OpenAlex cited_by：2
- 作者：Nijia Zhang, Ming-Feng Lu, Shoutong Yuan, Chen Liu, Yan Wang, Zhen Yang, Canjie Zhu, Ziyi Chen
- 期刊/会议：IET Intelligent Transport Systems；链接：https://doi.org/10.1049/itr2.70138
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要：Roadside sensing is an important part of intelligent traffic management systems (ITMSs) for collecting and processing information. In order to better assess and maintain the stability and safety of objects in traffic scenes, all types of basic information are required. This paper proposes a monocular vision‐based object parameter measurement and geolocation method to address the problems of high cost and limited information dimension of traditional roadside sensors. Object detection and geometric transformation mapping are combined to achieve efficient estimation of key physical parameters with input of monocular images, and global navigation satellite system (GNSS) information is further incorporated to obtain geolocation of the target. In the method, after the key target is recognized by the neural network‐based object detection algorithm, the pixel‐level 2D image information is mapped to a series of 3D spaces based on the construction of a geometric model, which leads to further com

### Mobile Traffic Camera Calibration from Road Geometry for UAV-Based Traffic Surveillance
- 相关性筛选分：19（启发式）；年份：2026；日期：2026-05-12；OpenAlex cited_by：1
- 作者：Alexey Popov, Natalia Trukhina, Vadim Vashkelis
- 期刊/会议：arXiv；链接：https://arxiv.org/abs/2605.11900
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要：Unmanned aerial vehicles (UAVs) can provide flexible traffic surveillance where fixed roadside cameras are unavailable, costly, or impractical. However, raw UAV video is difficult to use for traffic analytics because vehicle motion is observed in perspective image coordinates rather than in a stable metric road coordinate system. This paper presents a lightweight pipeline for converting monocular oblique UAV traffic video into a local metric bird's-eye-view (BEV) representation. Visible road geometry, including lane markings, road borders, and crosswalks, is used to estimate a road-plane homography from image coordinates to metric ground-plane coordinates. Vehicle observations from dataset annotations or detectors are then projected to BEV using estimated ground contact points. The resulting trajectories support estimation of vehicle direction, speed, heading, and dynamic 3D cuboids on the road plane. We evaluate the pipeline on UAVDT using ground-truth annotations to isolate calibrati

### UTDT: A Baseline Benchmark for Urban Traffic Flow Digital Twins via Roadside LiDAR–Camera Fusion
- 相关性筛选分：18（启发式）；年份：2026；日期：2026-01-14；OpenAlex cited_by：2
- 作者：Haidong Wang, Pengfei Xiao, Ao Liu, Jianhua Zhang, Qia Shan
- 期刊/会议：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2026.3651290
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要：Digital twin (DT) technology has emerged as a key enabler for bridging the gap between physical and virtual worlds, providing real-time synchronization, monitoring, and optimization capabilities. However, in the field of intelligent transportation and autonomous driving, most existing DT systems remain limited to single-scene simulations or simplified traffic models, lacking the ability to maintain spatiotemporal consistency and continuous vehicle identities across multiple intersections. To address these limitations, this paper proposes an Urban Traffic Flow Digital Twin (UTDT) framework that builds a high-fidelity, multi-scene representation of traffic flow. UTDT integrates four core modules: single-intersection multi-object tracking, multi-intersection trajectory association, trajectory inference and restoration, and twinning synchronization. Multi-object tracking is enhanced by fusing LiDAR and camera data and leveraging re-identification for cross-scene identity continuity, enabli

### Radar-Camera Extrinsic Calibration for Roadside Infrastructure: A Systematic Review
- 相关性筛选分：17（启发式）；年份：2026；日期：2026-06-19；OpenAlex cited_by：2
- 作者：Zeynab Rokhi, Ali Emadi
- 期刊/会议：Vehicles；链接：https://doi.org/10.3390/vehicles8060137
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要：The growth of Intelligent Transportation Systems (ITS) has made high-quality perception data from multi-sensor setups essential. Pairing millimeter-wave (mmW) radar with a monocular camera is a common way to recover three-dimensional information about the environment, but aligning the two is difficult because sparse radar point clouds and dense camera images differ sharply in how they sense a scene. The problem grows more severe in roadside infrastructure, where the high mounting elevation introduces perspective distortion that vehicle-mounted systems rarely face. This paper presents a systematic review, conducted under the Preferred Reporting Items for Systematic Reviews and Meta-Analyses (PRISMA) guidelines, of radar-camera extrinsic calibration for fixed roadside infrastructure, organizing existing work into a taxonomy that separates traditional two-stage pipelines from recent end-to-end learning frameworks. Because methods designed specifically for roadside units remain scarce, the

### Infrastructure-Centric World Models: Bridging Temporal Depth and Spatial Breadth for Roadside Perception
- 相关性筛选分：17（启发式）；年份：2026；日期：2026-04-19；OpenAlex cited_by：1
- 作者：Siyuan Meng, Chengbo Ai
- 期刊/会议：arXiv；链接：https://arxiv.org/abs/2604.17651
- 命中检索式：traffic digital twin roadside perception world model
- 摘要：World models, generative AI systems that simulate how environments evolve, are transforming autonomous driving, yet all existing approaches adopt an ego-vehicle perspective, leaving the infrastructure viewpoint unexplored. We argue that infrastructure-centric world models offer a fundamentally complementary capability: the bird's-eye, multi-sensor, persistent viewpoint that roadside systems uniquely possess. Central to our thesis is a spatio-temporal complementarity: fixed roadside sensors excel at temporal depth, accumulating long-term behavioral distributions including rare safety-critical events, while vehicle-borne sensors excel at spatial breadth, sampling diverse scenes across large road networks. This paper presents a vision for Infrastructure-centric World Models (I-WM) in three phases: (I) generative scene understanding with quality-aware uncertainty propagation, (II) physics-informed predictive dynamics with multi-agent counterfactual reasoning, and (III) collaborative world 

### Modeling the Effects of Speed and Red-Light Cameras and Traffic Signal Countdown Timers at Pre-Timed Controlled Intersections on Traffic Flow
- 相关性筛选分：17（启发式）；年份：2025；日期：2025-08-15；OpenAlex cited_by：2
- 作者：Omar Almutairi, Muhammad Imran Khan
- 期刊/会议：Mathematics；链接：https://doi.org/10.3390/math13162615
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要：In this study, the effects of speed and red-light cameras (SRLCs) and traffic signal countdown timers (TSCTs) on the operation of pre-timed signalized intersections were studied through startup lost times (SLTs) and saturation time headways (STHs). The study used the beanplots package version 1.3.1 in R statistical software to graph and find the first STH that occurred in a queue. Then, one-way analysis of variance was used twice to explore the effects of the separate and joint use of SRLCs and TSCTs on the operation of pre-timed signalized intersections. The results show that SRLC use does not have a significant direct impact on the operation of pre-timed signalized intersections, but SRLC interacts negatively with TSCT use. In addition, TSCT use was shown to improve the operation of pre-timed signalized intersections by decreasing the SLT and STH. For SLT, the effect size of TSCT use depends on the presence or absence of SRLC use, and its reduction ranges from 0.5 to 1.25 s per queue

### Cross-camera vehicle trajectory reconstruction in roadside surveillance networks with partial and minimal overlaps
- 相关性筛选分：16（启发式）；年份：2026；日期：2026-03-13；OpenAlex cited_by：1
- 作者：Xi Luo, Haoran Yuan, Zhongfu Jin, Yujie Zhang
- 期刊/会议：Urban Lifeline；链接：https://doi.org/10.1007/s44285-026-00064-9
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要：Cross-camera vehicle trajectory reconstruction is essential for roadside perception systems supporting traffic analysis, safety evaluation, and infrastructure monitoring. In practical deployments, roadside cameras often exhibit partial or minimal overlaps, providing limited spatiotemporal continuity and making cross-camera association challenging. This paper proposes a global trajectory reconstruction framework designed for such roadside surveillance networks. Single-camera trajectories are first extracted and projected into a unified road-plane coordinate system through calibration, enabling metric-level comparison across views. Appearance features and motion cues are then jointly exploited in a multi-stage association strategy that integrates spatiotemporal feasibility and visual similarity. Matched trajectories are stitched and refined using quality-aware alignment and short-gap compensation to generate continuous and physically plausible cross-camera trajectories. Real-world experi

### Infrastructure-Based Cooperative Perception at a Traffic Intersection: Overview and Challenges: Preprint
- 相关性筛选分：16（启发式）；年份：2024；日期：2024-12-04；OpenAlex cited_by：2
- 作者：Faizan Mir, Stanley Young, Rimple Sandhu, Qichao Wang, Charles Tripp, Todd Osborn
- 期刊/会议：OSTI OAI (U.S. Department of Energy Office of Scientific and Technical Information)；链接：https://www.osti.gov/biblio/2479131
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：Recent advancement in autonomous driving vehicles and V2X communication has attracted increasing attention towards Intelligent Transportation Systems to build a safe and reliable traffic intersection. However, most of the systems are still at the initial stages and require significant progress to become a reality. This paper presents an overview of NREL Infrastructure Perception and Control (IPC) framework which is an open-source track-data fusion engine which takes input from infrastructure-based perception sensors and cooperatively shared messages from Connected Autonomous Vehicles (CAVs) and Connected Vehicle (CVs) and the challenges associated with deploying such cooperative perception framework at a four-way traffic intersection in the city of Colorado Springs, CO, USA. The sensor data is collected by deploying two radars and two LiDAR sensors on the IPC mobile lab and two radars on diagonally opposite traffic poles at the proposed intersection. The sensor output results imply the

### HeightFormer: Learning Height Prediction in Voxel Features for Roadside Vision Centric 3D Object Detection via Transformer
- 相关性筛选分：15（启发式）；年份：2026；日期：2026-02-20；OpenAlex cited_by：12
- 作者：Zhang Zhang, Chao Sun, Chao Yue, Da Wen, Yujie Chen, Tianze Wang, Jianghao Leng
- 期刊/会议：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2026.3659806
- 命中检索式：roadside camera BEV 3D object detection
- 摘要：Roadside vision centric 3D object detection has received increasing attention in recent years. It expands the perception range of autonomous vehicles, enhances the road safety. Previous methods focused on predicting per-pixel height rather than depth, making significant gains in roadside visual perception. While it is limited by the perspective property of near-large and far-small on image features, making it difficult for network to understand real dimension of objects in the 3D world. Bird’s Eye View (BEV) features and voxel features present the real distribution of objects in 3D world compared to the image features. However, BEV features tend to lose details due to the lack of explicit height information, and voxel features are computationally expensive. Inspired by this insight, an efficient framework learning height prediction in voxel features via transformer is proposed, dubbed HeightFormer. It groups the voxel features into local height sequences, and utilize attention mechanis

### Roadside Monocular 3D Detection Prompted by 2D Detection
- 相关性筛选分：15（启发式）；年份：2026；日期：2026-03-06；OpenAlex cited_by：3
- 作者：Yechi Ma, Wei Hua, Yanan Li, Shu Kong
- 期刊/会议：IEEE Winter Conference on Applications of Computer Vision；链接：https://doi.org/10.1109/wacv61042.2026.00189
- 命中检索式：roadside camera BEV 3D object detection
- 摘要：Roadside monocular 3D detection requires detecting objects of predefined classes in an RGB frame and predicting their 3D attributes, such as bird’s-eye-view (BEV) locations. It has broad applications in traffic control, vehicle-vehicle communication, and vehicle-infrastructure cooperative perception. To address this task, we introduce Promptable 3D Detector (Pro3D), a novel detector design that leverages 2D detections as prompts. We build our Pro3D upon two key insights. First, compared to a typical 3D detector, a 2D detector is "easier" to train due to fewer loss terms and performs significantly better at localizing objects w.r.t 2D metrics. Second, once 2D detections precisely locate objects in the image, a 3D detector can focus on lifting these detections into 3D BEV, especially when fixed camera pose or scene geometry provide an informative prior. To encode and incorporate 2D detections, we explore three methods: (a) concatenating features from both 2D and 3D detectors, (b) attenti

### CLIFE: Camera-LiDAR Fusion Framework for Edge-Deployable Roadside VRU Perception
- 相关性筛选分：15（启发式）；年份：2026；日期：2026-07-17；OpenAlex cited_by：1
- 作者：Tam Bang, Hoang H. Nguyen, Lei Cheng, Lihao Guo, Siyang Cao, Hussam Abubakr, Tianya Terry Zhang, Austin Harris
- 期刊/会议：arXiv；链接：https://arxiv.org/abs/2607.16154
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：Reliable roadside perception of vulnerable road users (VRUs) remains challenging under occlusions, variable lighting, and diverse weather conditions, particularly under strict edge-computing and latency constraints. Existing multi-sensor fusion systems rely on cloud or server-grade infrastructure, creating a deployment gap at real-world intersections. We present CLIFE, an edge-native camera-LiDAR fusion framework that integrates targetless online calibration and lightweight late-fusion tracking entirely on a single embedded device, without cloud offloading. CLIFE adaptively refines camera-LiDAR alignment on demand and performs multi-sensor fusion and track association with O(N log N) per-frame cost. We deploy CLIFE across 12 signalized intersections in Chattanooga and conduct an in-depth evaluation at a representative intersection using synchronized camera-LiDAR data that spans diverse daytime, nighttime, and weather conditions. Our experiments demonstrate that the fusion architecture 

### Hardware-triggered Time Synchronization of Roadside Multi-lidar, Multi-camera Measurement System for Accurate Data Alignment
- 相关性筛选分：15（启发式）；年份：2026；日期：2026-07-17；OpenAlex cited_by：0
- 作者：Shiva Agrawal, Savankumar Bhanderi, Zhiran Yan, Gordon Elger
- 期刊/会议：arXiv；链接：https://arxiv.org/abs/2607.15889
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：Accurate temporal alignment of heterogeneous sensors is necessary for reliable environment perception in roadside multi-lidar, multi-camera systems, particularly in dense urban traffic. For this purpose, an open-source, simple, modular, and configurable hardware-triggered time-synchronization circuit is presented in this work to perform temporal alignment or accurate time synchronization between a lidar and multiple cameras. In the designed circuit, a lidar synchronization pulse is used as a reference input, and independently programmable, time-delayed trigger pulses are generated for each camera, allowing flexible adaptation to varying sensor setups and mounting geometries. A series of experiments is conducted on a roadside-mounted perception system comprised of lidar and three cameras, in which the trigger delay is systematically varied, and its impact on spatial-temporal alignment is evaluated. For different classes of road users, the overlap between lidar point cloud measurements a

### Digital twin intersection based on roadside multi-sensor data fusion
- 相关性筛选分：15（启发式）；年份：2025；日期：2025-01-01；OpenAlex cited_by：8
- 作者：Yuhang Wang, Yanzhan Chen, Liang Zheng
- 期刊/会议：Digital Transportation and Safety；链接：https://doi.org/10.48130/dts-0025-0023
- 命中检索式：traffic digital twin roadside perception world model
- 摘要：Digital twin technology is pivotal in the advancement of smart cities and autonomous driving due to its unique capabilities in virtual-reality integration, interactive control, and predictive analysis. The primary enabler for achieving advanced transportation digital twins lies in enhancing environmental sensing capabilities, with multi-sensor data fusion emerging as a widely adopted strategy to improve sensing performance. However, existing research has predominantly focused on onboard systems, leaving roadside sensor deployment and roadside multi-sensor data fusion strategies insufficiently explored. Recognizing the potential advantages of roadside sensor systems, such as broader sensory field coverage and reduced occlusion. This study investigates the integration of roadside multi-sensor data fusion with digital twin technology in the transportation domain. Consequently, this paper introduces an innovative intersection digital twin system developed through a simulation-based approac

### Edge Assisted Multi-Camera Vehicle Tracking Framework for Real-Time and Scalable Deployment
- 相关性筛选分：15（启发式）；年份：2025；日期：2025-11-17；OpenAlex cited_by：1
- 作者：Lin, Yuqiang, Lockyer, Sam, Zhang, Shucheng, Stanek, Florian, Zarbock, Markus, Evans, Adrian, Wenbin Li, Wang, Yinhai
- 期刊/会议：arXiv；链接：https://arxiv.org/abs/2511.13904
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要：Cameras are a core sensing modality in modern intelligent transportation systems (ITS), providing rich visual information on road-user activities. Multi-Camera Vehicle Tracking (MCVT) uses this data to reconstruct vehicle trajectories across camera networks, supporting applications such as traffic flow prediction and optimisation. However, most existing MCVT studies emphasise tracking accuracy while paying limited attention to real-time performance and scalability, both essential for real-world and city-scale deployment. To address this gap, we propose Edge-Assisted, Scalable and Efficient MCVT (EASE-MCVT), a distributed edge--server framework designed for real-time throughput and scalable operation. On the edge side, each camera stream is processed through object detection, single-camera tracking, geo-mapping and feature extraction, while only lightweight metadata, including vehicle locations and appearance features, is sent to the central server for cross-camera association. To impro

### RLCFormer: Automatic roadside LiDAR-Camera calibration framework with transformer
- 相关性筛选分：15（启发式）；年份：2024；日期：2024-09-26；OpenAlex cited_by：9
- 作者：Rui Tian, Xuefeng Bao, Yunli Chen, Feng Liu, Yiqiang Zhen, Yong Li
- 期刊/会议：Heliyon；链接：https://doi.org/10.1016/j.heliyon.2024.e38506
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：LiDAR-Camera fusion is pivotal for perceiving and understanding complex traffic environments, particularly valuable in autonomous driving and traffic monitoring. Traditional calibration algorithms, primarily designed for onboard sensors, are inadequate for roadside setups where sensors are positioned higher and more dispersed. To address this challenge, we introduce the RLCFormer, a Transformer-based network specifically tailored for precise calibration of roadside sensors. This method innovatively integrates depth and RGB features, utilizing correlation layers and a Transformer decoder to accurately match features across modalities. Evaluated on the DAIR-V2X-I Roadside 3D detection dataset, the RLCFormer achieves an average translation error of 3.3187 cm and a rotation error of 0.0469°, surpassing existing methods. Our approach significantly enhances scene representation and calibration precision, offering a robust solution for roadside sensor calibration and advancing the state of th

### A Multi-Scene Roadside Lidar Benchmark towards Digital Twins of Road Intersections
- 相关性筛选分：15（启发式）；年份：2024；日期：2024-10-18；OpenAlex cited_by：7
- 作者：Miao Tang, Dianyu Yu, Peiguang Li, Chengwen Song, Pu Zhao, Xiao Wen, Nengcheng Chen
- 期刊/会议：ISPRS annals of the photogrammetry, remote sensing and spatial information sciences；链接：https://doi.org/10.5194/isprs-annals-x-4-2024-341-2024
- 命中检索式：traffic digital twin roadside perception world model
- 摘要：In recent years, the evolution of digital twin technology has paved the way for the construction of intelligent holographic intersections. This can be facilitated by utilizing precise point clouds from roadside lidar. With its capability of real-time monitoring, lidar plays a crucial role in enhancing intersection perception, enabling precise detection and tracking of road objects, as well as providing accurate speed estimates. Despite the introduction of few roadside lidar datasets aimed at enhancing supervised learning algorithms, their applicability to intelligent intersection monitoring remains limited. To address this, this paper presents an Intelligent Intersections (Int2sec) dataset, which exhibits several salient features: 1) it encompasses a broad array of urban intersection scenarios accompanied by a substantial quantity of object annotations; 2) the deployment of dual lidar stations facilitates a thorough scanning of scenes, thereby ensuring expansive scene coverage and miti

### TempoBEV: explicit motion modeling and velocity-aware fusion for roadside monocular 3D object detection
- 相关性筛选分：14（启发式）；年份：2026；日期：2026-06-19；OpenAlex cited_by：0
- 作者：Haoyun Zhang, Wen Gang Yang, Aiping Pang, Qianchuan Zhao
- 期刊/会议：Measurement Science and Technology；链接：https://doi.org/10.1088/1361-6501/ae7aa6
- 命中检索式：roadside camera BEV 3D object detection
- 摘要：In roadside monocular 3D detection, existing bird’s-eye view (BEV) methods only leverage single frames, overlooking the inter-frame geometric consistency inherent in fixed-camera continuous observations. This neglected temporal cue leads to inaccurate localization of dynamic objects and temporally inconsistent false responses from static backgrounds. To address this, we propose TempoBEV, a temporally enhanced detection framework based on explicit motion prior modeling. Its core MotionBEV module constructs a height-hypothesis-based temporal cost volume, combined with ConvGRU and illumination-invariant features, to predict pixel-level binary motion state, discrete velocity direction, and speed magnitude. These discrete priors are then embedded into continuous semantics and injected into BEV representation via motion-state-probability-modulated deformable cross-attention. On V2X-Seq-SPD, TempoBEV achieves 73.36% Moderate 3D AP for vehicles and 73.43% for cyclists, surpassing CoBEV by 6.42

### Multi-Modal LLMs and Multi-Camera Tracking across an Edge- Fog-Cloud Architecture: Toward Inclusive Smart Urban Mobility
- 相关性筛选分：14（启发式）；年份：2026；日期：2026-03-09；OpenAlex cited_by：0
- 作者：Mourad Raif, Abdessamad El Rharras, Rachid Saadane, Abdellah Chehri
- 期刊/会议：Research Square；链接：https://doi.org/10.21203/rs.3.rs-8952135/v1
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要：The integration of Generative Artificial-Intelligence (Gen-AI) with edge computing techniques opens a large spectrum of opportunities in intelligent transportation system (ITS), where emerging mobility infrastructures can significantly benefit vulnerable road users, and specifically visually impaired people (VIP). In this paper, we propose a human-aware, three-tier Edge-Fog-Cloud architecture which unlocks mutual recognition between vehicles and visually impaired individuals, through distributed multimodal perception, reasoning, and communication. Compared to conventional centralized frameworks, this framework presents the interaction of multi-camera tracking, multimodal large language models (MLLMs), and Generative AI in a coherent, latency-aware processes. At the Edge perception detectors reinforce privacy-preserving embeddings, and bidirectional lightweight-based communication protocols between pedestrians, and vehicles. The results are passed to the Fog level to process cross-camer

### Traffic signal control for connected intersections using shared traffic information to minimize network-wide fuel consumption
- 相关性筛选分：14（启发式）；年份：2026；日期：2026-08-28；OpenAlex cited_by：0
- 作者：Minjung Kim, Hwan‐Sik Yoon
- 期刊/会议：Sustainable Cities and Society Advances；链接：https://doi.org/10.1016/j.scsadv.2026.100099
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要：Improving the energy efficiency of traffic networks is important for sustainable mobility. In urban settings, a significant amount of energy is lost due to stop-and-go operations at signalized intersections. To improve traffic flow and reduce vehicle stops, extensive research has been conducted using mathematical models, simplified network models, and real-world traffic networks. Among these approaches, traffic signal optimization based on real-world networks combined with advanced sensing systems has gained attention as a practical solution for urban implementation. In this study, a new traffic signal control method is proposed to minimize network-wide fuel consumption in a connected intersection environment equipped with advanced sensing systems capable of detecting incoming vehicle flows at multiple intersections. By sharing traffic information among adjacent intersections, traffic flow can be further improved compared to conventional approaches in which each intersection operates i

### Fixing the Twin, Not the Detector: Sim-to-Real Roadside LiDAR Detection from Digital-Twin Data
- 相关性筛选分：14（启发式）；年份：2026；日期：2026-11-19；OpenAlex cited_by：0
- 作者：Kuanlin Chen, Feng-jui Kuo
- 期刊/会议：arXiv；链接：https://arxiv.org/abs/2611.26035
- 命中检索式：traffic digital twin roadside perception world model
- 摘要：Roadside LiDAR detectors are expensive to train on real labels, and digital twins promise to replace these labels, but a detector trained on a twin meets a different sensor, different objects and different annotation conventions on the real site. We describe the pipeline that placed first in the LUMPI track of the UrbanTwin Sim2Real LiDAR Challenge (IEEE BigData 2026 Cup, 0.5541 combined score) and fifth on its V2X-Real track (0.8102). Every detector is a CenterPoint model trained only on synthetic data, on a single 8 GB laptop GPU. Most of the gain came from correcting differences between the twin and the real site rather than from the detector. We align the twin's coordinates, point density and box convention with the test sensor, generate the pedestrians and riders that the twins lack, plus street clutter as unlabeled negatives, and rebuild twin objects at real size and real point density. A non-learned resampling to the per-cell point density of unlabeled real frames lifts LUMPI re

### Behavior-Grounded Lane Representation Learning for Multi-Task Traffic Digital Twins
- 相关性筛选分：14（启发式）；年份：2026；日期：2026-05-03；OpenAlex cited_by：0
- 作者：Rei Tamaru, Pei Li, Bin Ran
- 期刊/会议：arXiv；链接：https://arxiv.org/abs/2605.01901
- 命中检索式：traffic digital twin roadside perception world model
- 摘要：Traffic digital twins are powerful tools for advanced traffic management, and most systems are built on static geometric representations. However, these representations fail to capture the dynamic functional semantics required for behavior-aware reasoning, such as how a lane operates under complex traffic conditions. To address this gap, we introduce GeoLaneRep, a behavior-grounded lane representation learning framework for traffic digital twins. GeoLaneRep jointly encodes static lane geometry, observed vehicle trajectories, and operational descriptors into a shared, cross-camera semantic embedding. The encoder is trained with a joint objective combining contrastive cross-camera alignment, auxiliary role supervision, and temporal anomaly detection. Across 16 roadside cameras and 132 lanes, the learned embeddings achieve a $0.004$ lateral-rank error and an edge-role F1 of $1.000$ in zero-shot cross-camera matching, and an AUROC of $0.991$ for window-level anomaly detection. We further s

### Digital-Twin Losses for Lane-Compliant Trajectory Prediction at Urban Intersections
- 相关性筛选分：14（启发式）；年份：2026；日期：2026-03-04；OpenAlex cited_by：0
- 作者：Kuo-Yi Chao, Erik Leo Haß, Melina Gegg, Jiajie Zhang, Ralph H. Rasshofer, Alois Knoll
- 期刊/会议：arXiv；链接：http://arxiv.org/abs/2603.05546
- 命中检索式：traffic digital twin roadside perception world model
- 摘要：Accurate and safety-conscious trajectory prediction is a key technology for intelligent transportation systems, especially in V2X-enabled urban environments with complex multi-agent interactions. In this paper, we created a digital twin-driven V2X trajectory prediction pipeline that jointly leverages cooperative perception from vehicles and infrastructure to forecast multi-agent motion at signalized intersections. The proposed model combines a Bi-LSTM-based generator with a structured training objective consisting of a standard mean squared error (MSE) loss and a novel twin loss. The twin loss encodes infrastructure constraints, collision avoidance, diversity across predicted modes, and rule-based priors derived from the digital twin. While the MSE term ensures point-wise accuracy, the twin loss penalizes traffic rule violations, predicted collisions, and mode collapse, guiding the model toward scene-consistent and safety-compliant predictions. We train and evaluate our approach on rea

### IROAM: Improving Roadside Monocular 3D Object Detection Learning from Autonomous Vehicle Data Domain
- 相关性筛选分：14（启发式）；年份：2025；日期：2025-05-19；OpenAlex cited_by：0
- 作者：Zhe Wang, Xiaoliang Huo, Siqi Fan, Jingjing Liu, Ya-Qin Zhang, Yan Wang
- 期刊/会议：Proceedings - IEEE International Conference on Robotics and Automation/Proceedings；链接：https://doi.org/10.1109/icra55743.2025.11127814
- 命中检索式：roadside camera BEV 3D object detection
- 摘要：In autonomous driving, The perception capabilities of the ego-vehicle can be improved with roadside sensors, which can provide a holistic view of the environment. However, existing monocular detection methods designed for vehicle cameras are not suitable for roadside cameras due to viewpoint domain gaps. To bridge this gap and Improve ROAdside Monocular 3D object detection, we propose IROAM, a semantic-geometry decoupled contrastive learning framework, which takes vehicle-side and roadside data as input simultaneously. IROAM has two significant modules. In-Domain Query Interaction module utilizes a transformer to learn content and depth information for each domain and outputs object queries. Cross-Domain Query Enhancement To learn better feature representations from two domains, Cross-Domain Query Enhancement decouples queries into semantic and geometry parts and only the former is used for contrastive learning. Experiments demonstrate the effectiveness of IROAM in improving roadside d

### A Virtual Method for Assessing Risk Monitoring Performance of Cooperative Roadside Sensing Units at Intersections
- 相关性筛选分：14（启发式）；年份：2025；日期：2025-10-23；OpenAlex cited_by：0
- 作者：Yubing Zheng, Buyi Zhao, Yang Ma, Zhongxiang Feng
- 期刊/会议：COTA International Conference of Transportation Professionals (CICTP)；链接：https://doi.org/10.1061/9780784486269.096
- 命中检索式：traffic digital twin roadside perception world model
- 摘要：The performance of Roadside Sensing Units (RSUs) in monitoring traffic safety risks varies significantly with placements. This study proposes a framework for virtually assessing risk monitoring capabilities of multiple RSUs at intersections. Initially, real-world trajectory data were integrated with a static three-dimensional environment model to reconstruct offline digital twin scenarios. Then, a procedure was established to simulate cooperative trajectory perception under sensing constraints. To overcome the evaluation inefficiency of continuous simulation, a deep neural network (DNN) was employed to generate co-perceived trajectories for any specified RSU placement. A TTC-based cross-entropy metric assessing the similarity between real-world and perceived traffic conflicts was proposed to quantify RSUs’ risk monitoring performance. Finally, the effectiveness and efficiency of the proposed method were validated using the CitySim data set. This framework can serve as a tool for pre-es

### MonoGAE: Roadside Monocular 3D Object Detection With Ground-Aware Embeddings
- 相关性筛选分：14（启发式）；年份：2024；日期：2024-06-21；OpenAlex cited_by：68
- 作者：Lei Yang, Xinyu Zhang, Jiaxin Yu, Jun Li, Tong Zhao, Li Wang, Yi Huang, Chuang Zhang
- 期刊/会议：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2024.3412759
- 命中检索式：roadside camera BEV 3D object detection
- 摘要：Although the majority of recent autonomous driving systems concentrate on developing perception methods based on ego-vehicle sensors, there is an overlooked alternative approach that involves leveraging intelligent roadside cameras to help extend the ego-vehicle perception ability beyond the visual range. We discover that most existing monocular 3D object detectors rely on the ego-vehicle prior assumption that the optical axis of the camera is parallel to the ground. However, the roadside camera is installed on a pole with a pitched angle, which makes the existing methods not optimal for roadside scenes. In this paper, we introduce a novel framework for Roadside Monocular 3D object detection with ground-aware embeddings, named MonoGAE. Specifically, the ground plane is a stable and strong prior knowledge due to the fixed installation of cameras in roadside scenarios. In order to reduce the domain gap between the ground geometry information and high-dimensional image features, we employ

### Extracting Vehicle Trajectories from Partially Overlapping Roadside Radar
- 相关性筛选分：14（启发式）；年份：2024；日期：2024-07-17；OpenAlex cited_by：14
- 作者：Max Schrader, Alexander M. Hainen, Joshua A. Bittle
- 期刊/会议：Sensors；链接：https://doi.org/10.3390/s24144640
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：This work presents a methodology for extracting vehicle trajectories from six partially-overlapping roadside radars through a signalized corridor. The methodology incorporates radar calibration, transformation to the Frenet space, Kalman filtering, short-term prediction, lane-classification, trajectory association, and a covariance intersection-based approach to track fusion. The resulting dataset contains 79,000 fused radar trajectories over a 26-h period, capturing diverse driving scenarios including signalized intersections, merging behavior, and a wide range of speeds. Compared to popular trajectory datasets such as NGSIM and highD, this dataset offers extended temporal coverage, a large number of vehicles, and varied driving conditions. The filtered leader-follower pairs from the dataset provide a substantial number of trajectories suitable for car-following model calibration. The framework and dataset presented in this work has the potential to be leveraged broadly in the study o

### RopeBEV: A Multi-Camera Roadside Perception Network in Bird's-Eye-View
- 相关性筛选分：14（启发式）；年份：2024；日期：2024-09-18；OpenAlex cited_by：10
- 作者：Jinrang Jia, Guangqi Yi, Shi, Yifeng
- 期刊/会议：arXiv；链接：http://arxiv.org/abs/2409.11706
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：Multi-camera perception methods in Bird's-Eye-View (BEV) have gained wide application in autonomous driving. However, due to the differences between roadside and vehicle-side scenarios, there currently lacks a multi-camera BEV solution in roadside. This paper systematically analyzes the key challenges in multi-camera BEV perception for roadside scenarios compared to vehicle-side. These challenges include the diversity in camera poses, the uncertainty in Camera numbers, the sparsity in perception regions, and the ambiguity in orientation angles. In response, we introduce RopeBEV, the first dense multi-camera BEV approach. RopeBEV introduces BEV augmentation to address the training balance issues caused by diverse camera poses. By incorporating CamMask and ROIMask (Region of Interest Mask), it supports variable camera numbers and sparse perception, respectively. Finally, camera rotation embedding is utilized to resolve orientation ambiguity. Our method ranks 1st on the real-world highway

### HeightFormer: A Semantic Alignment Monocular 3D Object Detection Method from Roadside Perspective
- 相关性筛选分：14（启发式）；年份：2024；日期：2024-10-10；OpenAlex cited_by：2
- 作者：Pei Liu, Zihao Zhang, Haipeng Liu, Nanfang Zheng, Meixin Zhu, Ziyuan Pu
- 期刊/会议：arXiv；链接：http://arxiv.org/abs/2410.07758
- 命中检索式：roadside camera BEV 3D object detection
- 摘要：The on-board 3D object detection technology has received extensive attention as a critical technology for autonomous driving, while few studies have focused on applying roadside sensors in 3D traffic object detection. Existing studies achieve the projection of 2D image features to 3D features through height estimation based on the frustum. However, they did not consider the height alignment and the extraction efficiency of bird's-eye-view features. We propose a novel 3D object detection framework integrating Spatial Former and Voxel Pooling Former to enhance 2D-to-3D projection based on height estimation. Extensive experiments were conducted using the Rope3D and DAIR-V2X-I dataset, and the results demonstrated the outperformance of the proposed algorithm in the detection of both vehicles and cyclists. These results indicate that the algorithm is robust and generalized under various detection scenarios. Improving the accuracy of 3D object detection on the roadside is conducive to buildi

### Multi-camera Vehicle Tracking and Recognition with Multimodal Contrastive Domain Sharing GAN and Topological Embeddings
- 相关性筛选分：14（启发式）；年份：2024；日期：2024-04-04；OpenAlex cited_by：0
- 作者：D.S. Rao Rakhi Madhukararao Joshi
- 期刊/会议：Journal of Electrical Systems；链接：http://dx.doi.org/10.52783/jes.1532
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要：Tracking vehicles across a city using a network of multiple cameras are pivotal for enhancing urban and traffic management systems. However, this task is riddled with challenges such as wide geographical coverage, frequent view obstructions, and the diverse appearances of vehicles from various angles. To address these complexities, the proposed solution, dubbed Overlapped Vehicle Detection and Tracking using Multimodal Contrastive Domain Sharing Generative Adversarial Network optimized with Efficient Multi-camera system (MCDS-GAN), leverages cutting-edge techniques from computer vision, image processing, machine learning, and sensor fusion. This advanced system detects and tracks vehicles even in scenarios where multiple camera views overlap, making it applicable across domains like traffic management, surveillance, and autonomous vehicles. The methodology involves utilizing datasets like Common Objects in Context and ImageNet for training. Detection and tracking are performed using th

### Distributed Traffic State Estimation in Connected Vehicle and Roadside Infrastructure Networks
- 相关性筛选分：13（启发式）；年份：2026；日期：2026-07-10；OpenAlex cited_by：0
- 作者：Vincent de Heij, M. Umar B. Niazi, Saeed Ahmed, Karl Henrik Johansson
- 期刊/会议：arXiv；链接：https://arxiv.org/abs/2607.09874
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要：This paper proposes a distributed traffic state estimation framework that combines infrastructure sensors and connected vehicles as cooperative sensing nodes. Using Vehicle-to-Everything (V2X) communication, nearby nodes exchange local estimates and update them through a distributed Kalman filter designed for a second-order macroscopic traffic flow model. A consensus step fuses heterogeneous information across the network, while projection steps enforce physically consistent traffic states. We evaluate the method on HighD and NGSIM data, and on microscopic SUMO simulations that capture transient congestion. The results show accurate reconstruction of highway traffic states and detection of nonlinear shockwave dynamics, even with sparse infrastructure sensing and intermittent vehicular connectivity. A statistical analysis further shows how CV penetration rate, V2X communication range, and infrastructure deployment affect estimation accuracy. In particular, with 10% CV penetration, V2X r

### Risk-aware deployment of heterogeneous roadside sensors for vehicle-infrastructure cooperative sensing
- 相关性筛选分：13（启发式）；年份：2026；日期：2026-10-28；OpenAlex cited_by：0
- 作者：志航 许, Ying Gao, Chenglin Liu, Haijun Zhou, Zhigang Xu, Xiaobo Qu
- 期刊/会议：Computer-Aided Civil and Infrastructure Engineering；链接：https://doi.org/10.1016/j.cacaie.2026.100260
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：Roadside sensor deployment in cooperative vehicle-infrastructure systems must reconcile two distinct incident detection mechanisms. For a sustained complete-blockage reference incident, indirect fixed-sensor detection is represented by upstream queue-front propagation with distance-dependent delays, whereas connected vehicles (CVs) provide stochastic sensing governed by traffic demand and penetration rate. Existing models rarely integrate these mechanisms within a unified safety-oriented framework. This study develops a risk-aware framework for heterogeneous sensor deployment in hybrid sensing networks. Fixed-sensor delay is quantified by accumulating shockwave travel time, while CV delay is represented by a locally constant-rate Poisson model and a model-based first-arrival quantile. Their interaction determines a specified quantile of the reference hybrid response time for each cell, which is weighted by a composite spatial priority coefficient and aggregated into a network-wide surr

### Innovative Method for Vehicle Queue Estimation at Traffic Signals Using Roadside Sensors
- 相关性筛选分：13（启发式）；年份：2026；日期：2026-05-31；OpenAlex cited_by：0
- 作者：Sheela Rani C M
- 期刊/会议：International Journal for Research in Applied Science and Engineering Technology；链接：https://doi.org/10.22214/ijraset.2026.82514
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要：Rapidly escalating urban traffic congestion demands intelligent, sensor-driven approaches to traffic signal management. Conventional fixed-timer traffic signals allocate uniform phase durations irrespective of prevailing vehicle density, generating unnecessarily prolonged queues, excessive fuel consumption, and heightened greenhouse-gas emissions. This paper presents a structured survey of ten contemporary research works spanning 2019 to 2026 that address vehicle queue estimation and adaptive signal control at urban intersections through roadside sensing, computer vision, and artificial intelligence. The surveyed studies encompass YOLO-based deep learning detection frameworks, fuzzy logic inference controllers, reinforcement learning optimization agents, and hybrid IoT-integrated architectures. Each work is reviewed for its methodological novelty, performance outcomes, simulation environments, and operational limitations. A comparative analysis table consolidates key metrics across stu

### Decentralized Cycle-Free Game-Theoretic Adaptive Traffic Signal Control: Model Enhancement and Testing on Isolated Signalized Intersections
- 相关性筛选分：13（启发式）；年份：2025；日期：2025-10-14；OpenAlex cited_by：5
- 作者：Amr K. Shafik, Hesham A. Rakha
- 期刊/会议：Sensors；链接：https://doi.org/10.3390/s25206339
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要：This research enhances and evaluates the performance of a Decentralized Nash Bargaining (DNB) adaptive traffic signal controller that operates a flexible National Electrical Manufacturers Association (NEMA) phasing and timing scheme responding dynamically to fluctuating traffic demands. The DNB controller is enhanced to (1) use traffic density estimates instead of queues to optimize signal timings; (2) to consider the eight-phase two-ring NEMA controller configuration within the game-theoretic approach; and (3) to consider dynamically adaptable control time steps. The enhanced DNB controller is benchmarked against (1) a fixed-time traffic signal control using the state-of-practice Webster's method and an emerging Laguna-Du-Rakha (LDR) method for computing the optimum cycle length; (2) a state-of-the-practice actuated traffic signal control; and (3) a state-of-the-art reinforcement learning (RL) traffic signal controller presented in the literature. The controller is tested on two isola

### Evaluation and Enhancement of Al-Warda Signalized Intersection Using Traffic Simulation Software
- 相关性筛选分：13（启发式）；年份：2025；日期：2025-06-29；OpenAlex cited_by：0
- 作者：Esraa R. Al-gurah
- 期刊/会议：Journal of University of Babylon for Engineering Sciences；链接：https://journalofbabylon.com/index.php/JUBES/article/view/5758
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要：Urban intersection is essential to the effectiveness of road networks, particularly in regions that are close to important services like government buildings, schools, and hospitals. A crucial intersection with frequent traffic jams and operational inefficiencies is the Al-Warda signalized intersection, which is situated in the center of Samawah city. The intersection still operates at an inadequate Level of Service (LOS F) even with fixed-time traffic lights, indicating the urgent need for action. This study fills this gap by using a simulation-based methodology to assess and enhance the Al-Warda intersection's performance. Two well-known traffic simulation programs are used in the study: VISSIM, which simulates traffic in great detail at the microscopic level, and Synchro 8, which does deterministic analysis based on the Highway Capacity Manual (HCM). Using video footage taken during peak hours throughout a week, the case study focuses on real-world settings. In order to create preci

### RESOLVE: A Multi-resolution and Multi-modal Dataset for Roadside Cooperative Perception
- 相关性筛选分：12（启发式）；年份：2026；日期：2026-10-02；OpenAlex cited_by：1
- 作者：Shaozu Ding, 吕松 Lü Song, Marco De Vincenzi, Dajiang Suo
- 期刊/会议：Lecture notes in computer science；链接：https://doi.org/10.1007/978-3-032-37520-9_12
- 命中检索式：roadside cooperative perception camera lidar radar

### 3D digital twin modeling of arterial traffic flow using trajectory data from roadside LiDAR for C-V2X applications
- 相关性筛选分：12（启发式）；年份：2026；日期：2026-01-01；OpenAlex cited_by：1
- 作者：Anjiang Chen
- 期刊/会议：Rutgers University Community Repository (Rutgers University)；链接：https://www.proquest.com/LegacyDocView/DISSNUM/32574071
- 命中检索式：traffic digital twin roadside perception world model
- 摘要：Cellular Vehicle-to-Everything (C-V2X) is the prevailing technology of Connected Vehicle (CV) technologies that uses cellular 4G or 5G network to deliver CV Society of Automotive Engineers (SAE) J2735 and J3224 messages to enable a wide range of traffic safety, mobility, and environmental applications as recommended by the U.S. Department of Transportation. Recently, with the rapid development roadside high-resolution sensing technologies, such as LiDAR (Light Detection and Ranging) and deep-learning-based computer vision sensors, the deployment of C-V2X applications no longer relying on trajectories reported by on-board units (OBUs) in vehicles but based on the complete trajectory data from roadside sensors allowing the "Day 1" application deployment schema where CAV applications are be turned on instantly for any users rather than waiting for slow increase of OBU penetration into the traffic. In such a Day-1 deployment scheme, High-resolution sensors such as roadside LiDAR can detect

### Spatiotemporal Calibration, Fusion Strategies, and Future Sensing Modalities for Robust Roadside 3-D Object Detection: A Review
- 相关性筛选分：12（启发式）；年份：2026；日期：2026-09-17；OpenAlex cited_by：0
- 作者：Haolin Shen, Xiaopeng Hu, Xuyang Li, Di Yuan, Rui Chen
- 期刊/会议：IEEE Sensors Journal；链接：https://doi.org/10.1109/jsen.2026.3733081
- 命中检索式：roadside camera BEV 3D object detection
- 摘要：Infrastructure-based perception systems are pivotal to the advancement of Vehicle-to-Everything (V2X) cooperative autonomous driving, providing a comprehensive macroscopic perspective that mitigates the blind spots and limited sensing horizon inherent to onboard sensors. LiDAR and camera fusion has become the mainstream solution for reliable traffic monitoring. By leveraging complementary geometric and semantic information, this approach significantly enhances 3D object detection performance. However, unlike vehicle-side perception, roadside systems confront unique challenges regarding long-term robustness, specifically spatiotemporal misalignment caused by the mechanical instability of sensor poles and feature degradation under adverse weather conditions. This paper provides a comprehensive survey of technologies aimed at achieving robust roadside 3D object detection. First, we systematically review existing infrastructure-side datasets, revealing a critical scarcity of data covering 

### Towards Roadside Multi-modal Fusion under Challenging Weather: A Large-scale Real-World Dataset and Robust Cooperative Perception Method
- 相关性筛选分：12（启发式）；年份：2026；日期：2026-11-19；OpenAlex cited_by：0
- 作者：Bowen Wang, Zhenhao Wang, Hao Liu, Wei Gong, Mingyu Wu, Lei Yang, Chen Lv, Hongcheng Huang
- 期刊/会议：Scientific Data；链接：https://doi.org/10.1038/s41597-026-08810-y
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：Roadside perception sensors, e.g., LiDAR, cameras, and radar, serve as core front-end devices in Intelligent Transportation Systems (ITS), and their perception accuracy and robustness directly affect the effectiveness and reliability of downstream traffic applications. Compared with multi-modal perception systems deployed on vehicles, roadside sensing systems operate from elevated viewpoints and cover significantly larger spatial regions, thereby imposing more stringent requirements on perception precision. In particular, long-range object detection and small-scale target recognition become more challenging, while the heterogeneity across sensing modalities further complicates precise cross-modal alignment and multi-modal fusion. Nowadays, a number of multi-modal perception datasets have been introduced for training and evaluating roadside perception models. Building upon these valuable efforts, this work aims to further explore roadside perception with more comprehensive sensing modal

### Joint optimization of roadside monitoring sensor placement and environmental editing for cost-effective cooperative perception
- 相关性筛选分：12（启发式）；年份：2026；日期：2026-09-16；OpenAlex cited_by：0
- 作者：Yang Ma, Mingyuan Li, Yubing Zheng, Shuyi Wang, Jiajia Chen, Said M. Easa
- 期刊/会议：Computer-Aided Civil and Infrastructure Engineering；链接：https://doi.org/10.1016/j.cacaie.2026.100230
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：Optimizing the placement of roadside monitoring sensors (RMS) is essential for enhancing cooperative perception (CoP) in intelligent transportation systems. However, existing approaches primarily rely on increasing sensor quantity or hardware specifications to mitigate occlusions, overlooking the potential of proactively modifying the physical environment. To address this gap, we propose a synergistic optimization framework that jointly coordinates RMS deployment and strategic environmental editing within a digital-twin environment reconstructed from real-world point cloud data. By treating static obstacles as controllable variables, we formulate a budget-constrained, dual-layer optimization problem. To solve it efficiently, we develop a knowledge-guided cooperative co-evolutionary algorithm (KGCCA) that integrates ray-tracing feedback and artificial potential field theory, forming a heuristic optimization strategy to identify severe occlusions and guide sensor placement. Extensive exp

### A Corridor-Scale CARLA-VISSIM Co-Simulation Framework for Multi-Intersection Urban Traffic
- 相关性筛选分：12（启发式）；年份：2026；日期：2026-06-13；OpenAlex cited_by：0
- 作者：Sima Ashayer, Austin Haris, Mina Sartipi
- 期刊/会议：arXiv；链接：https://arxiv.org/abs/2606.15431
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要：This paper presents an implemented CARLA-VISSIM co-simulation framework for an urban corridor comprising approximately fifteen connected intersections centered on Martin Luther King Jr. Boulevard in Chattanooga, Tennessee. The system integrates CARLA 0.10.0 Unreal Engine 5 with PTV VISSIM 2026 through a bidirectional, step-synchronized interface that couples VISSIM's microscopic vehicle, pedestrian, and signal-controller logic with CARLA's high-fidelity 3D rendering. A LiDAR-derived elevation model and RoadRunner-based High Definition (HD) map provide terrain-accurate road geometry deployed consistently across both simulators. The framework incorporates explicit actor ownership, mirrored lifecycle management, coordinate reconciliation, and a latest-state-per-actor update policy, enabling stable interaction between VISSIM-controlled traffic and a CARLA-controlled ego vehicle. A corridor-scale case study demonstrates consistent traffic-signal mirroring, synchronized vehicle-pedestrian in

### A Deployable Dual-Mode Vision Framework for Adaptive Intersection Control and Traffic Analytics
- 相关性筛选分：12（启发式）；年份：2026；日期：2026-09-01；OpenAlex cited_by：0
- 作者：Mustafa Fatih Şen, Halûk Gümüşkaya, Sertaç Akalın
- 期刊/会议：International Artificial Intelligence and Data Processing Symposium (IDAP)；链接：https://doi.org/10.1109/idap71869.2026.11727898
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要：Urban intersections require adaptive sensing without the installation and maintenance burden of road-embedded detectors. This paper presents a deployable dual-mode vision framework that combines VD-RT for edge-based traffic-demand sensing with VD-OffLine for post-event analytics. The framework supplies presence and demand inputs to existing traffic-signal controllers but does not optimize signal timing. IP-camera streams are processed using SSD Inception v2, Faster R-CNN Inception v2, and CenterNet ResNet-50 FPN detectors, followed by Kalman-filter tracking, virtual-loop activation, queue estimation, trajectory extraction, and origin–destination analysis. Across successive system generations, the working dataset expanded to 108,000 annotated images across 10 traffic-object classes through targeted minority-class augmentation. On a junction-disjoint development recording used to select the inference configuration, multiscale inference achieved a macro mean average precision of 0.344 and

### MamV2XCalib: V2X-based Target-Less Infrastructure Camera Calibration with State Space Model
- 相关性筛选分：12（启发式）；年份：2025；日期：2025-10-19；OpenAlex cited_by：6
- 作者：Zhu Y, Zhe Wang, Yan Wang
- 期刊/会议：IEEE/CVF International Conference on Computer Vision (ICCV)；链接：https://doi.org/10.1109/iccv51701.2025.02478
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要：As cooperative systems that leverage roadside cameras to assist autonomous vehicle perception become increasingly widespread, large-scale precise calibration of infrastructure cameras has become a critical issue. Traditional manual calibration methods are often time-consuming, labor-intensive, and may require road closures. This paper proposes MamV2XCalib, the first V2X-based infrastructure camera calibration method with the assistance of vehicle-side LiDAR. MamV2XCalib only requires autonomous vehicles equipped with LiDAR to drive near the cameras to be calibrated in the infrastructure, without the need for specific reference objects or manual intervention. We also introduce a new targetless LiDAR-camera calibration method, which combines multi-scale features and a 4D correlation volume to estimate the correlation between vehicle-side point clouds and roadside images. We model the temporal information and estimate the rotation angles with Mamba, effectively addressing calibration fail

### 2.5D Object Detection for Intelligent Roadside Infrastructure
- 相关性筛选分：12（启发式）；年份：2025；日期：2025-11-18；OpenAlex cited_by：4
- 作者：Nikolai Polley, Yacin Boualili, Ferdinand Mütsch, Maximilian Zipft, Tobias Fleck, J. Marius Zöllner
- 期刊/会议：IEEE International Conference on Intelligent Transportation Systems (ITSC)；链接：https://doi.org/10.1109/itsc60802.2025.11423245
- 命中检索式：roadside camera BEV 3D object detection
- 摘要：On-board sensors of autonomous vehicles can be obstructed, occluded, or limited by restricted fields of view, complicating downstream driving decisions. Intelligent roadside infrastructure perception systems, installed at elevated vantage points, can provide wide, unobstructed intersection coverage, supplying a complementary information stream to autonomous vehicles via vehicle-to-everything (V2X) communication. However, conventional 3D object-detection algorithms struggle to generalize to the domain shift introduced by top-down perspectives and steep camera angles. We introduce a 2.5D object detection framework, tailored specifically for roadside infrastructure cameras. Unlike conventional 2D or 3D object detection, we employ a prediction approach to detect ground planes of vehicles as parallelograms in the image frame. The parallelogram preserves the planar position, size, and orientation of objects while omitting their height, which is unnecessary for most downstream applications. F

### HoloVic:Large-scale Dataset and Benchmark for Multi-Sensor Holographic Intersection and Vehicle-Infrastructure Cooperative
- 相关性筛选分：12（启发式）；年份：2024；日期：2024-06-16；OpenAlex cited_by：42
- 作者：Cong Ma, Lei Qiao, Chengkai Zhu, Kai Liu, Zelong Kong, Qing Li, Xueqi Zhou, Yuheng Kan
- 期刊/会议：IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings；链接：https://doi.org/10.1109/cvpr52733.2024.02089
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要：Vehicle-to-everything (V2X) is a popular topic in the field of Autonomous Driving in recent years. Vehicle-infrastructure cooperation (VIC) becomes one of the important research area. Due to the complexity of traffic conditions such as blind spots and occlusion, it greatly limits the perception capabilities of single-view roadside sensing sys-tems. To further enhance the accuracy of roadside perception and provide better information to the vehicle side, in this paper, we constructed holographic intersections with various layouts to build a large-scale multi-sensor holo-graphic vehicle-infrastructure cooperation dataset, called HoloVic. Our dataset includes 3 different types of sen-sors (Camera, Lidar; Fisheye) and employs 4 sensor-layouts based on the different intersections. Each intersection is equipped with 6–18 sensors to capture synchronous data. While autonomous vehicles pass through these intersections for collecting VIC data. HoloViccontains in to-talon 100k+ synchronous frames

## B. 可迁移候选（BEV、Occupancy、世界模型、交通控制）

### Dynamic global tracker for online multi camera multi vehicle tracking
- 相关性筛选分：13（启发式）；年份：2026；日期：2026-01-24；OpenAlex cited_by：1
- 作者：Xi Chen, Sixian Chan, Bin Guo, Yuan Yao, Feng Hong, Jiafa Mao, Xiaolong Zhou
- 期刊/会议：Scientific Reports；链接：https://doi.org/10.1038/s41598-026-35768-z
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要：Multi-camera multi-target Tracking (MCMT) is often regarded as a downstream task of Multi-Object Tracking (MOT). Traditional methods typically follow an offline pipeline involving detection, re-identification, single-camera tracking, and post-hoc clustering, which leads to poor real-time performance, high computational cost, and weak adaptability in dynamic environments. Moreover, trackers tailored for specific locations overly rely on manually crafted information like road topology and camera calibration, reducing their effectiveness in varied scenarios. We propose Dynamic Global Tracking (DGT), an innovative online framework for Multi-Camera Multi-Target (MCMT) vehicle tracking. Unlike traditional methods that rely on full trajectory extraction and then clustering, the DGT integrates cross-camera associations directly into the tracking process. This transformation reduces the computational burden and enhances real-time performance. Especially, our framework includes a Hybrid Fusion M

### HeightFormer: Explicit Height Modeling Without Extra Data for Camera-Only 3D Object Detection in Bird’s Eye View
- 相关性筛选分：12（启发式）；年份：2024；日期：2024-09-09；OpenAlex cited_by：39
- 作者：Yiming Wu, Ruixiang Li, Zequn Qin, Xinhai Zhao, Xi Li
- 期刊/会议：IEEE Transactions on Image Processing；链接：https://doi.org/10.1109/tip.2024.3427701
- 命中检索式：roadside camera BEV 3D object detection
- 摘要：Vision-based Bird's Eye View (BEV) representation is an emerging perception formulation for autonomous driving. The core challenge is to construct BEV space with multi-camera features, which is a one-to-many ill-posed problem. Diving into all previous BEV representation generation methods, we found that most of them fall into two types: modeling depths in image views or modeling heights in the BEV space, mostly in an implicit way. In this work, we propose to explicitly model heights in the BEV space, which needs no extra data like LiDAR and can fit arbitrary camera rigs and types compared to modeling depths. Theoretically, we give proof of the equivalence between height-based methods and depth-based methods. Considering the equivalence and some advantages of modeling heights, we propose HeightFormer, which models heights and uncertainties in a self-recursive way. Without any extra data, the proposed HeightFormer could estimate heights in BEV accurately. Benchmark results show that the 

### Cooperative Visual-LiDAR Extrinsic Calibration Technology for Intersection Vehicle-Infrastructure: A review
- 相关性筛选分：12（启发式）；年份：2024；日期：2024-05-16；OpenAlex cited_by：4
- 作者：Xinyu Zhang, Yijin Xiong, Qianxin Qu, Wang, Renjie, Xinwen Gao, Jing Liu, Shichun Guo, Jun Li
- 期刊/会议：arXiv；链接：http://arxiv.org/abs/2405.10132
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要：In the typical urban intersection scenario, both vehicles and infrastructures are equipped with visual and LiDAR sensors. By successfully integrating the data from vehicle-side and road monitoring devices, a more comprehensive and accurate environmental perception and information acquisition can be achieved. The Calibration of sensors, as an essential component of autonomous driving technology, has consistently drawn significant attention. Particularly in scenarios involving multiple sensors collaboratively perceiving and addressing localization challenges, the requirement for inter-sensor calibration becomes crucial. Recent years have witnessed the emergence of the concept of multi-end cooperation, where infrastructure captures and transmits surrounding environment information to vehicles, bolstering their perception capabilities while mitigating costs. However, this also poses technical complexities, underscoring the pressing need for diverse end calibration. Camera and LiDAR, the be

### On-the-Fly Homographies Calibration for Multi-Camera Tracking
- 相关性筛选分：11（启发式）；年份：2026；日期：2026-09-16；OpenAlex cited_by：0
- 作者：David Voihanski, Mor Sinai, B.Z. Bobrovsky
- 期刊/会议：arXiv；链接：https://arxiv.org/abs/2609.18582
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要：Precise multi-camera tracking traditionally relies on rigorous 3D site calibration, yet this requirement is often operationally impossible in large-scale deployments. Privacy regulations frequently prohibit recording video for offline calibration; limited bandwidth precludes synchronizing high-resolution streams from hundreds of cameras; and covering immense physical sites with calibration targets is logistically infeasible. We present a multi-camera homography calibration system designed to overcome these barriers through "on-the-fly" geometric refinement. Starting from coarse manual homographies, we introduce a centroid-based projection optimization (PO) that continuously aligns the ground-plane geometry using live detection streams. Because PO operates asynchronously on already-transmitted, lightweight metadata, it adds zero computational latency to the real-time tracker. This allows the system to adapt automatically to camera movements or environmental changes without human interve

### Air-Ground-Infrastructure Cooperative Perception Dataset
- 相关性筛选分：11（启发式）；年份：2026；日期：2026-10-20；OpenAlex cited_by：0
- 作者：Tianheng Zhu, Yiheng Feng, Yumeng Bai
- 期刊/会议：Purdue University Research Repository；链接：https://doi.org/10.4231/fdxd-gr37
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：The air-Ground-Infrastructure Cooperative Perception Dataset (AGI-Coop) was collected at a signalized urban intersection using two instrumented vehicles, one roadside sensing unit, one hovering unmanned aerial vehicle (UAV), and one escort UAV. Each vehicle carries a roof-mounted LiDAR, exterior cameras, and a GNSS/IMU system. The roadside infrastructure integrates 32- and 64-beam LiDARs with complementary viewing angles, a video camera, and a long-range radar. Both UAVs use high-resolution cameras to record downward-facing 4K video footage. The collection contains more than 6,000 synchronized multi-agent timestamps, comprising over 400,000 3D bounding boxes, an average of 65.3 objects per frame with a maximum of 86 and a minimum of 37, representing a dense traffic scenario. The current sample dataset contains about 500 synchronized frames. We will publish the full dataset soon.

### Air-Ground-Infrastructure Cooperative Perception Dataset [supporting dataset; Set 2 of 5]
- 相关性筛选分：11（启发式）；年份：2026；日期：2026-01-01；OpenAlex cited_by：0
- 作者：Tianheng Zhu, Yiheng Feng, Yumeng Bai
- 期刊/会议：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/94346
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：The air-Ground-Infrastructure Cooperative Perception Dataset (AGI-Coop) was collected at a signalized urban intersection using two instrumented vehicles, one roadside sensing unit, one hovering unmanned aerial vehicle (UAV), and one escort UAV. Each vehicle carries a roof-mounted LiDAR, exterior cameras, and a GNSS/IMU system. The roadside infrastructure integrates 32- and 64-beam LiDARs with complementary viewing angles, a video camera, and a long-range radar. Both UAVs use high-resolution cameras to record downward-facing 4K video footage. The collection contains more than 6,000 synchronized multi-agent timestamps, comprising over 400,000 3D bounding boxes, an average of 65.3 objects per frame with a maximum of 86 and a minimum of 37, representing a dense traffic scenario. The current sample dataset contains about 500 synchronized frames. We will publish the full dataset soon.

### Air-Ground-Infrastructure Cooperative Perception Dataset [supporting dataset; Set 5 of 5]
- 相关性筛选分：11（启发式）；年份：2026；日期：2026-01-01；OpenAlex cited_by：0
- 作者：Tianheng Zhu, Yiheng Feng, Yumeng Bai
- 期刊/会议：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/94350
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：The air-Ground-Infrastructure Cooperative Perception Dataset (AGI-Coop) was collected at a signalized urban intersection using two instrumented vehicles, one roadside sensing unit, one hovering unmanned aerial vehicle (UAV), and one escort UAV. Each vehicle carries a roof-mounted LiDAR, exterior cameras, and a GNSS/IMU system. The roadside infrastructure integrates 32- and 64-beam LiDARs with complementary viewing angles, a video camera, and a long-range radar. Both UAVs use high-resolution cameras to record downward-facing 4K video footage. The collection contains more than 6,000 synchronized multi-agent timestamps, comprising over 400,000 3D bounding boxes, an average of 65.3 objects per frame with a maximum of 86 and a minimum of 37, representing a dense traffic scenario. The current sample dataset contains about 500 synchronized frames. We will publish the full dataset soon.

### Air-Ground-Infrastructure Cooperative Perception Dataset [supporting dataset; Set 4 of 5]
- 相关性筛选分：11（启发式）；年份：2026；日期：2026-01-01；OpenAlex cited_by：0
- 作者：Tianheng Zhu, Yiheng Feng, Yumeng Bai
- 期刊/会议：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/94348
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：The air-Ground-Infrastructure Cooperative Perception Dataset (AGI-Coop) was collected at a signalized urban intersection using two instrumented vehicles, one roadside sensing unit, one hovering unmanned aerial vehicle (UAV), and one escort UAV. Each vehicle carries a roof-mounted LiDAR, exterior cameras, and a GNSS/IMU system. The roadside infrastructure integrates 32- and 64-beam LiDARs with complementary viewing angles, a video camera, and a long-range radar. Both UAVs use high-resolution cameras to record downward-facing 4K video footage. The collection contains more than 6,000 synchronized multi-agent timestamps, comprising over 400,000 3D bounding boxes, an average of 65.3 objects per frame with a maximum of 86 and a minimum of 37, representing a dense traffic scenario. The current sample dataset contains about 500 synchronized frames. We will publish the full dataset soon.

### Air-Ground-Infrastructure Cooperative Perception Dataset [supporting dataset; Set 3 of 5]
- 相关性筛选分：11（启发式）；年份：2026；日期：2026-01-01；OpenAlex cited_by：0
- 作者：Tianheng Zhu, Yiheng Feng, Yumeng Bai
- 期刊/会议：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/94347
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：The air-Ground-Infrastructure Cooperative Perception Dataset (AGI-Coop) was collected at a signalized urban intersection using two instrumented vehicles, one roadside sensing unit, one hovering unmanned aerial vehicle (UAV), and one escort UAV. Each vehicle carries a roof-mounted LiDAR, exterior cameras, and a GNSS/IMU system. The roadside infrastructure integrates 32- and 64-beam LiDARs with complementary viewing angles, a video camera, and a long-range radar. Both UAVs use high-resolution cameras to record downward-facing 4K video footage. The collection contains more than 6,000 synchronized multi-agent timestamps, comprising over 400,000 3D bounding boxes, an average of 65.3 objects per frame with a maximum of 86 and a minimum of 37, representing a dense traffic scenario. The current sample dataset contains about 500 synchronized frames. We will publish the full dataset soon.

### Air-Ground-Infrastructure Cooperative Perception Dataset [supporting dataset; Set 1 of 5]
- 相关性筛选分：11（启发式）；年份：2026；日期：2026-01-01；OpenAlex cited_by：0
- 作者：Tianheng Zhu, Yiheng Feng, Yumeng Bai
- 期刊/会议：ROSA P；链接：https://rosap.ntl.bts.gov/view/dot/94308
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：The air-Ground-Infrastructure Cooperative Perception Dataset (AGI-Coop) was collected at a signalized urban intersection using two instrumented vehicles, one roadside sensing unit, one hovering unmanned aerial vehicle (UAV), and one escort UAV. Each vehicle carries a roof-mounted LiDAR, exterior cameras, and a GNSS/IMU system. The roadside infrastructure integrates 32- and 64-beam LiDARs with complementary viewing angles, a video camera, and a long-range radar. Both UAVs use high-resolution cameras to record downward-facing 4K video footage. The collection contains more than 6,000 synchronized multi-agent timestamps, comprising over 400,000 3D bounding boxes, an average of 65.3 objects per frame with a maximum of 86 and a minimum of 37, representing a dense traffic scenario. The current sample dataset contains about 500 synchronized frames. We will publish the full dataset soon.

### OCTR2A: Real-Time RGB-to-BEV Trajectory Projection and Forecasting at Urban Intersections
- 相关性筛选分：11（启发式）；年份：2026；日期：2026-11-18；OpenAlex cited_by：0
- 作者：Emanuele Iacobelli, Simone Teglia, Francesco Pro, Claudia Melis Tonti, Irene Amerini
- 期刊/会议：arXiv；链接：https://arxiv.org/abs/2611.24352
- 命中检索式：lane topology mapping signalized intersection aerial imagery
- 摘要：Trajectory forecasting at urban intersections is often studied assuming that reliable bird's-eye-view (BEV) motion histories are available, which in practice requires costly resources such as LiDAR, aerial views, HD maps, or calibrated infrastructure. We address this upstream perception-to-forecasting problem by reconstructing and predicting agents' BEV trajectories only from paired opposite-corner RGB cameras mounted on existing urban infrastructure at variable heights at inference time. We introduce the Opposite-Corner Trajectory Reconstruction and Anticipation Architecture (OCTR2A), a modular pipeline integrating per-view detection with class refinement, geometric cross-camera matching, transformer-based BEV projection, and egocentric GRU forecasting, trained in cascade and mainly supervised with a soft multi-scale spatial-overlap loss. Since no public benchmark provides this sensing configuration, we introduce R3ST++, a Blender-based synthetic benchmark built from SIND trajectories

### Semantic Edge-Cloud Communication for Real-Time Urban Traffic Digital Twins
- 相关性筛选分：11（启发式）；年份：2026；日期：2026-10-09；OpenAlex cited_by：0
- 作者：Murat Arda Önsü, Arman Dogru, Poonam Lohan, Burak Kantarcı, Aisha Syed
- 期刊/会议：arXiv；链接：https://arxiv.org/abs/2610.14187
- 命中检索式：traffic digital twin roadside perception world model
- 摘要：Urban traffic systems are becoming increasingly complex, demanding real-time traffic perception, proactive collision prediction, and intelligent management to improve safety and reduce congestion. Although AI-driven traffic management has shown strong promise, its success relies on diverse, high-quality data spanning critical scenarios such as collisions, near-collisions, and traffic rule violations. Digital twins offer a powerful solution by enabling synchronized virtual replicas of physical traffic environments for real-time monitoring, collision prediction, traffic-flow optimization, and diverse realistic scenario generation. However, continuously synchronizing a high-fidelity urban traffic digital twin through edge surveillance cameras requires substantial edge-cloud communication, and transmitting raw video streams leads to severe bandwidth and latency constraints. To overcome this challenge, this paper proposes a semantic communication-based edge-cloud framework for real-time urb

### Graph Matching-Based Spatiotemporal Calibration of Roadside Sensors in Cooperative Vehicle-Infrastructure Systems
- 相关性筛选分：11（启发式）；年份：2024；日期：2024-03-19；OpenAlex cited_by：31
- 作者：Cong Zhao, Delong Ding, Yupeng Shi, Yuxiong Ji, Yuchuan Du
- 期刊/会议：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2024.3374281
- 命中检索式：roadside cooperative perception camera lidar radar
- 摘要：Sensors, such as cameras, millimeter-wave radar, and LiDAR, are widely deployed in cooperative vehicle-infrastructure systems. The demand for calibration of initial installation, damage replacements, and unstable installation has risen dramatically. Traditional methods require on-site operation and road closure; thus, repeated calibration can severely affect traffic conditions and expose operational personnel to potential safety threats. As more and more autonomous vehicles (AVs) flood the roads, this paper proposes an automatic calibration framework of roadside sensors by leveraging the high-precision positioning and perception data of AVs. First, we design a graph-based target-matching algorithm using an AV’s surrounding traffic perception data to identify the AV of interest from a dataset of multiple target trajectories recorded by roadside sensors. A line search algorithm is then designed to adjust the clock delay between sensors and establish the temporal correspondence, where a G

### Argus: Enabling Cross-Camera Collaboration for Video Analytics on Distributed Smart Cameras
- 相关性筛选分：11（启发式）；年份：2024；日期：2024-09-18；OpenAlex cited_by：20
- 作者：Juheon Yi, Utku Günay Acer, Fahim Kawsar, Chulhong Min
- 期刊/会议：IEEE Transactions on Mobile Computing；链接：https://doi.org/10.1109/tmc.2024.3459409
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要：Overlapping cameras offer exciting opportunities to view a scene from different angles, allowing for more advanced, comprehensive and robust analysis. However, existing video analytics systems for multi-camera streams are mostly limited to (i) per-camera processing and aggregation and (ii) workload-agnostic centralized processing architectures. In this paper, we present Argus, a distributed video analytics system withcross-camera collaborationon smart cameras. We identify multi-camera, multi-target tracking as the primary task of multi-camera video analytics and develop a novel technique that avoids redundant, processing-heavy identification tasks by leveraging object-wise spatio-temporal association in the overlapping fields of view across multiple cameras. We further develop a set of techniques to perform these operations across distributed cameras without cloud support at low latency by (i) dynamically ordering the camera and object inspection sequence and (ii) flexibly distributing

### Experimental Study of Multi-Camera Infrastructure Perception for V2X-Assisted Automated Driving in Highway Merging
- 相关性筛选分：11（启发式）；年份：2024；日期：2024-07-15；OpenAlex cited_by：11
- 作者：Kang Shan, Matteo Penlington, Sebastian Gunner, Konstantinos Koufos, Mehrdad Dianati, Andrew Fairgrieve, Ian Kirwan
- 期刊/会议：IEEE Transactions on Intelligent Transportation Systems；链接：https://doi.org/10.1109/tits.2024.3424673
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
- 摘要：Accurate and reliable perception of the surrounding environment, e.g., detection and classification of nearby objects, is the primary and most important function of automated/autonomous vehicles. However, onboard perception systems face challenges in complex road segments due to various environmental effects, such as occlusions, or high sensor noise. A potential enhancement is to equip such environments with cost-effective infrastructures that perceive the environment and provide additional perception support to autonomous vehicles through vehicle-to-everything (V2X) communication technologies. This paper develops an experimental study of vehicle detection and tracking on a bird’s eye view (BEV) map using raw video collected from several low-cost roadside monocular cameras with overlapping views installed near a motorway junction to support the merging of autonomous vehicles. The paper explains how to produce vehicle tracks from the camera infrastructure and reports the real-world eval

### Digital twins for intelligent intersections: A literature review
- 相关性筛选分：10（启发式）；年份：2026；日期：2026-11-13；OpenAlex cited_by：13
- 作者：Alben Rome Bagabaldo, Jürgen Hackl
- 期刊/会议：Transportation Research Interdisciplinary Perspectives；链接：https://doi.org/10.1016/j.trip.2026.102352
- 命中检索式：traffic digital twin roadside perception world model
- 摘要：Digital twins (DTs) are increasingly proposed as a pathway toward safer, more adaptive, and more efficient intersection management, yet the literature remains conceptually uneven and methodologically fragmented. This review critically synthesizes 99 studies on DTs and closely related DT-enabling systems for intelligent intersections through five analytical dimensions, namely (i) Architectures and Integration Frameworks, (ii) Data Pipelines and Simulation Fidelity, (iii) Artificial Intelligence and Machine Learning (AI/ML) for Twin-Enabled Traffic Control, (iv) Human-Centered Safety, Vulnerable Road Users (VRUs), and Ethics, and (v) Scaling, Orchestration, and Network Integration. The review adopts a human-curated, multi-source screening and synthesis process in which large language models (LLMs) are used as bounded support tools for note taking, early screening, and draft synthesis, while all final interpretations, categorizations, and claims are validated against the source texts. Bey

### UrbanTwin: Synthetic Roadside LiDAR Datasets
- 相关性筛选分：10（启发式）；年份：2026；日期：2026-01-01；OpenAlex cited_by：9
- 作者：Muhammad Shahbaz, Shaurya Agarwal
- 期刊/会议：IEEE Open Journal of Intelligent Transportation Systems；链接：https://doi.org/10.1109/ojits.2026.3655581
- 命中检索式：traffic digital twin roadside perception world model
- 摘要：This article presents UrbanTwin datasets—high-fidelity, realistic replicas of three public roadside lidar datasets: LUMPI, V2X-Real-IC, and TUMTraf-I. Each UrbanTwin dataset contains 10K annotated frames corresponding to one of the public datasets. Annotations include 3D bounding boxes, instance segmentation labels, and tracking IDs for six object classes, along with semantic segmentation labels for nine classes. These datasets are synthesized using emulated lidar sensors within realistic digital twins, modeled based on surrounding geometry, road alignment at lane level, and the lane topology and vehicle movement patterns at intersections of the actual locations corresponding to each real dataset. Due to the precise digital twin modeling, the synthetic datasets are well aligned with their real counterparts, offering strong standalone and augmentative value for training deep learning models on tasks such as 3D object detection, tracking, and semantic and instance segmentation. We evalua

### Generalizable Vision-Based Framework for Vehicle Trajectory Estimation and Conflict Analysis at Intersections
- 相关性筛选分：10（启发式）；年份：2026；日期：2026-09-16；OpenAlex cited_by：1
- 作者：Swaranjit Roy, Ahmed Abdelhadi, Sherif M. Gaweesh
- 期刊/会议：Transportation Research Record Journal of the Transportation Research Board；链接：https://doi.org/10.1177/03611981261481529
- 命中检索式：roadside camera calibration vehicle trajectories vanishing point
- 摘要：The lack of scalable and cost-effective methods for extracting actionable vehicle trajectories from existing traffic closed-circuit television (CCTV) infrastructure limits proactive traffic safety analysis. Traditional trajectory estimation approaches often rely on LiDAR, radar, or calibrated camera systems, which are costly and lack scalability. This study introduces a novel, plug-and-play framework for vision-based vehicle trajectory estimation using monocular CCTV footage that is generalizable across locations. The proposed system combines homography-based birds eye view transformation with a You Only Look Once (YOLO)v8-oriented bounding box (OBB) detection to estimate vehicle trajectories from traffic footage trained on a custom dataset. The framework introduces a novel custom-defined “space” bounding box that accurately captures the physical footprint of moving objects. It leverages visual cues, such as tire shadows and distortion patterns, effectively addressing challenges relate

### Reinforcement Learning-Based Traffic Signal Control for IoT-Enabled Intersections
- 相关性筛选分：10（启发式）；年份：2026；日期：2026-01-01；OpenAlex cited_by：1
- 作者：Yousef AlSaqabi
- 期刊/会议：IEEE Open Journal of Intelligent Transportation Systems；链接：https://doi.org/10.1109/ojits.2026.3739219
- 命中检索式：traffic signal timing optimization camera queue estimation intersection
- 摘要：Urban traffic congestion remains a persistent challenge in car-dependent cities, imposing significant economic and societal costs. Traffic signal systems are increasingly deployed as networked cyber-physical components within smart-city infrastructures, where distributed sensing and edge intelligence enable adaptive traffic management. This paper investigates reinforcement learning (RL) as an edge-intelligent approach for adaptive traffic signal operation at a signalized urban intersection in Kuwait. A Proximal Policy Optimization (PPO)-based controller is developed to dynamically allocate green-phase durations using locally observed traffic states, without relying on future demand information or centralized coordination. The controller is evaluated in a realistic simulation environment informed by real-world hourly traffic volume data from Kuwait, and is compared against both conventional fixed-time control and a vehicle-actuated controller representing the current state of practice, 

### SPOT: Map-grounded camera handoff for unsupervised multi-camera vehicle tracking
- 相关性筛选分：10（启发式）；年份：2026；日期：2026-09-18；OpenAlex cited_by：0
- 作者：yujin roh, Inho Jake Park, Chigon Hwang
- 期刊/会议：Pattern Recognition；链接：https://doi.org/10.1016/j.patcog.2026.114954
- 命中检索式：multi-camera vehicle tracking cross-camera re-identification traffic intersection
