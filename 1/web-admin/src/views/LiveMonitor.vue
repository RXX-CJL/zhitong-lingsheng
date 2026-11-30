<template>
  <div class="live-page">
    <header class="live-intro">
      <div>
        <span class="live-intro__kicker">智能运行中心 <i></i> 实时感知</span>
        <h1>路口智能运行中心</h1>
        <p>融合实时检测、车辆跟踪与交通指标；手机扫码可打开同一视频源和识别画面。</p>
      </div>
      <div class="live-intro__state" :class="status.running ? 'is-running' : 'is-idle'">
        <span class="dot" :class="status.running ? 'on' : 'off'"></span>
        <span>{{ status.running ? '检测任务运行中' : '检测任务未启动' }}</span>
      </div>
    </header>
    <section class="runtime-context" aria-label="运行数据来源与能力状态">
      <div class="runtime-context__source">
        <span class="runtime-context__label">当前检测来源</span>
        <strong>{{ currentSourceLabel }}</strong>
        <span class="runtime-context__hint">以 /api/realtime/status 返回值为准</span>
      </div>
      <div class="runtime-context__metric">
        <span class="runtime-context__label">流量 · 排队 · 延误</span>
        <strong>{{ trafficSummaryLabel }}</strong>
        <span class="runtime-context__hint">{{ trafficState?.reason || '60 秒窗口 · 数据来自当前 YOLO 跟踪帧' }}</span>
      </div>
      <div class="runtime-context__carla">
        <div>
          <span class="runtime-context__label">CARLA 仿真会话</span>
          <strong>{{ carlaStateLabel }}</strong>
          <span class="runtime-context__hint">连接不等于切换检测源；此处不提供信号控制</span>
        </div>
        <div class="runtime-context__carla-actions">
          <el-button size="small" :loading="carlaBusy" :disabled="carlaStatus?.connected" @click="connectCarlaSession">
            {{ carlaStatus?.connected ? '已连接' : '连接 CARLA' }}
          </el-button>
          <el-button size="small" type="success" :loading="carlaTrafficBusy"
                     :disabled="!carlaStatus?.connected" @click="spawnCarlaTraffic">
            生成车流
          </el-button>
        </div>
      </div>
      <div class="runtime-context__twin">
        <div>
          <span class="runtime-context__label">俯视轨迹复核</span>
          <strong>事件历史回放</strong>
          <span class="runtime-context__hint">Twin2D 不是当前实时路口态势</span>
        </div>
        <el-button size="small" @click="router.push('/twin')">打开复核</el-button>
      </div>
    </section>
    <!-- ===== 顶部：状态条 ===== -->
    <div class="live-bar">
      <div class="bar-left">
        <span class="dot" :class="status.running ? 'on' : 'off'"></span>
        <span class="bar-title">实时监测</span>
        <span class="bar-meta">{{ status.running ? '检测中' : '未启动' }}</span>
        <span class="bar-meta">已处理 {{ status.processed_frames || 0 }} 帧</span>
        <span class="bar-meta">原帧 {{ demoSnapshot?.raw_stream_fps || 0 }} fps · YOLO {{ status.detect_fps || 0 }} fps</span>
        <!-- 实时链路（2026-11-26 Task-01）：直连 8001 / 同源代理。降级必须可观测。 -->
        <span class="bar-meta link-badge" :class="streamViaDirect ? 'link-badge--direct' : 'link-badge--proxy'"
              :title="streamViaDirect
                ? '视频流与状态轮询直连后端 8001，不经 Vite 代理'
                : '直连后端不可达，已自动回退到同源代理（功能不受影响）'">
          链路：{{ streamViaDirect ? '直连后端' : '同源代理' }}
        </span>
        <span class="bar-meta">行人 {{ status.pedestrian_count || 0 }}</span>
        <!-- 手机识别入口：指向新 Canvas 识别页；后端以 --lan 启动时手机可在局域网打开。 -->
        <a v-if="mobileUrl" class="bar-link" :class="{ 'bar-link--off': !lanReachable }"
           :href="mobileUrl" target="_blank" rel="noopener" @click="onMobileClick">
          手机识别窗口 ↗
        </a>
        <span class="bar-meta" v-if="tlStats.total">
          红绿灯 检出{{ tlStats.total }} / 判色{{ tlStats.cnn + tlStats.hsv }}
          <b v-if="tlStats.none_dropped">· 拒识{{ tlStats.none_dropped }}</b>
        </span>
        <!-- ★灯态作用域（2026-10-06 由 DSH 新增）：后端 /status 一直在返回
             traffic_light_scope，但前端此前一个字都没用。scope=frame 意味着
             灯态取的是"画面里任意一盏灯" —— 那正是 O19 每循环误报 5~7 次的根因；
             用户不标 ROI 就永远看不见这件事，所以这里做成一眼可辨的警告。 -->
        <span v-if="lightScope" class="bar-meta scope"
              :class="'scope--' + lightScope"
              :title="scopeTip">
          灯态：{{ scopeCn }}
          <template v-if="status.traffic_light_matched != null">
            ·ROI内 {{ status.traffic_light_matched }} 盏
          </template>
        </span>
      </div>
      <div class="bar-right">
        <el-select v-model="sourceKind" size="small" style="width:120px" @change="onSourceKindChange">
          <el-option label="视频文件" value="file" />
          <el-option label="摄像头/流" value="stream" />
          <el-option label="本机摄像头" value="camera" />
          <el-option label="CARLA 仿真" value="carla" />
        </el-select>
        <!-- ★2026-10-06 由 DSH 新增提示：用户反馈"管理端没有给我用来测试视频的入口"，
             其实入口就是这里 —— 但只写"绝对路径"太隐晦。现在明确告知：
             **按路径直接读原文件，不限大小、不复制**（演示视频 1.1 GB 就是这么跑的）。 -->
        <!-- ⚠ 注意：v-if/v-else 必须成对写在**同一层**。
             第一版把 v-if 写在 tooltip 内部的 el-input 上、v-else 留在外面，
             Vue 编译器直接报 Invalid end tag（跨组件边界的条件链不合法）。 -->
        <el-tooltip v-if="sourceKind !== 'camera' && sourceKind !== 'carla'" placement="bottom" effect="dark" :show-after="200">
          <template #content>
            <div style="max-width:340px;line-height:1.75">
              <b>测试视频就填这里</b>：后端按<b>绝对路径</b>直接读原文件<br />
              · 不限大小（1156 MB 的演示视频就是这么跑的）<br />
              · 不复制文件、不占额外磁盘<br />
              · 也可以填 http:// 或 rtsp:// 流地址
            </div>
          </template>
          <el-input v-model="sourceValue" size="small"
                    style="width:320px" :placeholder="sourceKind === 'stream' ? 'http://192.168.1.5:8080/video' : '视频绝对路径（不限大小，悬停看说明）'" />
        </el-tooltip>
        <el-input v-else v-model.number="cameraIndex" size="small" style="width:80px" placeholder="索引" />
        <el-button size="small" type="primary" :loading="busy" @click="startDetection">开始</el-button>
        <el-button size="small" :disabled="!status.running" @click="stopDetection">停止</el-button>
        <!-- ★2026-10-09 由 DSH 新增：「同步为正在运行的源」。
             存在的意义：输入框与"正在跑的源"谁说了算曾经是混乱的 ——
             标定面板跟着输入框走，于是"在错画面上标、存到错的视频"。
             现在面板只认"正在跑的源"，这个按钮用来把输入框也对齐过去。 -->
        <el-button size="small" :disabled="!runningSource" @click="syncSourceToRunning"
                   title="把输入框改成后端当前正在运行的数据源">⟲ 同步运行源</el-button>
        <el-button size="small" @click="openSceneDialog">场景标注</el-button>
        <!-- ★标定面板入口（2026-10-06 由 DSH 新增）—— 信号灯 ROI 是闯红灯判定的前提 -->
        <el-button size="small" :type="roiMissing ? 'warning' : 'default'"
                   @click="calDlg = true">
          {{ roiMissing ? '⚠ 测速标定/信号灯ROI（未标）' : '测速标定/信号灯ROI' }}
        </el-button>
      </div>
      <!-- ★2026-10-09 由 DSH 新增：**"当前生效源"一眼可见 + 不一致时红警告**。
           用户此前的困境："输入框总是自己跳变成这个 B 站录制的视频，导致我根本
           没法自己校验" —— 根因是界面上**没有任何地方**告诉他后端到底在跑哪个源。
           现在顶栏第二行直接写出来；两者不一致就整条变红并给出同步按钮。 -->
      <div class="src-bar" :class="{ bad: sourceMismatch }">
        <template v-if="sourceMismatch">
          ⚠ <b>输入框的源 ≠ 后端正在运行的源</b> —— 检测跑的仍是下面这个，
          点「开始」才会换源；标定面板已按"正在运行的源"工作（避免在错画面上标）。
        </template>
        <template v-else-if="!runningSource">
          ○ 后端当前<b>没有正在运行的源</b>（点「开始」后这里会显示实际生效的源）
        </template>
        <template v-else>
          ● 当前生效源
        </template>
        <code v-if="runningSource" class="src-path" :title="runningSource">{{ runningSource }}</code>
        <el-button v-if="sourceMismatch" size="small" text type="danger"
                   @click="syncSourceToRunning">把输入框同步为它</el-button>
      </div>
    </div>

    <!-- ===== 主体：三栏裸眼 3D ===== -->
    <div class="stage">
      <!-- 左栏：未违规车辆（向中央倾斜） -->
      <section class="panel panel--left">
        <header class="panel-head">
          <span class="ph-title">正常通行</span>
          <span class="ph-count">{{ vehicles.clean.length }}</span>
        </header>
        <div class="panel-body">
          <div v-if="!vehicles.clean.length" class="empty">暂无目标</div>
          <transition-group name="slide-left" tag="div">
            <div v-for="v in vehicles.clean" :key="v.track_id" class="vcard vcard--ok">
              <div class="vc-top">
                <span class="vc-id">ID{{ v.track_id }}</span>
                <span class="vc-type">{{ v.class_name_cn || v.class_name }}</span>
              </div>
              <div class="vc-metrics">
                <span class="vc-speedkm" v-if="v.speed_kmh != null && v.speed_confidence === 'calibrated'">
                  <span class="vc-kmh">{{ v.speed_kmh }}<i>km/h</i></span>
                </span>
                <span class="vc-dir">{{ dirCn(v.direction) }}</span>
              </div>
              <div class="vc-plate" v-if="v.plate">{{ v.plate }}</div>
            </div>          </transition-group>
        </div>
      </section>

      <!-- 中栏：视频处理效果 -->
      <section class="panel panel--center">
        <div class="video-wrap" ref="videoWrap">
          <video v-if="directFileVideo" :key="nativeVideoUrl" :src="nativeVideoUrl"
                 class="video-img source-video" ref="nativeVideo" autoplay muted loop playsinline
                 @error="onStreamError" @loadedmetadata="onNativeVideoReady" />
          <img v-else :src="streamUrl" class="video-img" ref="videoImg" alt="实时检测画面"
               @error="onStreamError" @load="onStreamLoad" />
          <canvas ref="demoCanvas" class="demo-overlay-canvas" aria-hidden="true"></canvas>
          <div v-if="!streamOk" class="video-mask">            <p>视频流未就绪</p>
            <p class="hint">请先选择数据源并点击「开始」</p>
          </div>
          <!-- 聚焦小窗（2026-10-04 由 DSH 二次改造，用户要求）：
               用户原话："聚焦小窗口的显示内容直接引用检测框里的内容的就行了"
               -> 不再请求独立的 /zoom-frame 接口，而是**直接裁切实时流里该车辆的
                  检测框区域**，保证"小窗内容 == 画面上框住的那辆车"。
               实现：违规发生时把已绘制的一帧画到 canvas，再按 bbox 裁切并放大，
                  作为静态快照展示（避免 MJPEG 的 <img> 尝试二次解码导致闪烁）。
               位置：右下角画中画，占主画面约 15%，不遮挡监控。 -->
          <transition name="zoom">
            <div v-if="zoomSnap && focusPip" class="zoom-pip">
              <img :src="zoomSnap" class="zoom-pip-img" alt="聚焦目标" />
              <span class="zoom-pip-cap">
                <b>ID{{ zoomInfo.id }}</b>
                <template v-if="zoomInfo.type"> · {{ zoomInfo.type }}</template>
                <template v-if="zoomInfo.violation"> · {{ zoomInfo.violation }}</template>
              </span>
            </div>
          </transition>
          <!-- 全屏按钮（2026-10-04 由 DSH 新增，用户要求"视频右下角设置一个全屏"）-->
          <button class="fs-btn" :title="isFs ? '退出全屏 (Esc)' : '全屏查看细节'"
                  @click="toggleFullscreen">
            <span v-if="!isFs">⛶</span><span v-else>✕</span>
          </button>
          <!-- 手机扫码对照（2026-11-19）：手机打开的是**同一条** MJPEG 流，
               但它是一张裸 <img>，没有 perspective/阴影 —— 用来对比"手机顺、
               管理端卡"到底是流的问题还是页面渲染的问题。 -->
          <button class="qr-btn" :title="showQr ? '收起二维码' : '手机扫码打开识别窗口'"
                  @click="toggleQr">扫码</button>
          <transition name="zoom">
            <div v-if="showQr" class="qr-pop">
              <div class="qr-pop-head">
                <b>扫码进入同一识别窗口</b>
                <span class="qr-pop-close" @click="showQr = false">✕</span>
              </div>
              <img :src="qrSrc" class="qr-pop-img" alt="手机端二维码" />
              <div v-if="!lanReachable" class="qr-pop-warn">
                后端当前只监听 127.0.0.1，手机连不上。<br />
                用 <code>restart-backend.bat --lan</code> 重启后端。
              </div>
              <div class="qr-pop-url">{{ qrUrl || '—' }}</div>
              <div class="qr-pop-hint">手机和管理端共用当前视频源及实时识别窗口。手机与电脑需在同一局域网，后端须以 <code>--lan</code> 启动。</div>
            </div>
          </transition>
          <div class="video-badge" v-if="status.running">
            <span class="rec-dot"></span> LIVE
          </div>
        </div>
      </section>
      <!-- 右栏：违规车辆（向中央倾斜） -->
      <section class="panel panel--right">
        <header class="panel-head">
          <span class="ph-title">违规告警</span>
          <span class="ph-count danger">{{ vehicles.violators.length }}</span>
        </header>
        <div class="panel-body">
          <div v-if="!vehicles.violators.length" class="empty">暂无违规</div>
          <transition-group name="slide-right" tag="div">
            <div v-for="v in vehicles.violators" :key="v.track_id" class="vcard vcard--bad">
              <div class="vc-top">
                <span class="vc-id">ID{{ v.track_id }}</span>
                <span class="vc-type">{{ v.class_name_cn || v.class_name || '—' }}</span>
                <!-- ★2026-10-10 由 DSH 新增：车辆已驶出画面、但违规仍在有效期内。
                     背景（用户反馈"告警栏很慢、来不及反应"）：违规车闯过停止线后很快
                     驶出画面，原实现会让这条告警**立刻消失**（实测右栏只存在 2.9 秒，
                     而前端 1.5 秒才轮询一次 -> 稍不走运就整段错过）。
                     现在后端保留到 TTL 结束并标 stale=True，这里如实标注，
                     避免用户以为"画面里正在违规的就是它"。 -->
                <span v-if="v.stale" class="vc-stale" title="该车已驶出画面；这条告警在有效期内仍保留">已离开画面</span>
                <!-- ★2026-10-10 由 DSH 新增：这条是"重复出现"（跨圈抑制命中）。
                     背景：`loop_dedup_sec` 为了不重复存证据，会把同一车同一位置的违规
                     在窗口内压掉；但**告警栏不该因此长时间空着**（用户实测右栏空 129 秒，
                     而画面里车在闯红灯）。现在抑制只作用于"存证据/计费"，展示照常刷新，
                     并如实标注为重复，避免与"新违规"混淆。 -->
                <span v-else-if="v.repeat" class="vc-stale vc-repeat" title="同一辆车在同一位置再次违规；为不重复存证/计费，本次只提示不重新取证">重复出现</span>
              </div>
              <div class="vc-violation">{{ v.primary_violation }}</div>
              <div class="vc-metrics">
                <span class="vc-speedkm" v-if="v.speed_kmh != null && v.speed_confidence === 'calibrated'">
                  <span class="vc-kmh">{{ v.speed_kmh }}<i>km/h</i></span>
                </span>
                <span class="vc-dir">{{ dirCn(v.direction) }}</span>
                <span class="vc-conf">{{ ((v.confidence || 0) * 100).toFixed(0) }}%</span>
              </div>
              <div class="vc-plate" v-if="v.plate">{{ v.plate }}</div>
            </div>
          </transition-group>
        </div>
      </section>
    </div>
    <section class="world-state-below" aria-label="实时空间态势">
      <WorldStatePanel :world-state="trafficState?.world_state || null" />
    </section>
    <!-- ===== 控制台 ===== -->
    <div class="console">
      <div class="con-row">
        <span class="con-label">检测项</span>
        <el-checkbox v-for="t in typeList" :key="t.key" v-model="settings.enabled_types[t.key]"
                     :label="t.cn" size="small" @change="pushSettings" />
        <span class="con-tip" style="margin-left:10px">
          当前模型：{{ effectiveModelSequence.map(k => modelNameMap[k] || k).join(' / ') || '无' }}
          （车辆感知常驻；其余模型随检测项联动）
        </span>
      </div>
      <div class="con-row">
        <span class="con-label">行人</span>
        <el-checkbox v-model="settings.pedestrian_display" size="small" @change="pushSettings">
          显示行人框
        </el-checkbox>
        <span class="con-tip">
          不占额外模型（走车辆模型）。闯红灯判定：{{ pedRuleText }}
        </span>
      </div>
      <div class="con-row">
        <span class="con-label">置信度门槛</span>
        <el-slider v-model="confDefault" :min="0.3" :max="0.95" :step="0.05"                   style="width:260px" @change="pushSettings" show-input size="small" />
        <span class="con-tip">数值越高越保守，误报越少</span>
      </div>
      <div class="con-row">
        <span class="con-label">确认时长</span>
        <el-slider v-model="holdSec" :min="0" :max="5" :step="0.5" style="width:180px"
                   @change="pushSettings" show-input size="small" />
        <span class="con-label">冷却期</span>
        <el-slider v-model="cooldownSec" :min="0" :max="60" :step="1" style="width:180px"
                   @change="pushSettings" show-input size="small" />
        <!-- ★云端 AI 复核总开关（2026-10-06 由 DSH 新增）
             用户原话："管理端的云端 ai 复核功能需要添加一个开关，不然现在会一直花没必要的钱。"
             与左边那个「云端复核」**不是一回事**：
               左边 cloud_consult = 逐帧咨询（process_frame 里的 consult_cloud_dual）
               这个 cloud_review  = 事件级复核（每条违规事件打豆包+Claude+DeepSeek）
             关掉后事件转「待人工复核」，不产生任何云调用。 -->
        <el-tooltip placement="top" effect="dark">
          <template #content>
            <div style="max-width:320px;line-height:1.7">
              <b>事件级云端 AI 复核</b><br />
              开：每条违规事件调用豆包视觉（3~5 关键帧）+ DeepSeek 二级验证
              （配了 Claude key 还会多一次）<br />
              关：不调用任何云 API，事件转「待人工复核」，<br />
              在事件中心点一下即可确认/排除
            </div>
          </template>
          <el-checkbox v-model="settings.cloud_review" size="small"
                       :disabled="!cloudSynced"
                       @change="pushCloudReview"
                       :class="{ 'ck-warn': !settings.cloud_review }">
            云端AI复核{{ settings.cloud_review ? '（计费）' : '（已关·转人工）' }}
          </el-checkbox>
        </el-tooltip>
        <!-- ★2026-10-09：逐帧咨询改为**单独推送**（原来 @change="pushSettings" 走连带推送，
             一旦内存值与后端不一致就会把它静默改掉）；同步失败时置灰。 -->
        <el-checkbox v-model="settings.cloud_consult" size="small"
                     :disabled="!cloudSynced"
                     @change="pushCloudConsult">逐帧咨询</el-checkbox>
        <span v-if="!cloudSynced" class="bar-meta ck-warn" style="font-size:12px"
              title="后端未返回云端开关的真实值（读取失败或字段缺失）——为避免误改，已置灰；可点上方「刷新」或重开本页">云端开关未同步·已置灰</span>
        <!-- 聚焦小窗开关（2026-10-04 由 DSH 新增）：觉得碍眼可一键关闭 -->
        <el-checkbox v-model="focusPip" size="small">聚焦小窗</el-checkbox>
        <!-- 标注分级显示（2026-10-04 由 DSH 新增）：车辆多时可降到极简档避免遮挡 -->
        <span class="con-label">标注</span>
        <el-select v-model="displayMode" size="small" style="width:104px" @change="pushDisplayMode">
          <el-option label="极简(仅ID)" value="minimal" />
          <el-option label="标准(+速度)" value="standard" />
          <el-option label="详细(全部)" value="full" />
          <el-option label="仅框线" value="off" />
        </el-select>
      </div>
    </div>

    <!-- ===== 证据抓拍墙 ===== -->
    <div class="wall">
      <header class="wall-head">
        <span class="wall-title">违规抓拍证据</span>
        <span class="wall-sub">原始整帧 · 未裁剪放大（保证证据链完整）</span>
        <span class="wall-count" v-if="evidenceTotal">共 {{ evidenceTotal }} 张</span>
        <el-button size="small" text @click="loadEvidence">刷新</el-button>
      </header>
      <div class="wall-grid">
        <div v-if="!evidence.length" class="empty">暂无抓拍</div>
        <!-- ★2026-10-10 由 DSH 扩展：抓拍证据补上**关键信息**
             （用户要求"最好要有违法时间等关键信息"）。
             原先只有 类型 + 紧凑时间戳（20261010 221353），看不出"什么时候违的、哪辆车"。
             现在每张卡片显示：违法类型 / **违法时间(YYYY-MM-DD HH:MM:SS)** / 车辆ID / 置信度。
             `violation_at` 来自数据库（精确落库时间），拿不到时退回文件名的抓拍时间。 -->
        <a v-for="e in evidence" :key="e.name" class="shot" :href="e.url" target="_blank" rel="noopener">
          <img :src="e.url" loading="lazy" alt="证据" />
          <span class="shot-cap">{{ e.label }}</span>
          <span class="shot-time">{{ e.violation_at || e.captured_at_disp || e.time }}</span>
          <span class="shot-meta">
            <template v-if="e.track_id != null">ID{{ e.track_id }}</template>
            <template v-if="e.confidence != null"> · {{ (e.confidence * 100).toFixed(0) }}%</template>
            <template v-if="e.plate_number"> · {{ e.plate_number }}</template>
          </span>
        </a>
      </div>
    </div>

    <!-- ===== 场景标注对话框（2026-10-04 由 DSH 重构，支持多类型区域 + 相机参数）===== -->
    <el-dialog v-model="sceneDlg" title="场景标注（区域手绘 + 相机参数）"
               width="1180px" :close-on-click-modal="false" top="4vh">
      <div class="scene-tip">
        选择<b>区域类型</b> → 在画面上<b>依次点击多边形的各个角点</b>（≥3 个）→ 点「添加到列表」。
        可连续标注多个区域。<b>禁停区</b>与<b>相机参数</b>是违停判定与测速准确的前提。
      </div>

      <div class="scene-body">
        <!-- 左侧：画布 -->
        <div class="scene-left">
          <div class="scene-toolbar">
            <span class="st-label">区域类型</span>
            <el-select v-model="zoneType" size="small" style="width:132px">
              <el-option v-for="z in ZONE_TYPES" :key="z.key"
                         :label="z.label" :value="z.key" />
            </el-select>
            <el-button size="small" @click="aiDetect" :loading="aiBusy">AI 检测斑马线</el-button>
            <el-button size="small" :disabled="!points.length" @click="undoPoint">撤销点</el-button>
            <el-button size="small" :disabled="!points.length" @click="clearPoints">清空点</el-button>
            <span class="scene-count">{{ points.length }} 点</span>
          </div>
          <div class="scene-canvas" ref="canvasWrap">
            <img :src="firstFrameUrl" class="scene-img" ref="sceneImg" @click="onCanvasClick"
                 alt="标注画布" />
            <svg class="scene-svg" :viewBox="`0 0 ${frameW} ${frameH}`" preserveAspectRatio="none">
              <!-- 已保存的区域 -->
              <polygon v-for="(z, zi) in zones" :key="'z' + zi"
                       :points="polyStr(z.points)"
                       :class="'poly poly--' + z.type" />
              <!-- 正在绘制的 -->
              <polygon v-if="points.length >= 3" :points="polygonPoints" class="poly poly--draw" />
              <polyline v-else-if="points.length === 2" :points="polygonPoints" class="poly-line" />
              <circle v-for="(p, i) in points" :key="'p' + i" :cx="p[0]" :cy="p[1]" r="7" class="pt" />
            </svg>
          </div>
        </div>

        <!-- 右侧：区域列表 + 相机参数 -->
        <div class="scene-right">
          <div class="sr-block">
            <div class="sr-title">
              已标注区域 <span class="sr-count">{{ zones.length }}</span>
            </div>
            <div class="zone-list">
              <div v-if="!zones.length" class="empty">暂无区域，请在左侧绘制</div>
              <div v-for="(z, zi) in zones" :key="'zl' + zi" class="zone-item">
                <span class="zi-dot" :class="'dot--' + z.type"></span>
                <span class="zi-name">{{ zoneLabel(z.type) }}</span>
                <span class="zi-pts">{{ z.points.length }} 点</span>
                <el-button size="small" text type="danger" @click="removeZone(zi)">删除</el-button>
              </div>
            </div>
            <el-button size="small" :disabled="points.length < 3" type="primary"
                       plain style="width:100%;margin-top:6px" @click="addZone">
              添加到列表（当前 {{ points.length }} 点）
            </el-button>
          </div>

          <div class="sr-block">
            <div class="sr-title">相机参数 <span class="sr-hint">测速准确的前提</span></div>
            <div class="cam-form">
              <div class="cf-row">
                <span class="cf-label">安装高度</span>
                <el-input-number v-model="cam.height" :min="1" :max="60" :step="0.5"
                                 size="small" controls-position="right" style="width:104px" />
                <span class="cf-unit">米</span>
              </div>
              <div class="cf-row">
                <span class="cf-label">俯角</span>
                <el-input-number v-model="cam.pitch" :min="-89" :max="-1" :step="1"
                                 size="small" controls-position="right" style="width:104px" />
                <span class="cf-unit">度（向下为负）</span>
              </div>
              <div class="cf-row">
                <span class="cf-label">视场角</span>
                <el-input-number v-model="cam.fov" :min="20" :max="120" :step="1"
                                 size="small" controls-position="right" style="width:104px" />
                <span class="cf-unit">度</span>
              </div>
              <div class="cf-presets">
                <el-button size="small" text @click="applyPreset('pole8')">路口立杆 8m/-20°</el-button>
                <el-button size="small" text @click="applyPreset('pole6')">低杆 6m/-15°</el-button>
                <el-button size="small" text @click="applyPreset('high12')">高杆 12m/-28°</el-button>
              </div>
              <div class="cf-note" v-if="ppmPreview">
                该参数下 ppm：<b>{{ ppmPreview.low }}</b>（画面下方）~ <b>{{ ppmPreview.high }}</b>（远处）
              </div>
            </div>
          </div>
        </div>
      </div>

      <template #footer>
        <el-button @click="sceneDlg = false">取消</el-button>
        <el-button type="primary" :loading="saveBusy" @click="saveScene">
          保存全部（{{ zones.length }} 个区域 + 相机参数）
        </el-button>
      </template>
    </el-dialog>

    <!-- ===== 测速标定 + 信号灯 ROI 面板（2026-10-06 由 DSH 新建）=====
         拆成独立组件而不是继续往这个对话框里堆：原「场景标注」弹窗已有
         多边形区域 + 相机参数两件事，再塞 ROI 框选/停止线/地面点/参数校验
         会变成一个 400 行模板的巨型组件，改一处怕动全身。 -->
    <!-- ★★2026-10-09 由 DSH 修正（设计单 §12.5 根因 A 的修法 2）：
         `:source` 由 **输入框文本** 改为 **calSrc = 后端正在跑的源**。
         这是"标定没起作用"最直接的一条根因 —— 面板原先跟着输入框走，
         而输入框会被刷新重置成硬编码的旧视频，于是：
           面板显示旧视频首帧 -> 用户在**错画面**上画 ROI -> 保存到**错的视频**。
         现在面板的预览源与保存目标**必然一致**（都取 runningSource）。
         `:source-mismatch` / `:input-source` 用于面板内的红警告 + 禁止保存。 -->
    <CalibrationPanel v-model="calDlg" :source="calSrc"
                      :running-source="runningSource"
                      :input-source="sourceValue"
                      :source-mismatch="sourceMismatch"
                      :frame-width="frameW" :frame-height="frameH"
                      @saved="onCalibrationSaved" />
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api, { BACKEND_DIRECT_URL, getRealtimeStatus, getRealtimeVehicles, getRealtimeTrafficState, getCarlaStatus, connectCarla, setRealtimeSource } from '@/api'
import CalibrationPanel from './CalibrationPanel.vue'
import WorldStatePanel from '@/components/WorldStatePanel.vue'

const router = useRouter()
const API_BASE = import.meta.env.VITE_API_BASE || ''
// ============================================================================
// 实时链路（2026-11-26 Task-01）
//
// 统一为：视频流 + status/vehicles 高频轮询 → 直连后端 8001；
// 违规推送 WebSocket 本来就走直连（Vite 代理没开 ws:true）。
// 依据（真实检测负载实测，40 轮）：经代理 status p95 23.9ms / vehicles 20.2ms，
// 直连分别 12.7ms / 11.9ms；且 MJPEG 每帧约 84KB 持续经 Node 代理转发。
// 直连不可达时（远程/HTTPS 部署，或后端只绑 127.0.0.1 而页面用局域网 IP 打开）
// 自动回退同源一次，功能不退化；状态条会显示当前链路，降级可观测。
// ============================================================================
const STREAM_PATH = '/api/realtime/demo/raw'
const streamBase = ref(BACKEND_DIRECT_URL)
const streamViaDirect = computed(() => streamBase.value === BACKEND_DIRECT_URL)
let streamFallbackTried = false

function buildStreamUrl() {
  return (streamBase.value || '') + STREAM_PATH + '?_=' + Date.now()
}

const streamUrl = ref(buildStreamUrl())
const streamOk = ref(false)
const demoCanvas = ref(null)
const demoSnapshot = ref(null)
const nativeVideo = ref(null)
const nativeVideoUrl = ref(`${BACKEND_DIRECT_URL}/api/realtime/demo/source`)
const directFileVideo = computed(() => demoSnapshot.value?.source_mode === 'file')
let demoOverlayTimer = null
let demoOverlayRaf = null
let demoOverlayObserver = null
let demoOverlayReceivedAt = 0
let demoLastVisualFrameId = -1
// 手机识别入口：二维码由后端 /api/demo/qr.png 现算，内容指向同一实时识别页。
const showQr = ref(false)
const qrSrc = ref('')
const qrUrl = ref('')
// 顶栏「手机识别窗口」与二维码复用后端 /api/demo/url 返回的局域网地址。
const mobileUrl = ref('')
// 后端是否真的在局域网上可达。false = 只绑了 127.0.0.1，手机连不上。
// 2026-11-20：管理端「视频接入」坏掉就是因为这个 —— 二维码照给，但后端没开局域网。
const lanReachable = ref(true)
async function loadDemoUrl() {
  try {
    const r = await api.get('/demo/url')
    mobileUrl.value = (r && r.url) || ''
    lanReachable.value = !!(r && r.reachable)
    qrUrl.value = mobileUrl.value
  } catch (e) {
    mobileUrl.value = ''
    lanReachable.value = false
  }
}
// 每次点击都先取最新地址（换网络后 IP 会变，挂载时缓存的 URL 会失效）
async function onMobileClick(e) {
  e.preventDefault()
  const w = window.open('', '_blank')   // 先占住窗口，否则 await 后会被当成弹窗拦截
  await loadDemoUrl()
  if (w && lanReachable.value && mobileUrl.value) {
    w.location.href = mobileUrl.value
    return
  }
  if (w) w.close()
  ElMessage.warning('后端只监听本机（127.0.0.1），手机连不上。请用 restart-backend.bat --lan 重启后端。')
}
async function toggleQr() {
  showQr.value = !showQr.value
  if (!showQr.value) return
  qrSrc.value = `${API_BASE}/api/demo/qr.png?_=${Date.now()}`
  await loadDemoUrl()
}

async function pollDemoOverlay() {
  try {
    const response = await fetch(`${streamBase.value}/api/realtime/demo/overlay`, { cache: 'no-store' })
    if (!response.ok) throw new Error(`HTTP ${response.status}`)
    const data = (await response.json()).data || {}
    if (data.source_mode === 'file' && !nativeVideoUrl.value.includes(`source_epoch=${data.source_epoch}`)) {
      nativeVideoUrl.value = `${BACKEND_DIRECT_URL}/api/realtime/demo/source?source_epoch=${data.source_epoch}`
    }
    const visualFrameId = Number(data.visual_frame_id ?? data.source_frame_id ?? -1)
    if (visualFrameId !== demoLastVisualFrameId || !demoSnapshot.value) {
      demoSnapshot.value = data
      demoLastVisualFrameId = visualFrameId
      demoOverlayReceivedAt = performance.now()
    } else {
      demoSnapshot.value = { ...demoSnapshot.value, ...data, objects: demoSnapshot.value.objects }
    }
    // 原生播放按 1x 走，后端媒体时间随处理能力推进；固定偏移会让框落到车后面。
    // 小偏差用播放速率拉回，大偏差对齐一次。
    if (data.source_mode === 'file' && nativeVideo.value && nativeVideo.value.readyState >= 2) {
      const media = Number(data.visual_media_time)
      if (Number.isFinite(media) && media >= 0) {
        const drift = nativeVideo.value.currentTime - media
        if (Math.abs(drift) > 1.2) {
          nativeVideo.value.currentTime = media + 0.03
          nativeVideo.value.play().catch(() => {})
        } else {
          const rate = Math.max(0.85, Math.min(1.15, 1 - drift * 0.15))
          if (Math.abs(nativeVideo.value.playbackRate - rate) > 0.01) {
            nativeVideo.value.playbackRate = rate
          }
        }
      }
    }
  } catch (error) {
    // Keep the last visible frame while the stream retries; status controls stay in the admin.
  }
}

function onNativeVideoReady() {
  const video = nativeVideo.value
  const mediaTime = Number(demoSnapshot.value?.detection_media_time)
  if (video && Number.isFinite(mediaTime) && mediaTime > 0 && Math.abs(video.currentTime - mediaTime) > 1) {
    video.currentTime = mediaTime
  }
  streamOk.value = true
  video?.play().catch(() => {})
}

function drawDemoOverlay() {
  const canvas = demoCanvas.value
  const snapshot = demoSnapshot.value
  if (canvas && snapshot) {
    const width = Number(snapshot.frame_width || 960)
    const height = Number(snapshot.frame_height || 540)
    const wrap = canvas.parentElement
    const image = wrap?.querySelector('.video-img')
    const wrapRect = wrap?.getBoundingClientRect()
    const imageRect = image?.getBoundingClientRect()
    const imageWidth = image?.videoWidth || image?.naturalWidth || width
    const imageHeight = image?.videoHeight || image?.naturalHeight || height
    const aspect = imageWidth / imageHeight
    const availableWidth = imageRect?.width || wrapRect?.width || 1
    const availableHeight = imageRect?.height || wrapRect?.height || 1
    const displayWidth = Math.min(availableWidth, availableHeight * aspect)
    const displayHeight = displayWidth / aspect
    if (wrapRect && imageRect) {
      canvas.style.inset = 'auto'
      canvas.style.left = `${imageRect.left - wrapRect.left + (availableWidth - displayWidth) / 2}px`
      canvas.style.top = `${imageRect.top - wrapRect.top + (availableHeight - displayHeight) / 2}px`
      canvas.style.width = `${displayWidth}px`
      canvas.style.height = `${displayHeight}px`
    }
    const rect = canvas.getBoundingClientRect()
    const pixelRatio = Math.min(2, window.devicePixelRatio || 1)
    const backingWidth = Math.max(1, Math.round(rect.width * pixelRatio))
    const backingHeight = Math.max(1, Math.round(rect.height * pixelRatio))
    if (canvas.width !== backingWidth || canvas.height !== backingHeight) {
      canvas.width = backingWidth
      canvas.height = backingHeight
    }
    const ctx = canvas.getContext('2d')
    ctx.setTransform(canvas.width / width, 0, 0, canvas.height / height, 0, 0)
    ctx.clearRect(0, 0, width, height)
    const mediaTime = Number(snapshot.visual_media_time)
    const maxAge = Number(snapshot.max_age_ms || 1800)
    const interpolation = directFileVideo.value && nativeVideo.value && Number.isFinite(mediaTime)
      ? Math.max(0, Math.min(maxAge / 1000, nativeVideo.value.currentTime - mediaTime))
      : Math.min(100, Math.max(0, performance.now() - demoOverlayReceivedAt)) / 1000
    for (const item of snapshot.objects || []) {
      if (!Array.isArray(item.bbox) || item.detection_age_ms > maxAge) continue
      const dx = Number(item.vx_px_s || 0) * interpolation
      const dy = Number(item.vy_px_s || 0) * interpolation
      const [x1, y1, x2, y2] = item.bbox
      const detected = Number(item.detection_age_ms || 0) <= 220
      const color = detected ? '#58e5a7' : '#55d9ee'
      ctx.save()
      ctx.strokeStyle = color
      ctx.lineWidth = Math.max(2, width / 700)
      ctx.setLineDash(detected ? [] : [width / 120, width / 180])
      ctx.strokeRect(x1 + dx, y1 + dy, x2 - x1, y2 - y1)
      ctx.setLineDash([])
      const label = `${detected ? '检测' : '跟踪'} ID${item.track_id} ${Math.round(Number(item.confidence || 0) * 100)}%`
      const fontSize = Math.max(15, width / 78)
      ctx.font = `600 ${fontSize}px "Microsoft YaHei", sans-serif`
      const pad = Math.max(6, fontSize * 0.35)
      const labelY = Math.max(fontSize + 5, y1 + dy - 5)
      ctx.fillStyle = detected ? '#0b5c47e8' : '#07576be8'
      ctx.fillRect(x1 + dx, labelY - fontSize - pad, ctx.measureText(label).width + pad * 2, fontSize + pad * 1.5)
      ctx.fillStyle = '#f4fffc'
      ctx.fillText(label, x1 + dx + pad, labelY - pad * 0.35)
      ctx.restore()
    }
  }
  demoOverlayRaf = requestAnimationFrame(drawDemoOverlay)
}

const status = ref({})
const trafficState = ref(null)
const carlaStatus = ref(null)
const carlaBusy = ref(false)
const carlaTrafficBusy = ref(false)
let carlaStatusTimer = null
let trafficStateTimer = null
function unwrapRealtimeResponse(response) {
  const body = response?.data ?? response
  return body?.data ?? body ?? null
}
const currentSourceLabel = computed(() => ({
  camera: '实时摄像头', video: '视频/流回放', carla: 'CARLA 仿真',
}[status.value?.source_type] || (status.value?.source_type || '状态未报告来源')))
const carlaStateLabel = computed(() => {
  if (carlaStatus.value?.unavailable) return '状态接口暂不可用'
  if (carlaStatus.value?.connected) return `已连接${carlaStatus.value?.state ? ` · ${carlaStatus.value.state}` : ''}`
  return carlaStatus.value ? '未连接' : '正在读取状态'
})
const trafficSummaryLabel = computed(() => {
  if (!status.value?.running) return '检测未运行'
  if (!trafficState.value) return '正在读取交通指标'
  if (trafficState.value.flow_status === 'uncomputable') return '不可计算'
  const flow = (trafficState.value.flow_counts || []).reduce((sum, row) => sum + (Number(row.count) || 0), 0)
  const queueRows = trafficState.value.queue_metrics || []
  const queued = queueRows.reduce((sum, row) => sum + (Number(row.vehicles) || 0), 0)
  const statusLabel = trafficState.value.flow_status === 'ok' ? '有效' : '降级'
  const queueLabel = queueRows.length ? `当前排队 ${queued} 辆` : '排队不可计算'
  const delayCount = (trafficState.value.stop_time_metrics || []).reduce((sum, row) => sum + (Number(row.sample_count) || 0), 0)
  return `${statusLabel} · 60 秒过线 ${flow} 辆 · ${queueLabel} · 停车样本 ${delayCount} 辆`
})

async function refreshCarlaStatus() {
  try {
    const response = await getCarlaStatus()
    carlaStatus.value = unwrapRealtimeResponse(response)
  } catch (error) {
    carlaStatus.value = { unavailable: true, message: error?.message }
  }
}

async function refreshTrafficState() {
  try {
    const response = await getRealtimeTrafficState()
    trafficState.value = unwrapRealtimeResponse(response)
  } catch (error) {
    trafficState.value = { flow_status: 'uncomputable', reason: error?.message || '交通状态接口不可用' }
  }
}

async function connectCarlaSession() {
  carlaBusy.value = true
  try {
    const response = await connectCarla()
    const data = unwrapRealtimeResponse(response) || {}
    if (data.success === false) throw new Error(data.message || 'CARLA 连接失败')
    await refreshCarlaStatus()
    ElMessage.success(data.message || 'CARLA 已连接')
  } catch (error) {
    await refreshCarlaStatus()
    ElMessage.error(error?.response?.data?.message || error?.message || 'CARLA 连接失败')
  } finally {
    carlaBusy.value = false
  }
}

async function spawnCarlaTraffic() {
  carlaTrafficBusy.value = true
  try {
    const response = await api.post('/realtime/carla/spawn', { vehicles: 12, walkers: 0 })
    const result = unwrapRealtimeResponse(response)
    const count = Number(result?.vehicle_count || result?.vehicle_ids?.length || 0)
    if (!result?.success || count < 1) throw new Error(result?.message || '没有生成可用车辆')
    ElMessage.success(`已生成 ${count} 辆 CARLA 动态车辆`)
  } catch (error) {
    ElMessage.error(error?.message || '生成 CARLA 车流失败')
  } finally {
    carlaTrafficBusy.value = false
    refreshCarlaStatus()
  }
}
// 行人闯红灯规则的**可读状态**（后端 /status.pedestrian_rule_status）。
// 规则被禁用时必须说出来是"没标注斑马线"，而不是让用户以为"没人闯" —— 静默降级是红线。
const PED_RULE_TEXT = {
  ok: '无违规',
  no_pedestrians: '画面中暂无行人',
  active: '检测到闯红灯',
  disabled_no_crosswalk: '未标注斑马线，判定已禁用',
  disabled_no_light: '灯态未确认，判定已禁用'
}
const pedRuleText = computed(() =>
  PED_RULE_TEXT[status.value?.pedestrian_rule_status] || '—')
const tlStats = ref({})
const vehicles = reactive({ clean: [], violators: [], traffic_lights: [] })
const evidence = ref([])
const evidenceTotal = ref(0)

const sourceKind = ref('file')
// ★★2026-10-09 由 DSH 修正（设计单 §12.5 根因 A）：**干掉硬编码的默认源**。
//
// 原来这里写死 'E:\\output\\1\\test_assets\\traffic_videos\\ea1ca6cb….mp4'
// （一个 B 站测试视频），后果链：
//   ① 用户无论输入什么，**刷新页面就被重置回那个旧视频**
//      （用户原话："输入框总是自己跳变成这个 B 站录制的视频，导致我根本没法自己校验"）；
//   ② 标定面板的 source 跟着这个输入框走 -> 用户在**错误的画面**上画 ROI；
//   ③ 保存时用的是同一个错源 -> **标定存到了错的视频上**。
// 实测证据（_uicheck\diag-calib-source.mjs）：后端在跑 _dual_cam_demo\…mkv，
//   页面输入框却是 ea1ca6cb…mp4，面板首帧 1280x576（旧视频）而非 1920x1080。
//
// 现在的优先级：localStorage 里"上次用过的源" -> 空。
// **绝不写死任何视频路径**。页面挂载后再由 /status 的 video_path 接管
// （见 syncFromStatus / runningSource）。
const SOURCE_LS_KEY = 'zt_live_source_v1'
const sourceValue = ref(localStorage.getItem(SOURCE_LS_KEY) || '')
const cameraIndex = ref(0)
const busy = ref(false)

const settings = reactive({
  enabled_types: { wrong_way: true, red_light: true, illegal_parking: true, lane_departure: true, no_helmet: true, speeding: true },
  pedestrian_display: true,
  cloud_consult: true,
  // ★事件级云端 AI 复核总开关（2026-10-06 由 DSH 新增，默认开=保持原行为）
  cloud_review: true,
})
// ★★2026-10-09 由 DSH 新增：**云端开关是否已与后端同步**。
// 上面两个默认值只是"占位"，真正生效的值必须来自后端（loadSettings）；
// 同步失败时把控件置灰，避免"界面显示的值"与"后端的值"不一致后又把错的值推回去
// （这正是"开关自动打开"的另一半原因）。
const cloudSynced = ref(false)
const typeList = [
  { key: 'wrong_way', cn: '逆行' }, { key: 'red_light', cn: '闯红灯' },
  { key: 'illegal_parking', cn: '违停' }, { key: 'lane_departure', cn: '压线' },
  { key: 'no_helmet', cn: '未戴头盔' }, { key: 'speeding', cn: '超速' },
]
const modelNameMap = { vehicle: '车辆', traffic_light: '红绿灯', helmet: '头盔', lane: '车道线' }
const effectiveModelSequence = ref(['vehicle', 'traffic_light', 'helmet', 'lane'])

const confDefault = ref(0.65)
const holdSec = ref(1.5)
const cooldownSec = ref(8)

// 聚焦小窗：静态快照（dataURL）+ 目标信息（2026-10-04 由 DSH 重写）
// 内容直接来自"检测框区域"的裁切放大，不再请求独立接口。
const zoomSnap = ref('')
const zoomInfo = ref({ id: '', type: '', violation: '' })
// 聚焦小窗开关（2026-10-04 由 DSH 新增）：默认开启，可关闭以免干扰观察
const focusPip = ref(true)
// 标注分级显示（2026-10-04 由 DSH 新增）
// 车辆多时画面会被检测框与标签淹没，极简档只画 ID + 方向箭头，
// 其余信息（速度/车牌/违规类型）由左栏卡片承载。
const displayMode = ref('minimal')
const sceneDlg = ref(false)
// ★测速标定 + 信号灯 ROI 面板（2026-10-06 由 DSH 新增）
const calDlg = ref(false)
const roiMissing = ref(false)
// 运行时的灯态作用域（只用于状态条徽标，**不回写** roiMissing，见 refresh() 里的注释）
const lightScope = ref('')

// ============================================================================
// ★★2026-10-09 由 DSH 新增：**"正在跑的源"必须可观测、且是标定的唯一依据**
//    （设计单 §12.5 根因 A 的修法 0~4）
//
// 核心原则一句话：**标定面板的源 = 后端正在跑的源，不是输入框里的文本**。
//   输入框只是"下次点开始时要用的源"，两者在没人点「开始」时天然可以不相等；
//   而"在错画面上标、存到错的视频"正是因为这个区分缺失。
// ============================================================================
/** 后端当前真正在跑的源（文件路径 或 流地址），来自 /api/realtime/status */
const runningSource = computed(() => status.value?.video_path || status.value?.source_url || '')
/** 规范化后比较（后端按原始字符串算 sha1，所以这里只做"看起来是不是同一个"的提示 */
function normSrc(s) {
  return String(s || '').trim().replace(/\\/g, '/').toLowerCase()
}
/** 输入框的源 != 正在跑的源 -> 红警告（此时"开始"会把源换掉，标定也就存到别处） */
const sourceMismatch = computed(() =>
  !!sourceValue.value && !!runningSource.value &&
  normSrc(sourceValue.value) !== normSrc(runningSource.value))
/** ★标定面板真正使用的源：优先"正在跑的源"。
 *  这样"面板显示的画面"与"保存的目标"必然一致 —— 根治"在错画面上标"。 */
const calSrc = computed(() => runningSource.value || sourceValue.value)

/** 把输入框对齐到"正在跑的源"（用户点「同步」按钮时调用；挂载时也自动对齐一次） */
function syncSourceToRunning() {
  if (runningSource.value) {
    sourceValue.value = runningSource.value
    ElMessage.success('已同步为当前正在运行的源')
  } else {
    ElMessage.warning('后端当前没有正在运行的源（先点「开始」）')
  }
}

// 记住"上次用过的源"：刷新后不再跳回某个写死的视频（但绝不写死默认值）
watch(sourceValue, (v) => {
  try {
    if (v) localStorage.setItem(SOURCE_LS_KEY, v)
    else localStorage.removeItem(SOURCE_LS_KEY)
  } catch (e) { /* 隐私模式下 localStorage 可能不可用，忽略 */ }
})

// ============================================================================
// ★★2026-10-11 由 DSH 新增：**WebSocket 推送 -> 立刻刷新违规告警**
//
// 用户问："速度还是比视频左上角出现的检测要慢一些，这是为什么？明明用的是同一个代码"
// 原因不是同一段代码，而是**两条不同的链路**：
//   · 画面左上角的标注：检测那一帧**直接画在图上**，编成 JPEG 进 MJPEG 流（20fps 持续推）
//     -> 判定成立后下一个流帧就能看到，追加延迟 ≈ 0
//   · 右栏告警：写进 `_recent_violations` 缓存，前端**定时去问**（轮询）
//     -> 追加延迟 = 一次轮询周期的等待（平均 T/2、最坏 T）
// 实测（`_scripts\_measure_alert_latency.py`）：**后端 -> 接口的延迟是 0ms**，
//   也就是说慢的那部分**全部**来自轮询等待（当时 T=800ms -> 平均多等 400ms）。
// 修法：项目**本来就有** `/api/realtime/violations/stream` 这个 WebSocket 在推违规事件
//   （后端 `_push_violation_event`，但前端从来没人接）。
//   这里把它接上，**收到推送就立刻拉一次数据**（不是把数据从推送里解出来 —— 保持
//   单一数据源 `/vehicles`，避免两套解析逻辑漂移）。轮询仍然保留作为兜底。
// ============================================================================
let ws = null
let wsRetry = null
let wsPing = null
let wsRefreshTimer = null
// ★2026-10-11：端到端延迟埋点（用 window.__alertLatency 读）
let pendingPushAt = null
let pendingPushN = 0
let pendingServerAt = null
let lastPushAt = 0
try { window.__alertLatency = [] } catch (e) { /* ignore */ }

function wsUrl() {
  // ★2026-10-11：**直连后端**，不走 Vite 代理。
  //   原因（实测）：`vite.config.js` 的 `/api` 代理**没有开 `ws: true`**，
  //   所以 WebSocket 的 upgrade 请求不会被转发 -> 前端 `new WebSocket('/api/...')`
  //   连不上（CDP 里只能看到 2 个连接、没有第三个），告警就只能靠轮询。
  //   改代理配置需要重启 dev server（会打断用户），而项目里**本来就有直连先例**
  //   （`api/index.js` 的 `realtimeRequest` 就是直连 `:8001`），所以这里同样直连。
  //   可用 VITE_WS_BASE 覆盖（生产环境部署时按实际后端地址填）。
  const direct = import.meta.env.VITE_WS_BASE || 'http://127.0.0.1:8001'
  const u = new URL(direct, window.location.origin)
  u.protocol = u.protocol === 'https:' ? 'wss:' : 'ws:'
  u.pathname = '/api/realtime/violations/stream'
  u.search = ''
  return u.toString()
}

function connectViolationWs() {
  try {
    ws = new WebSocket(wsUrl())
  } catch (e) {
    console.warn('[LiveMonitor] 违规推送连接失败（继续用轮询兜底）:', e && e.message)
    scheduleWsRetry()
    return
  }
  ws.onopen = () => {
    console.log('[LiveMonitor] 违规推送已连接：', wsUrl(), '（收到推送会立刻刷新告警，不用等轮询）')
    // 后端循环里 await receive_text()，定期 ping 一下保持连接活跃
    clearInterval(wsPing)
    wsPing = setInterval(() => {
      try { if (ws && ws.readyState === 1) ws.send('ping') } catch (e) { /* ignore */ }
    }, 20000)
  }
  ws.onmessage = (ev) => {
    let msg = null
    try { msg = JSON.parse(ev.data) } catch (e) { return }
    if (!msg || msg.event !== 'violation_detected') return
    // ★★2026-10-11 由 DSH 修改：**去掉 150ms 去抖，收到推送立刻刷新**。
    //
    // 用户的问题很关键："我感觉现在这个（去抖）好像没有用了吧？
    //   左边都不需要这个，因为只要告警卡片出现并停留就只算作一次不就行了？"
    // 先澄清概念（避免为错误的理由改代码）：
    //   · **同一辆车 + 同一条违规只出一张卡片**，这是后端 `_push_recent_violations`
    //     用 `(violation_type, track_id)` 做键**合并**实现的，**与去抖无关**；
    //   · 去抖（debounce）唯一的作用是："多条推送在极短时间内到达时只发一次请求"，
    //     即**省请求**，不影响计数、也不影响卡片停留。
    // 但它确实是我**随手定的 150ms、没有实测依据**，而用户明确感觉它没用 ——
    //   它的收益（省掉并发请求）远小于代价（每次都慢 150ms，占了端到端延迟的一大半：
    //   实测推送->DOM = 152~277ms，其中 150ms 就是它）。
    // 所以改为**直接刷新**；若将来出现"连续推送打爆请求"，再按需加回（并说明依据）。
    pendingPushAt = performance.now()
    pendingPushN = (msg.violations || []).length
    // ★2026-10-11：服务端发出时刻（epoch ms），用于把端到端延迟拆成两半
    pendingServerAt = (typeof msg.pushed_at === 'number') ? msg.pushed_at : null
    refresh()
  }
  ws.onclose = () => {
    clearInterval(wsPing)
    wsPing = null
    scheduleWsRetry()
  }
  ws.onerror = () => {
    console.warn('[LiveMonitor] 违规推送连接出错，3 秒后重试（期间靠轮询）:', wsUrl())
    try { ws.close() } catch (e) { /* ignore */ }
  }
}

function scheduleWsRetry() {
  clearTimeout(wsRetry)
  wsRetry = setTimeout(() => { if (!ws || ws.readyState > 1) connectViolationWs() }, 3000)
}

function closeViolationWs() {
  clearTimeout(wsRetry)
  clearTimeout(wsRefreshTimer)
  clearInterval(wsPing)
  wsPing = null
  try { if (ws) { ws.onclose = null; ws.close() } } catch (e) { /* ignore */ }
  ws = null
}

/** ★页面挂载后**自动对齐一次**"正在跑的源"（设计单 §12.5 修法 1）
 *
 *  为什么只自动做一次：第一次 /status 回来时如果后端确实在跑某个文件源，
 *  那它才是"用户当时看到的画面"，输入框理应对齐它；但**不能每 1.5 秒都强行
 *  覆盖**用户正在输入的内容（那会变成另一种"输入框自己跳变"）。
 *  之后若后端换了源（或用户手改了输入框），靠 sourceMismatch 红警告提示，
 *  由用户点「同步」按钮决定 —— 决定权交给用户，但**不许静默漂移**。
 */
let didAutoSync = false
async function syncFromStatusOnce() {
  if (didAutoSync) return
  try {
    const r = await getRealtimeStatus()
    const st = r?.data?.data || r?.data || {}
    const run = st.video_path || st.source_url || ''
    if (run) {
      didAutoSync = true
      sourceValue.value = run
      if (st.source_kind === 'stream') sourceKind.value = 'stream'
    }
  } catch (e) { /* 后端没起：保持输入框现状（localStorage 里的上次值） */ }
}
const aiBusy = ref(false)
const points = ref([])
const frameW = ref(1280)
const frameH = ref(576)
const sceneImg = ref(null)
const firstFrameUrl = computed(() =>
  `${API_BASE}/api/scene/first-frame?source=${encodeURIComponent(sourceValue.value)}&_=${Date.now()}`)
const polygonPoints = computed(() => points.value.map(p => `${p[0]},${p[1]}`).join(' '))

/** 灯态来源 -> 中文。
 * CARLA 使用仿真真值；真实视频/摄像头使用视觉识别。
 */
const scopeCn = computed(() => ({
  roi: '车道级(视觉ROI)',
  frame: '视觉识别·未标定',
  roi_miss: '视觉ROI内未检出',
  carla_sim: 'CARLA仿真真值',
  carla_sim_unresolved: 'CARLA信号灯未定位',
  carla_sim_unavailable: 'CARLA真值暂不可用',
}[lightScope.value] || lightScope.value || '未启动'))

const scopeTip = computed(() => ({
  roi: '真实视频/摄像头：灯态取自人工标注的信号灯 ROI。',
  frame: '真实视频/摄像头：未标注信号灯 ROI，视觉识别范围为全画面，判定可信度较低。',
  roi_miss: '真实视频/摄像头：已标注 ROI，但本帧 ROI 内未识别到信号灯。',
  carla_sim: 'CARLA：直接读取仿真世界中与受控进口关联的信号灯状态，不调用视觉红绿灯模型。',
  carla_sim_unresolved: 'CARLA：暂时无法定位当前机位对应的受控信号灯；系统保持 unknown，不回退视觉猜测。',
  carla_sim_unavailable: 'CARLA：仿真真值读取失败；系统保持 unknown，不回退视觉猜测。',
}[status.value.traffic_light_scope] || ''))

// 面板打开时才知道有没有标 ROI：从场景标注接口读一次（不阻塞主流程）
const checkingRoi = ref(false)

let timer = null
let zoomTimer = null

function dirCn(d) {
  // 2026-10-03 由 DSH 修正：原来对未识别值直接回显英文（界面出现 "unknown"）
  const m = {
    up: '向上', down: '向下', left: '向左', right: '向右',
    stationary: '静止', still: '静止',
    unknown: '方向待定', '': '方向待定',
  }
  if (d === null || d === undefined) return '方向待定'
  return m[String(d).toLowerCase()] || '方向待定'
}

function onStreamLoad() { streamOk.value = true }
function onStreamError() {
  streamOk.value = false
  // 直连失败 → 回退同源一次（Vite 代理 / 生产反向代理），避免"视频流未就绪"卡死。
  // 只回退一次：同源也失败时保持未就绪，交给用户去看后端状态。
  if (streamViaDirect.value && !streamFallbackTried) {
    streamFallbackTried = true
    streamBase.value = API_BASE
    streamUrl.value = buildStreamUrl()
  }
}

/** 测速可信度 -> 中文（2026-10-03 由 DSH 新增）
 *  后端 speed_calibration 的 confidence 取值：
 *    calibrated / low_samples / low_quality / assumed / unavailable
 */
function speedConfCn(c) {
  const m = {
    calibrated: '已标定',
    low_samples: '采样少',
    low_quality: '质量差',
    assumed: '未标定',
    unavailable: '不可用',
  }
  return m[String(c || '').toLowerCase()] || '未标定'
}

/** 测速可信度 -> 徽标配色类 */
function speedBadgeClass(c) {
  const k = String(c || '').toLowerCase()
  if (k === 'calibrated') return 'ok'
  if (k === 'assumed') return 'assumed'
  return 'warn'
}

// 防重叠：上一拍尚未返回时不再发新请求（后端偶发变慢时避免请求堆积与乱序覆盖）。
// pendingRefresh 让 WebSocket 推送触发的刷新不丢：在途这一轮结束后补跑一次。
let polling = false
let pendingRefresh = false
let alive = true

async function refresh() {
  if (!alive) return
  if (polling) { pendingRefresh = true; return }
  polling = true
  try {
    const [s, v] = await Promise.all([
      getRealtimeStatus().catch(() => null),
      getRealtimeVehicles().catch(() => null),
    ])
    if (!alive) return
    if (s?.data?.data) {
      status.value = s.data.data
      tlStats.value = s.data.data.traffic_light_stats || {}
    } else if (s?.data) {
      status.value = s.data
      tlStats.value = s.data.traffic_light_stats || {}
    }
    // ★2026-10-06 由 DSH 修正：这里原来直接写 roiMissing，而 /status 在**未启动检测**时
    //   固定返回 traffic_light_scope="frame"，于是每 1.5 秒的轮询都会把
    //   loadRoiState() 得出的"该源尚未标注 ROI"结论**覆盖成 false**
    //   -> 按钮永远不显示"未标"警告（实测：接口明说 roi=0，按钮却一直是默认态）。
    //   现在拆成两个独立状态：
    //     roiMissing  —— 只由"该源的场景标注里有没有 traffic_light_roi"决定（loadRoiState）
    //     lightScope  —— 运行时的灯态作用域（只喂给状态条徽标，不再回写按钮）
    //
    // ★★2026-10-09 由 DSH 修复：**`sc` 从来没有被定义过**（未定义变量）。
    //   JS 抛 ReferenceError -> 被本函数末尾的 `catch { /* 静默 */ }` 吞掉 ->
    //   **从这一行往下的代码全部不执行**，包括 /realtime/vehicles 的赋值与
    //   聚焦小窗，于是"左右分流车辆栏"永远空、灯态徽标永远不亮。
    //   这是一次"静默 catch + 未定义变量"叠加的隐形回归（本级教训：兜底必须可观测）。
    const sc = status.value?.traffic_light_scope || ''
    lightScope.value = sc
    const d = v?.data?.data || v?.data
    if (d) {
      vehicles.clean = d.clean || []
      vehicles.violators = d.violators || []
      vehicles.traffic_lights = d.traffic_lights || []
      // ★2026-10-11：推送 -> DOM 的端到端延迟埋点（见 connectViolationWs 的说明）
      if (pendingPushAt != null && vehicles.violators.length) {
        const ms = performance.now() - pendingPushAt
        // 关键：`refresh()` 只把数据写进响应式状态，DOM 要等**下一次渲染**才变。
        // 所以这里再挂一个 rAF + 0ms 宏任务，等到真正渲染完再结算。
        const pushAt = pendingPushAt
        pendingPushAt = null
        requestAnimationFrame(() => setTimeout(() => {
          try {
            const el = document.querySelector('.panel--right .ph-count')
            const shown = el ? el.textContent.trim() : '?'
            const nowMs = Date.now()
            const nowPerf = performance.now()
            const rec = {
              // 前端侧：浏览器收到推送 -> DOM 出现卡片
              pushToDomMs: Math.round(nowPerf - pushAt),
              // 服务端侧：后端发出推送 -> 此刻（含网络 + 前端处理）
              serverToDomMs: pendingServerAt != null ? (nowMs - pendingServerAt) : null,
              shown, pushed: pendingPushN, t: new Date().toISOString(),
            }
            if (window.__alertLatency) {
              window.__alertLatency.push(rec)
              if (window.__alertLatency.length > 50) window.__alertLatency.shift()
            }
            // 控制台也打一条，方便人工边看边核对
            console.log('[告警延迟] 前端侧 %dms%s', rec.pushToDomMs,
              rec.serverToDomMs != null ? `，服务端起算 ${rec.serverToDomMs}ms` : '')
          } catch (e) { /* ignore */ }
        }, 0))
      }
      // 有违规 -> 抓取该车辆检测框区域的快照（仅展示层）
      // ★2026-10-10：跳过 stale（已离开画面）的条目 —— 它此刻已不在流里，
      //   裁切只会得到"框住空白/别的车"的图，正是用户说的"无意义的取证"观感。
      const liveViolator = vehicles.violators.find(x => !x.stale)
      if (liveViolator && !zoomSnap.value) triggerZoom(liveViolator)
    }
  } catch (e) { /* 静默：轮询失败不打扰用户 */ }
  finally {
    polling = false
    if (pendingRefresh) { pendingRefresh = false; refresh() }
  }
}

/** 聚焦小窗：**直接裁切检测框区域**（2026-10-04 由 DSH 重写，用户要求）
 *
 * 用户原话："聚焦小窗口的显示内容直接引用检测框里的内容的就行了"
 *
 * 原实现请求 /api/realtime/zoom-frame（后端按 track_id 重新取帧裁切），
 * 问题：① 小窗内容与画面上框住的区域可能不一致（时间差）
 *       ② 多一次 HTTP 往返
 * 现改为：把**已经绘制好的一帧**（就是画面上正在显示的那帧）画到 canvas，
 *        再按该车辆的 bbox 裁切并放大 -> 保证小窗内容 == 画面框住的内容。
 *
 * 注意：流是 MJPEG（每帧独立编码），若直接对 <img> 做 canvas 抽样在部分
 * 场景会因二次解码而闪；因此这里**一次采样后转为静态快照**展示，
 * 不逐帧重绘，既稳定又省 CPU。
 */
function captureBBoxSnapshot(target) {
  const img = videoImg.value
  if (!img) return null
  const nw = img.naturalWidth, nh = img.naturalHeight
  if (!nw || !nh) return null
  const bb = target.bbox
  if (!Array.isArray(bb) || bb.length < 4) return null
  const sx = Math.max(0, Math.floor(bb[0]))
  const sy = Math.max(0, Math.floor(bb[1]))
  const sw = Math.max(1, Math.floor(bb[2] - bb[0]))
  const sh = Math.max(1, Math.floor(bb[3] - bb[1]))
  if (sx >= nw || sy >= nh) return null
  const cw = Math.min(sw, nw - sx), ch = Math.min(sh, nh - sy)
  if (cw < 8 || ch < 8) return null

  // 输出：放大到固定高度 240px，最多 2 倍（避免过度插值变糊）
  const scale = Math.min(2.0, Math.max(1.0, 240 / ch))
  const ow = Math.round(cw * scale), oh = Math.round(ch * scale)
  // 外扩一点边距，让目标不贴边（更像"抓拍特写"）
  const pad = 0.18
  const px = Math.max(0, Math.floor(sx - cw * pad))
  const py = Math.max(0, Math.floor(sy - ch * pad))
  const pw = Math.min(nw - px, Math.ceil(cw * (1 + pad * 2)))
  const ph = Math.min(nh - py, Math.ceil(ch * (1 + pad * 2)))

  try {
    const cv = document.createElement('canvas')
    cv.width = ow; cv.height = oh
    const ctx = cv.getContext('2d')
    ctx.imageSmoothingEnabled = true
    ctx.imageSmoothingQuality = 'high'
    ctx.drawImage(img, px, py, pw, ph, 0, 0, ow, oh)
    return cv.toDataURL('image/jpeg', 0.88)
  } catch (e) {
    // 跨域污染等异常 -> 退回不改小窗（不抛错打断主流程）
    return null
  }
}

/** 聚焦小窗：仅作用于展示层，落盘证据始终是原始整帧 */
function triggerZoom(target) {
  if (!focusPip.value || !target) return
  const snap = captureBBoxSnapshot(target)
  if (!snap) return
  zoomSnap.value = snap
  zoomInfo.value = {
    id: target.track_id,
    type: target.class_name_cn || target.class_name || '',
    violation: target.primary_violation || '',
  }
  clearTimeout(zoomTimer)
  zoomTimer = setTimeout(() => { zoomSnap.value = '' }, 1600)   // 定格后收起
}

// ---------- 全屏（2026-10-04 由 DSH 新增，用户要求）----------
const videoWrap = ref(null)
const videoImg = ref(null)
const isFs = ref(false)

function toggleFullscreen() {
  const el = videoWrap.value
  if (!el) return
  try {
    if (!document.fullscreenElement) {
      (el.requestFullscreen ? el.requestFullscreen() : el.webkitRequestFullscreen?.())
    } else {
      (document.exitFullscreen ? document.exitFullscreen() : document.webkitExitFullscreen?.())
    }
  } catch (e) {
    ElMessage.warning('该浏览器不支持全屏')
  }
}

function onFsChange() {
  isFs.value = !!document.fullscreenElement
}

async function startDetection() {
  busy.value = true
  try {
    const desiredSourceType = ['file', 'stream'].includes(sourceKind.value) ? 'video' : sourceKind.value
    const desiredPath = desiredSourceType === 'video' ? String(sourceValue.value || '').trim() : ''
    if (desiredSourceType === 'video' && !desiredPath) {
      throw new Error(sourceKind.value === 'stream' ? '请填写网络视频流地址' : '请填写视频文件绝对路径')
    }
    if (status.value?.running) {
      const currentType = status.value?.source_type
      const currentPath = status.value?.video_path || status.value?.source_url || ''
      const sameSource = currentType === desiredSourceType &&
        (desiredSourceType !== 'video' || normSrc(currentPath) === normSrc(desiredPath))
      if (sameSource) throw new Error('当前选择的数据源已经在运行，无需重复启动')
      const stopped = await api.post('/realtime/stop')
      const stopData = stopped?.data?.data || stopped?.data || {}
      if (stopData.success === false) throw new Error(stopData.message || '当前检测尚未完全停止，请稍后重试')
    }
    if (desiredSourceType === 'carla') {
      const connection = await connectCarla()
      const connectionData = connection?.data?.data || connection?.data || {}
      if (connectionData.success === false || connectionData.connected === false) {
        throw new Error(connectionData.message || 'CARLA 连接失败')
      }
    }
    const switchPayload = { source_type: desiredSourceType }
    if (desiredSourceType === 'video') switchPayload.video_path = desiredPath
    if (desiredSourceType === 'camera') switchPayload.camera_index = Number(cameraIndex.value) || 0
    const switched = await setRealtimeSource(switchPayload)
    const switchData = switched?.data?.data || switched?.data || {}
    if (switchData.success === false) throw new Error(switchData.message || '切换数据源失败')

    const payload = {}
    if (desiredSourceType === 'camera') payload.camera_index = Number(cameraIndex.value) || 0
    else if (desiredSourceType === 'video') payload.video_path = desiredPath
    const response = await api.post('/realtime/start', payload)
    const result = response?.data?.data || response?.data || {}
    if (result.success === false || result.data?.success === false) {
      throw new Error(result.message || result.data?.message || '后端未确认启动成功')
    }
    ElMessage.success('数据源已切换，检测已启动')
    streamUrl.value = buildStreamUrl()
    streamOk.value = false
  } catch (e) {
    ElMessage.error('启动失败：' + (e?.response?.data?.message || e?.response?.data?.detail || e.message))
  } finally {
    busy.value = false
  }
}
async function stopDetection() {
  try { await api.post('/realtime/stop'); ElMessage.info('已停止') } catch (e) { /* ignore */ }
}

async function pushSettings() {
  try {
    // ★★2026-10-09 由 DSH 修复：**不再连带推送两个付费云端开关**。
    //
    // 用户报的现象："两个云端开关有时候会自动打开"。
    // 根因（设计单 §8）：本函数被"检测项勾选 / 置信度滑条 / 确认时长 / 冷却期"
    //   等多处控件调用，而它**顺手把 cloud_consult / cloud_review 也推回后端**
    //   （按**内存里的当前值**）。只要内存里的值不是用户以为的值
    //   （用户在设置页关了、而从没进过本页 -> 本页从未 loadSettings；
    //     或 loadSettings 因超时走了 catch 分支没赋值；或组件默认值是 true），
    //   就会**静默把付费开关打开** —— 每次违规事件都打 2~3 家云 API（真花钱）。
    //   后端侧本来是对的：`update_runtime_settings()` 只更新传入的字段。
    //
    // 现在这两个开关**只由各自的控件单独推送**（见 pushCloudReview / pushCloudConsult）。
    const response = await api.post('/realtime/settings', {
      enabled_types: settings.enabled_types,
      min_confidence: { _default: confDefault.value },
      hold_sec: holdSec.value,
      cooldown_sec: cooldownSec.value,
      display_mode: displayMode.value,
      pedestrian_display: settings.pedestrian_display,
    })
    const data = response?.data?.data || response?.data
    if (Array.isArray(data?.effective_model_sequence)) {
      effectiveModelSequence.value = data.effective_model_sequence
    }
  } catch (e) { /* ignore */ }
}
/** 逐帧云端咨询开关（★2026-10-09 新增：与 cloud_review 拆开，各自单独推送） */
async function pushCloudConsult() {
  try {
    const r = await api.post('/realtime/settings', { cloud_consult: settings.cloud_consult })
    const d = r?.data?.data || r?.data
    if (d && typeof d.cloud_consult === 'boolean') settings.cloud_consult = d.cloud_consult
    ElMessage[settings.cloud_consult ? 'warning' : 'success'](
      settings.cloud_consult ? '已开启逐帧云端咨询（不确定的帧会咨询云端，计费）'
                             : '已关闭逐帧云端咨询')
  } catch (e) {
    ElMessage.error('切换逐帧云端咨询失败：' + (e?.response?.data?.detail || e.message))
    await loadSettings()
  }
}

/** ★云端 AI 复核总开关（2026-10-06 由 DSH 新增）
 *  只改这一项（不连带推其它设置），并按后端返回的实际值回写，
 *  避免"界面显示关了、后端其实还开着"这种最费钱的假象。
 */
async function pushCloudReview() {
  try {
    const r = await api.post('/realtime/settings', { cloud_review: settings.cloud_review })
    const d = r?.data?.data || r?.data
    if (d && typeof d.cloud_review === 'boolean') settings.cloud_review = d.cloud_review
    if (settings.cloud_review) {
      ElMessage.warning('已开启事件级云端 AI 复核：每条违规事件都会产生云端调用（计费）')
    } else {
      ElMessage.success('已关闭事件级云端 AI 复核：事件将转「待人工复核」，不再产生云端费用')
    }
  } catch (e) {
    ElMessage.error('切换云端 AI 复核失败：' + (e?.response?.data?.detail || e.message))
    // 失败则回读真实状态，绝不让界面与后端不一致
    await loadSettings()
  }
}

/** 切换标注档位（2026-10-04 由 DSH 新增）——只改这一项，不连带推其它设置 */async function pushDisplayMode() {
  try {
    const r = await api.post('/realtime/settings', { display_mode: displayMode.value })
    const d = r?.data?.data || r?.data
    if (d && d.display_mode) displayMode.value = d.display_mode
  } catch (e) {
    ElMessage.error('切换标注档位失败')
  }
}

async function loadSettings() {
  try {
    const r = await api.get('/realtime/settings')
    const d = r?.data?.data || r?.data
    if (d) {
      if (d.enabled_types) Object.assign(settings.enabled_types, d.enabled_types)
      if (Array.isArray(d.effective_model_sequence)) {
        effectiveModelSequence.value = d.effective_model_sequence
      }
      // ★★2026-10-09 由 DSH 修复（fail-open）：原来写的是 `d.cloud_consult !== false`
      //   —— 字段**缺失**（后端异常/返回空对象）时会当成 true，于是界面显示"已开"，
      //   再叠加 pushSettings 的连带推送就真的把它打开了。
      //   现在：**只有后端明确返回布尔值才回写**；拿不到就保持"未同步"并置灰控件，
      //   绝不猜、绝不默认开。
      if (typeof d.cloud_consult === 'boolean') {
        settings.cloud_consult = d.cloud_consult
        cloudSynced.value = true
      } else {
        cloudSynced.value = false
      }
      if (typeof d.cloud_review === 'boolean') {
        settings.cloud_review = d.cloud_review
        cloudSynced.value = true
      } else {
        cloudSynced.value = false
      }
      confDefault.value = d.min_confidence?._default ?? confDefault.value
      holdSec.value = d.hold_sec ?? holdSec.value
      cooldownSec.value = d.cooldown_sec ?? cooldownSec.value
      if (d.display_mode) displayMode.value = d.display_mode
      if (!cloudSynced.value) {
        console.warn('[LiveMonitor] 云端开关状态未同步（后端未返回布尔值）——已置灰，不会推送')
      }
    } else {
      cloudSynced.value = false
    }
  } catch (e) {
    // ★读取失败绝不 fail-open：置灰 + 不推送（宁可显示"未知"，也不能假装开着/关着）
    cloudSynced.value = false
    console.warn('[LiveMonitor] 读取运行时设置失败，云端开关已置灰：', e && e.message)
  }
}

/** 兼容两种响应结构（2026-10-03 由 DSH 修正）
 *
 * 本项目的 api 实例装有响应拦截器，会把 axios 的 response.data **解包**，
 * 因此 r.data 直接就是后端 JSON（{"success":true,"data":[...],"total":N}）。
 * 但部分调用点（如 realtimeRequest）或未来改动可能不解包，故此处两种都兼容。
 * 之前直接写 r?.data?.data 取到 undefined，导致证据墙恒空。
 */
function unwrapPayload(r) {
  const d = r?.data
  if (d && typeof d === 'object' && !Array.isArray(d) && ('data' in d || 'success' in d)) {
    return d                      // 已解包：{success, data, total}
  }
  if (Array.isArray(d)) return { data: d }
  return (d && typeof d === 'object') ? d : {}
}

async function loadEvidence() {
  try {
    // 数据源改用 /api/realtime/evidence（2026-10-03 由 DSH 修正）
    // 原实现调 /violations/list 且图片路径靠猜，实测抓拍墙恒空。
    const r = await api.get('/realtime/evidence', { params: { limit: 24 } })
    const payload = unwrapPayload(r)
    const rows = Array.isArray(payload.data) ? payload.data : []
    evidence.value = rows.map(x => ({
      name: x.name,
      url: `${API_BASE}${x.url}`,
      label: x.type_cn || x.type || '违规',
      time: String(x.time || '').slice(4),          // 兼容旧显示（紧凑）
      // ★2026-10-10 新增：后端已回带的关键信息
      captured_at_disp: String(x.captured_at || '').replace('T', ' ').slice(0, 19),
      violation_at: x.violation_at ? String(x.violation_at).replace('T', ' ').slice(0, 19) : '',
      track_id: x.track_id,
      confidence: x.confidence,
      plate_number: x.plate_number,
      review_status: x.review_status,
      kb: x.size_kb,
    }))
    evidenceTotal.value = payload.total || rows.length
  } catch (e) {
    evidence.value = []
    evidenceTotal.value = 0
  }
}

function onSourceKindChange() {
  if (sourceKind.value === 'stream' && !/^https?:\/\//.test(sourceValue.value)) {
    sourceValue.value = 'http://192.168.1.5:8080/video'
  }
}

// ===== 测速标定 + 信号灯 ROI（2026-10-06 由 DSH 新增）=====
/** 保存标定后回读一次，让按钮的"未标"警告立刻消失 */
async function onCalibrationSaved(cfg) {
  const n = (cfg?.traffic_light_roi || []).length
  if (n) {
    roiMissing.value = false
    ElMessage.success(`信号灯 ROI 已保存 ${n} 个：闯红灯灯态将只认 ROI 内的灯`)
  } else {
    ElMessage.warning('未保存信号灯 ROI —— 闯红灯判定仍取"画面里任意一盏灯"，不可信')
  }
  await loadRoiState()
}

/** 只读一次场景标注，判断是否已标信号灯 ROI（供按钮提示） */
async function loadRoiState() {
  try {
    // ★2026-10-09 由 DSH 修正：读**正在运行的源**的标注，而不是输入框的源。
    // 否则会出现"按钮说未标、其实运行中的源已标好"（或反过来），
    // 同一个"输入框 ≠ 运行源"的病根。
    const r = await api.get('/scene/config', { params: { source: calSrc.value } })
    const d = r?.data?.data || r?.data || {}
    roiMissing.value = !(Array.isArray(d.traffic_light_roi) && d.traffic_light_roi.length)
  } catch (e) { /* 未标注过：保持原状态 */ }
}

// ★2026-10-09 由 DSH 新增：**源一变就重新判断"ROI 标没标"**。
// 实测踩到：页面挂载时后端还没在跑（runningSource 为空 -> 请求打到空源 ->
// roiMissing=true），之后 /status 回来了、源变成了已标定的演示视频，
// 但按钮**一直停在"⚠（未标）"** —— 又是一次"结论算对了、却没有更新时机"。
watch(calSrc, (v, ov) => {
  if (v && v !== ov) loadRoiState()
})

// ===== 场景标注（2026-10-04 由 DSH 重构：多类型区域 + 相机参数）=====
// 用户原话："导入视频时最关键的斑马线，公路，人行道，可停车，不可停车……
//           最好需要人工手绘的步骤怎么不见了？"
// 另外实测证明：几何测速必须知道相机真实参数，否则偏 2.4 倍甚至算出 158km/h。
const ZONE_TYPES = [
  { key: 'crosswalk',   label: '斑马线',   color: '#22D3EE' },
  { key: 'road',        label: '公路区域', color: '#60A5FA' },
  { key: 'sidewalk',    label: '人行道',   color: '#A78BFA' },
  { key: 'parking',     label: '可停车区', color: '#34D399' },
  { key: 'no_parking',  label: '禁停区',   color: '#F87171' },
]
const zoneType = ref('crosswalk')
const zones = ref([])                       // [{type, points:[[x,y],...]}]
const saveBusy = ref(false)
const cam = reactive({ height: 8.0, pitch: -20.0, fov: 70.0 })
// 已载入的行驶方向（2026-10-06 由 DSH 新增）：保存时沿用而不是硬编码，
// 避免把 scene 里人工/标定得到的 road_direction 冲掉。
const roadDir = ref('')

function zoneLabel(k) {
  const z = ZONE_TYPES.find(t => t.key === k)
  return z ? z.label : k
}
function polyStr(pts) {
  return (pts || []).map(p => `${p[0]},${p[1]}`).join(' ')
}
function addZone() {
  if (points.value.length < 3) { ElMessage.warning('至少需要 3 个点'); return }
  zones.value.push({ type: zoneType.value, points: points.value.map(p => [...p]) })
  points.value = []
  ElMessage.success(`已添加「${zoneLabel(zoneType.value)}」（共 ${zones.value.length} 个区域）`)
}
function removeZone(i) { zones.value.splice(i, 1) }
function applyPreset(k) {
  const p = { pole8: [8, -20, 70], pole6: [6, -15, 70], high12: [12, -28, 70] }
  const v = p[k] || p.pole8
  cam.height = v[0]; cam.pitch = v[1]; cam.fov = v[2]
}

// ppm 预览：让用户当场看到参数是否合理（几何公式与后端一致）
const ppmPreview = computed(() => {
  const H = frameH.value || 576, W = frameW.value || 1280
  const f = W / (2 * Math.tan((cam.fov * Math.PI / 180) / 2))
  const th = cam.pitch * Math.PI / 180
  const cp = Math.cos(th), sp = Math.sin(th)
  const fwdX = cp, fwdZ = sp, upX = -sp, upZ = cp
  function distAt(v) {
    const t = -(v - H / 2) / f
    const dx = fwdX + t * upX, dz = fwdZ + t * upZ
    if (Math.abs(dz) < 1e-9) return null
    const s = -cam.height / dz
    return s > 0 ? Math.abs(s * dx) : null
  }
  function ppmAt(v) {
    const d1 = distAt(v - 1), d2 = distAt(v + 1)
    if (d1 == null || d2 == null) return null
    const dm = Math.abs(d2 - d1)
    return dm > 1e-9 ? 1 / (dm / 2) : null
  }
  const near = ppmAt(H * 0.95), mid = ppmAt(H * 0.5)
  if (!near || !mid) return null
  return { low: near.toFixed(0), high: mid.toFixed(1) }
})

function openSceneDialog() {
  points.value = []
  sceneDlg.value = true
  loadSceneConfig()
}

// 载入已有标注，便于继续编辑（而不是每次从零开始）
async function loadSceneConfig() {
  try {
    const r = await api.get('/scene/config', { params: { source: sourceValue.value } })
    const d = r?.data?.data || r?.data
    const cfg = d?.config || d || {}
    const out = []
    const put = (key, type) => {
      (cfg[key] || []).forEach(poly => {
        if (Array.isArray(poly) && poly.length >= 3) out.push({ type, points: poly })
      })
    }
    put('crosswalk_zones', 'crosswalk')
    put('road_zones', 'road')
    put('sidewalk_zones', 'sidewalk')
    put('parking_zones', 'parking')
    put('no_parking_zones', 'no_parking')
    zones.value = out
    if (cfg.camera_height_m != null) cam.height = Number(cfg.camera_height_m)
    if (cfg.camera_pitch_deg != null) cam.pitch = Number(cfg.camera_pitch_deg)
    if (cfg.fov_deg != null) cam.fov = Number(cfg.fov_deg)
    roadDir.value = cfg.road_direction || ''
    if (out.length) ElMessage.info(`已载入 ${out.length} 个已标注区域`)
  } catch (e) { /* 首次使用时没有配置，忽略 */ }
}

function onCanvasClick(ev) {
  const img = sceneImg.value
  if (!img) return
  const rect = img.getBoundingClientRect()
  const nw = img.naturalWidth || frameW.value
  const nh = img.naturalHeight || frameH.value
  frameW.value = nw; frameH.value = nh
  const x = Math.round((ev.clientX - rect.left) / rect.width * nw)
  const y = Math.round((ev.clientY - rect.top) / rect.height * nh)
  // 多边形不再限制 4 点（公路/人行道等区域需要更多点）；上限 20 防止误点
  if (points.value.length >= 20) {
    ElMessage.warning('单区域最多 20 个点，请先「添加到列表」或清空')
    return
  }
  points.value.push([x, y])
}

function undoPoint() { points.value.pop() }
function clearPoints() { points.value = [] }

async function aiDetect() {
  aiBusy.value = true
  try {
    const r = await api.post('/scene/auto-detect', null,
      { params: { source: sourceValue.value, use_current: false } })
    const d = r?.data?.data || r?.data
    const z = d?.crosswalk_zones || []
    if (z.length) {
      points.value = z[0].map(p => [Math.round(p[0]), Math.round(p[1])])
      zoneType.value = 'crosswalk'
      ElMessage.warning('已填入 AI 建议的斑马线，请人工核对后再「添加到列表」')
    } else {
      ElMessage.info('AI 未检测到斑马线，请手动点击角点')
    }
  } catch (e) {
    ElMessage.error('AI 检测失败')
  } finally { aiBusy.value = false }
}

async function saveScene() {
  saveBusy.value = true
  try {
    // 按类型分组（后端 _ALLOWED_KEYS 已包含这些字段）
    const cfg = {
      crosswalk_zones: [], road_zones: [], sidewalk_zones: [],
      parking_zones: [], no_parking_zones: [],
      camera_height_m: cam.height,
      camera_pitch_deg: cam.pitch,
      fov_deg: cam.fov,
      frame_width: frameW.value,
      frame_height: frameH.value,
      // ★2026-10-06 由 DSH 新增：**清除**历史遗留的 pixel_per_meter。
      // 病根链：realtime_detector 的 scene_config 默认塞 `pixel_per_meter: 10`
      // （违停/旧规则兜底用），只要它落在 scene 标注里，就会一路传进
      // SpeedCalibrator 并**抢在相机几何之前**当上标定依据 ——
      // 表现为后台显示"已标定（手工 ppm）"，但地平线/ppm 表/可解比例全空。
      // 本页只负责人手绘区域与相机几何，因此明确清除该字段（传 null 即删除）。
      pixel_per_meter: null,
      // ★2026-10-06 由 DSH 修正：原来硬编码 'south'，会把盘上的 road_direction
      // 覆盖掉（演示视频实测盘上是 'up'）。而且本演示机位是纵深机位，
      // "画面左右"推不出车道方向 —— 逆行判定故意留空（判不准就不判）。
      // 这里改成"沿用已载入的值，没有就不发这个字段"。
      ...(roadDir.value ? { road_direction: roadDir.value } : {}),
    }
    const map = {
      crosswalk: 'crosswalk_zones', road: 'road_zones', sidewalk: 'sidewalk_zones',
      parking: 'parking_zones', no_parking: 'no_parking_zones',
    }
    zones.value.forEach(z => { (cfg[map[z.type]] ||= []).push(z.points) })
    // 有禁停区时同时打开场景级标志（供 violation_rules 参考）
    cfg.is_no_parking_zone = cfg.no_parking_zones.length > 0

    await api.post('/scene/config', {
      source: sourceValue.value,
      config: cfg,
      annotated_by: 'manual',
    })
    const n = zones.value.length
    ElMessage.success(`已保存：${n} 个区域 + 相机参数（${cam.height}m / ${cam.pitch}° / ${cam.fov}°）`)
    sceneDlg.value = false
  } catch (e) {
    ElMessage.error('保存失败：' + (e?.response?.data?.detail || e.message))
  } finally { saveBusy.value = false }
}

onMounted(() => {
  demoOverlayTimer = setInterval(pollDemoOverlay, 66)
  pollDemoOverlay()
  demoOverlayRaf = requestAnimationFrame(drawDemoOverlay)
  demoOverlayObserver = new ResizeObserver(() => drawDemoOverlay())
  if (videoWrap.value) demoOverlayObserver.observe(videoWrap.value)
  loadSettings()
  refresh()
  refreshCarlaStatus()
  refreshTrafficState()
  carlaStatusTimer = setInterval(refreshCarlaStatus, 5000)
  trafficStateTimer = setInterval(refreshTrafficState, 2000)
  loadEvidence()
  loadRoiState()          // 2026-10-06 由 DSH 新增：按钮上标出"信号灯 ROI 未标"
  loadDemoUrl()           // 2026-11-19：顶栏「视频接入」地址
  // ★2026-10-09 由 DSH 新增：把输入框对齐到"后端正在跑的源"（只对齐一次）。
  // 这是"干掉硬编码默认源"后的配套动作 —— 否则用户每次刷新都要手打一遍长路径。
  syncFromStatusOnce()
  // ★2026-10-10 由 DSH 调整：1.5s -> 0.8s。
  //   实测右栏一条违规的可见窗口只有 ~2.9 秒，而 1.5 秒的轮询意味着
  //   "最坏情况整段错过"（用户反馈"来不及反应"）。配合后端保留已离开画面的告警，
  //   这里再把采样周期缩短到 0.8 秒，让告警更快出现。
  timer = setInterval(refresh, 800)
  // ★2026-10-11 由 DSH 新增：接上违规 WebSocket 推送 —— 后端一判定成立就**立刻**刷新，
  //   不再等下一次轮询（实测后端->接口延迟 0ms，慢的全是轮询等待）。
  //   轮询保留作为兜底（断线/后端没推时仍能更新）。
  connectViolationWs()
  // 全屏状态监听（2026-10-04 由 DSH 新增）：让按钮图标随状态切换
  document.addEventListener('fullscreenchange', onFsChange)
})
onUnmounted(() => {
  alive = false
  if (demoOverlayTimer) clearInterval(demoOverlayTimer)
  if (demoOverlayRaf) cancelAnimationFrame(demoOverlayRaf)
  if (demoOverlayObserver) demoOverlayObserver.disconnect()
  if (timer) clearInterval(timer)
  if (carlaStatusTimer) clearInterval(carlaStatusTimer)
  if (trafficStateTimer) clearInterval(trafficStateTimer)
  if (zoomTimer) clearTimeout(zoomTimer)
  closeViolationWs()
  document.removeEventListener('fullscreenchange', onFsChange)
})
</script>

<style scoped>
.live-page { padding: 12px; display: flex; flex-direction: column; gap: 12px; }

/* ---------- 顶部状态条 ---------- */
.live-bar {
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
  background: var(--zt-surface); border: 1px solid var(--zt-border);
  border-radius: var(--zt-radius); padding: 8px 14px; flex-wrap: wrap;
}
.bar-left { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; }
.bar-right { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.bar-title { font-weight: 600; color: var(--zt-text); }
.bar-meta { font-size: 12px; color: var(--zt-text-muted); }
/* 实时链路徽标（2026-11-26 Task-01）：直连=绿，回退=橙，降级一眼可见 */
.link-badge {
  padding: 1px 8px;
  border: 1px solid currentColor;
  border-radius: 10px;
}
.link-badge--direct { color: var(--zt-success, #16A085); }
.link-badge--proxy { color: #d98500; }
/* 视频接入入口（2026-11-19） */
.bar-link {
  font-size: 12px; color: var(--zt-success, #16A085); text-decoration: none;
  padding: 2px 9px; border: 1px solid currentColor; border-radius: 10px;
  opacity: .85; transition: opacity .2s, background .2s;
}
.bar-link:hover { opacity: 1; background: rgba(22, 160, 133, .12); }
.bar-link--off { opacity: .45; color: var(--zt-text-muted); border-color: currentColor; }
.qr-pop-warn {
  margin-top: 8px; padding: 8px 10px; border-radius: 6px;
  font-size: 11px; line-height: 1.7; color: #F08A6A;
  background: rgba(229, 89, 52, .12); border: 1px solid rgba(229, 89, 52, .4);
}
.dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
.dot.on { background: var(--zt-success); box-shadow: 0 0 0 3px rgba(22,163,74,.18); }
.dot.off { background: var(--zt-text-muted); }
/* 云端复核关闭时的醒目提示（2026-10-06 由 DSH 新增） */
.ck-warn :deep(.el-checkbox__label) { color: #b45309; font-weight: 600; }
/* 灯态作用域徽标（2026-10-06 由 DSH 新增）：未标 ROI 必须一眼看出来 */
.bar-meta.scope { padding: 1px 7px; border-radius: 9px; border: 1px solid transparent; }
/* ★2026-10-10 由 DSH 新增：右栏"已离开画面"的违规卡片标记
   背景：违规车驶出画面后告警会保留到 TTL 结束，必须让用户一眼看出
   "这条不是画面里正在违规的那辆车"，否则会造成误判。 */
.vc-stale {
  font-size: 10px; padding: 1px 6px; border-radius: 8px; white-space: nowrap;
  color: #b45309; background: rgba(245, 158, 11, .16);
  border: 1px solid rgba(245, 158, 11, .45);
}
/* "重复出现"：与"已离开画面"同形不同色，避免误读 */
.vc-repeat {
  color: #1d4ed8; background: rgba(59, 130, 246, .14);
  border-color: rgba(59, 130, 246, .42);
}
/* ★2026-10-10：抓拍证据卡片的关键信息行（违法时间由 .shot-time 承载） */
.shot-meta {
  display: block; font-size: 11px; color: var(--zt-text-muted);
  margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.scope--roi { color: var(--zt-success); background: rgba(22, 163, 74, .10);
  border-color: rgba(22, 163, 74, .35); }
.scope--frame { color: #b45309; background: rgba(245, 158, 11, .14);
  border-color: rgba(245, 158, 11, .45); font-weight: 600; }
.scope--roi_miss { color: #b91c1c; background: rgba(239, 68, 68, .12);
  border-color: rgba(239, 68, 68, .4); font-weight: 600; }

/* ★2026-10-09 由 DSH 新增：「当前生效源」条（baseline 独占一行）
   存在意义：界面上必须有一处**直接告诉用户后端在跑哪个视频**，
   否则用户无法自己校验标定到底标到哪去了（这正是上一轮的核心痛点）。 */
.src-bar {
  flex-basis: 100%; margin-top: 6px; padding-top: 6px;
  border-top: 1px dashed var(--zt-border);
  font-size: 12px; color: var(--zt-text-muted);
  display: flex; align-items: center; gap: 8px; flex-wrap: wrap;
}
.src-bar.bad { color: #b91c1c; font-weight: 600; }
.src-bar .src-path {
  font-family: Consolas, Menlo, monospace; font-size: 11px;
  background: rgba(127, 127, 127, .12); padding: 1px 6px; border-radius: 4px;
  max-width: 62vw; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}

/* ---------- 三栏舞台（裸眼 3D） ---------- */
.stage {
  display: grid; grid-template-columns: 1fr 2.1fr 1fr; gap: 26px;
  perspective: 1200px; perspective-origin: 50% 45%;
  align-items: start;
}
.panel {
  background: var(--zt-surface); border: 1px solid var(--zt-border);
  border-radius: var(--zt-radius-lg); overflow: hidden;
  box-shadow: var(--zt-shadow-sm);
  transition: transform .55s var(--zt-ease), box-shadow .55s var(--zt-ease);
  will-change: transform;
}
/* 两侧向中央倾斜（2026-10-03 由 DSH 加大角度：9° -> 16°，包裹感更强） */
.panel--left  { transform: rotateY(16deg) translateZ(-30px) scale(.97); transform-origin: right center; }
.panel--right { transform: rotateY(-16deg) translateZ(-30px) scale(.97); transform-origin: left center; }
.stage:hover .panel--left  { transform: rotateY(11deg) translateZ(-14px) scale(.985); }
.stage:hover .panel--right { transform: rotateY(-11deg) translateZ(-14px) scale(.985); }
/* 2026-11-19：中间面板不再抬升（原 translateZ(36px)）。
   视频每 40ms 换一张大图，挂在 perspective 里意味着每帧都要重新做 3D 投影
   和阴影 —— 实测是管理端比手机端卡的主要来源之一。两侧仍保留倾斜，
   中间的"浮起来"由更重的阴影补足，仍然是三栏层次。 */
.panel--center { transform: none; will-change: auto; box-shadow: var(--zt-shadow-lg); }

.panel-head {
  display: flex; align-items: center; justify-content: space-between;
  padding: 8px 12px; border-bottom: 1px solid var(--zt-border);
  background: var(--zt-surface-2);
}
.ph-title { font-size: 13px; font-weight: 600; color: var(--zt-text-secondary); }
.ph-count { font-family: var(--zt-font-mono); font-size: 15px; font-weight: 600; color: var(--zt-success); }
.ph-count.danger { color: var(--zt-danger); }
.panel-body { padding: 8px; display: flex; flex-direction: column; gap: 8px;
  max-height: 460px; overflow-y: auto; }

/* 车辆卡片 */
.vcard {
  border: 1px solid var(--zt-border); border-left-width: 3px;
  border-radius: var(--zt-radius-sm); padding: 7px 9px;
  background: var(--zt-surface); transition: all .25s var(--zt-ease);
}
.vcard--ok  { border-left-color: var(--zt-success); }
.vcard--bad { border-left-color: var(--zt-danger); background: var(--zt-danger-soft); }
.vc-top { display: flex; justify-content: space-between; align-items: baseline; gap: 6px; }
.vc-id { font-family: var(--zt-font-mono); font-weight: 700; font-size: 13px; color: var(--zt-text); }
.vc-type { font-size: 12px; color: var(--zt-text-muted); }
.vc-violation {
  margin-top: 3px; font-size: 12px; font-weight: 600; color: var(--zt-danger);
}
.vc-metrics { display: flex; gap: 8px; align-items: baseline; margin-top: 3px; }
.vc-speed { font-family: var(--zt-font-mono); font-size: 12px; color: var(--zt-text-secondary); }
.vc-speed i { font-style: normal; font-size: 10px; color: var(--zt-text-muted); margin-left: 1px; }
.vc-speed.muted { color: var(--zt-text-muted); }
.vc-dir { font-size: 11px; color: var(--zt-text-muted); }
.vc-conf { margin-left: auto; font-family: var(--zt-font-mono); font-size: 12px; color: var(--zt-danger); }
/* 真实车速 + 可信度徽标（2026-10-03 由 DSH 新增） */
.vc-speedkm { display: flex; align-items: center; gap: 6px; margin-top: 4px; }
.vc-kmh { font-family: var(--zt-font-mono); font-size: 13px; font-weight: 600; color: var(--zt-text); }
.vc-kmh i { font-style: normal; font-size: 10px; color: var(--zt-text-muted); margin-left: 1px; }
.vc-badge {
  font-size: 10px; padding: 1px 6px; border-radius: 3px; line-height: 1.6;
  border: 1px solid transparent;
}
.vc-badge.ok { background: rgba(22,163,74,.12); color: #16A34A; border-color: rgba(22,163,74,.35); }
.vc-badge.assumed { background: rgba(217,119,6,.12); color: #D97706; border-color: rgba(217,119,6,.35); }
.vc-badge.warn { background: rgba(220,38,38,.10); color: #DC2626; border-color: rgba(220,38,38,.32); }
.vc-plate {
  margin-top: 4px; display: inline-block; padding: 1px 7px; border-radius: 3px;
  background: #1D4ED8; color: #fff; font-family: var(--zt-font-mono); font-size: 11px; letter-spacing: .5px;
}
.empty { padding: 22px 0; text-align: center; color: var(--zt-text-muted); font-size: 12px; }

/* 动态迁移动画：右侧 -> 消失，左侧 -> 出现 */
.slide-left-enter-active, .slide-right-enter-active { transition: all .45s var(--zt-ease); }
.slide-left-enter-from   { opacity: 0; transform: translateX(-24px); }
.slide-right-enter-from  { opacity: 0; transform: translateX(24px); }

/* ---------- 视频区 ---------- */
.video-wrap { position: relative; background: #0B0D10; min-height: 300px; }
.video-img {
  display: block; width: 100%; height: auto;
  /* ★2026-11-19：把每 50ms 换一次的 MJPEG 大图提升为独立合成层。
     父级 .panel--center 处在 perspective 里（translateZ(36px) + 大阴影），
     不隔离的话每换一帧都要重绘/重投影整个面板 —— 手机端看同一路流不卡，
     差别就在这里（手机页只有一张裸 <img>）。 */
  transform: translateZ(0);
  backface-visibility: hidden;
}
.demo-overlay-canvas {
  position: absolute; inset: 0; z-index: 1; width: 100%; height: 100%;
  pointer-events: none;
}
.video-mask {
  position: absolute; inset: 0; display: flex; flex-direction: column;
  align-items: center; justify-content: center; gap: 6px;
  color: #8A9099; font-size: 13px; background: #0B0D10;
}
.video-mask .hint { font-size: 12px; color: #5A6070; }
.video-badge {
  position: absolute; top: 8px; left: 10px; display: flex; align-items: center; gap: 5px;
  padding: 2px 8px; border-radius: 3px; background: rgba(220,38,38,.88);
  color: #fff; font-size: 11px; font-weight: 600; letter-spacing: .5px;
}
.rec-dot { width: 6px; height: 6px; border-radius: 50%; background: #fff; animation: blink 1.4s infinite; }
@keyframes blink { 0%,100% { opacity: 1 } 50% { opacity: .25 } }

/* 拉近-定格-拉远 图层（仅展示） */
/* 全屏按钮（2026-10-04 由 DSH 新增）：视频右下角，悬停淡入 */
.fs-btn {
  position: absolute; right: 10px; bottom: 10px; z-index: 6;
  width: 32px; height: 32px; border-radius: 6px; cursor: pointer;
  border: 1px solid rgba(255,255,255,.35);
  background: rgba(0,0,0,.45); color: #fff; font-size: 15px; line-height: 1;
  display: flex; align-items: center; justify-content: center;
  opacity: .55; transition: opacity .2s, background .2s, transform .2s;
}
.fs-btn:hover { opacity: 1; background: rgba(0,0,0,.72); transform: scale(1.06); }
/* 手机扫码按钮 + 弹层（2026-11-19） */
.qr-btn {
  position: absolute; right: 10px; top: 8px; z-index: 6;
  height: 26px; padding: 0 10px; border-radius: 6px; cursor: pointer;
  border: 1px solid rgba(255,255,255,.35);
  background: rgba(0,0,0,.45); color: #fff; font-size: 12px; line-height: 1;
  opacity: .6; transition: opacity .2s, background .2s;
}
.qr-btn:hover { opacity: 1; background: rgba(0,0,0,.72); }
.qr-pop {
  position: absolute; right: 10px; top: 42px; z-index: 8;
  width: 240px; padding: 12px; border-radius: 10px;
  background: rgba(12,20,32,.97); border: 1px solid rgba(255,255,255,.16);
  box-shadow: 0 12px 32px rgba(0,0,0,.55); color: #DCE7F4;
}
.qr-pop-head { display: flex; align-items: center; justify-content: space-between;
  font-size: 13px; margin-bottom: 8px; }
.qr-pop-close { cursor: pointer; color: #8E9AAF; padding: 0 2px; }
.qr-pop-close:hover { color: #fff; }
.qr-pop-img { display: block; width: 100%; border-radius: 6px; background: #fff; }
.qr-pop-url { margin-top: 8px; font-family: ui-monospace, Menlo, Consolas, monospace;
  font-size: 11px; color: #16A085; word-break: break-all; }
.qr-pop-hint { margin-top: 6px; font-size: 11px; line-height: 1.6; color: #8E9AAF; }
.qr-pop-hint code { color: #E8ECF4; background: rgba(255,255,255,.08); padding: 0 3px; border-radius: 3px; }
/* 全屏时让视频铺满并保持比例 */
.video-wrap:fullscreen { background: #000; display: flex; align-items: center; justify-content: center; }
.video-wrap:fullscreen .video-img { width: 100%; height: 100%; object-fit: contain; }
.video-wrap:fullscreen .zoom-pip { width: 22%; max-width: 460px; right: 20px; bottom: 20px; }
.video-wrap:fullscreen .fs-btn { right: 20px; bottom: 20px; opacity: .8; }
.zoom-pip-cap b { font-weight: 600; }
/* 聚焦小窗（画中画）：右下角，不遮挡主画面（2026-10-04 由 DSH 重写） */
.zoom-pip {
  position: absolute; right: 12px; bottom: 12px;
  width: 30%; max-width: 320px;
  border-radius: 8px; overflow: hidden;
  border: 2px solid rgba(255, 255, 255, .75);
  box-shadow: 0 8px 28px rgba(0, 0, 0, .55);
  pointer-events: none; background: #0B0D10;
}
.zoom-pip-img { display: block; width: 100%; height: auto; }
.zoom-pip-cap {
  position: absolute; left: 0; right: 0; bottom: 0;
  padding: 2px 8px; font-size: 10px; color: #fff;
  background: linear-gradient(transparent, rgba(0, 0, 0, .72));
}
.zoom-enter-active { transition: transform .3s cubic-bezier(.2,.8,.2,1), opacity .3s ease; }
.zoom-leave-active { transition: transform .35s cubic-bezier(.4,0,.8,.2), opacity .35s ease; }
.zoom-enter-from  { transform: scale(.35); opacity: 0; }
.zoom-leave-to    { transform: scale(.35); opacity: 0; }

/* ---------- 控制台 ---------- */
.console {
  background: var(--zt-surface); border: 1px solid var(--zt-border);
  border-radius: var(--zt-radius); padding: 10px 14px;
  display: flex; flex-direction: column; gap: 8px;
}
.con-row { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.con-label { font-size: 12px; color: var(--zt-text-muted); min-width: 60px; }
.con-tip { font-size: 11px; color: var(--zt-text-muted); }

/* ---------- 证据抓拍墙 ---------- */
.wall {
  background: var(--zt-surface); border: 1px solid var(--zt-border);
  border-radius: var(--zt-radius); padding: 10px 14px;
}
.wall-head { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }
.wall-title { font-size: 13px; font-weight: 600; color: var(--zt-text); }
.wall-sub { font-size: 11px; color: var(--zt-text-muted); }
.wall-count { font-size: 11px; color: var(--zt-primary); font-weight: 600; }
.wall-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; }
.shot { position: relative; display: block; border-radius: var(--zt-radius-sm); overflow: hidden;
  border: 1px solid var(--zt-border); }
.shot img { display: block; width: 100%; height: 96px; object-fit: cover; }
.shot-cap { position: absolute; top: 4px; left: 4px; padding: 1px 6px; border-radius: 3px;
  background: rgba(220,38,38,.9); color: #fff; font-size: 10px; }
.shot-time { position: absolute; bottom: 4px; right: 4px; font-size: 10px; color: #fff;
  background: rgba(0,0,0,.55); padding: 0 4px; border-radius: 2px; }

/* ---------- 场景标注对话框（2026-10-04 由 DSH 重构）---------- */.scene-body { display: grid; grid-template-columns: 1fr 320px; gap: 14px; }
.scene-left { min-width: 0; }
.scene-toolbar { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; flex-wrap: wrap; }
.st-label { font-size: 12px; color: var(--zt-text-muted); }
.scene-right { display: flex; flex-direction: column; gap: 12px; }
.sr-block {
  border: 1px solid var(--zt-border); border-radius: 6px; padding: 10px;
  background: var(--zt-surface-2, rgba(255,255,255,.02));
}
.sr-title { font-size: 13px; font-weight: 600; margin-bottom: 8px; color: var(--zt-text); }
.sr-count { color: var(--zt-brand, #1D4ED8); }
.sr-hint { font-size: 11px; font-weight: 400; color: var(--zt-text-muted); }
.zone-list { max-height: 190px; overflow-y: auto; }
.zone-item {
  display: flex; align-items: center; gap: 6px; padding: 4px 2px;
  font-size: 12px; border-bottom: 1px dashed var(--zt-border);
}
.zi-dot { width: 8px; height: 8px; border-radius: 50%; flex: 0 0 8px; }
.zi-name { flex: 1; color: var(--zt-text); }
.zi-pts { color: var(--zt-text-muted); font-size: 11px; }
.cam-form .cf-row { display: flex; align-items: center; gap: 6px; margin-bottom: 8px; }
.cf-label { font-size: 12px; color: var(--zt-text-muted); width: 52px; }
.cf-unit { font-size: 11px; color: var(--zt-text-muted); }
.cf-presets { display: flex; flex-wrap: wrap; gap: 2px; margin-top: 4px; }
.cf-note {
  margin-top: 8px; font-size: 11px; color: var(--zt-text-muted);
  padding: 6px 8px; border-radius: 4px; background: rgba(29,78,216,.08);
}
/* 各类型区域的描边配色 */
.poly--crosswalk  { stroke: #22D3EE; }
.poly--road       { stroke: #60A5FA; }
.poly--sidewalk   { stroke: #A78BFA; }
.poly--parking    { stroke: #34D399; }
.poly--no_parking { stroke: #F87171; }
.poly--draw       { stroke: #FBBF24; stroke-dasharray: 8 5; }
.dot--crosswalk   { background: #22D3EE; }
.dot--road        { background: #60A5FA; }
.dot--sidewalk    { background: #A78BFA; }
.dot--parking     { background: #34D399; }
.dot--no_parking  { background: #F87171; }
.scene-tip { font-size: 12px; color: var(--zt-text-secondary); margin-bottom: 8px; }
.scene-toolbar { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
.scene-count { font-size: 12px; color: var(--zt-text-muted); }
.scene-canvas { position: relative; line-height: 0; border: 1px solid var(--zt-border);
  border-radius: var(--zt-radius-sm); overflow: hidden; }
.scene-img { width: 100%; display: block; cursor: crosshair; }
.scene-svg { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; }
.poly { fill: rgba(29,78,216,.22); stroke: #1D4ED8; stroke-width: 3; }
.poly-line { fill: none; stroke: #1D4ED8; stroke-width: 3; stroke-dasharray: 8 6; }
.pt { fill: #fff; stroke: #1D4ED8; stroke-width: 3; }

@media (max-width: 1280px) {
  .stage { grid-template-columns: 1fr; perspective: none; }
  .panel--left, .panel--right, .panel--center { transform: none; }
}

/* 监控工作台视觉强化：控制区、视频舞台与告警区形成清晰层级 */
.live-page {
  gap: 14px;
}

.live-bar {
  padding: 11px 15px;
  border-radius: 12px;
  border-color: #dfe6ef;
  background: linear-gradient(115deg, #ffffff 0%, #f9fbfe 100%);
  box-shadow: 0 2px 8px rgba(16, 24, 40, .045);
}

.bar-title {
  font-size: 14px;
  letter-spacing: .01em;
}

.bar-meta {
  padding: 3px 7px;
  border-radius: 6px;
  background: #f3f6fa;
  color: #66758a;
  font-variant-numeric: tabular-nums;
}

.dot.on {
  box-shadow: 0 0 0 4px rgba(22, 163, 74, .12), 0 0 12px rgba(22, 163, 74, .22);
}

.src-bar {
  padding: 9px 10px 2px;
  border-top: 1px solid #edf0f4;
  border-radius: 0 0 8px 8px;
}

.src-bar.bad {
  padding: 9px 10px;
  border: 1px solid rgba(220, 38, 38, .2);
  border-radius: 8px;
  background: #fff6f5;
}

.stage {
  gap: 22px;
}

.panel {
  border-color: #dfe5ed;
  box-shadow: 0 5px 18px rgba(16, 24, 40, .07);
}

.panel-head {
  min-height: 42px;
  padding: 9px 13px;
}

.ph-title {
  letter-spacing: .02em;
}

@media (max-width: 1280px) {
  .live-page { padding: 4px 0; }
  .live-bar { align-items: flex-start; }
}

/* COMMAND CENTER REFINE — flatter, calmer, more legible operations surface */
.stage {
  perspective: none;
  grid-template-columns: minmax(210px, .82fr) minmax(420px, 2.15fr) minmax(230px, .9fr);
  gap: 16px;
}
.panel,
.panel--left,
.panel--right,
.panel--center,
.stage:hover .panel--left,
.stage:hover .panel--right {
  transform: none;
  will-change: auto;
}
.panel {
  border-radius: 14px;
  border-color: #dce4ee;
  box-shadow: 0 8px 26px rgba(15, 35, 65, .075);
}
.panel--center {
  border: 1px solid #26364a;
  background: #101a28;
  box-shadow: 0 14px 34px rgba(10, 25, 45, .18);
}
.panel-head {
  min-height: 48px;
  padding: 11px 14px;
  background: linear-gradient(180deg, #fbfcfe, #f4f7fb);
}
.ph-title {
  color: #33445b;
  font-size: 13px;
  font-weight: 700;
}
.ph-count {
  min-width: 28px;
  text-align: center;
  padding: 2px 8px;
  border-radius: 999px;
  background: rgba(22, 163, 74, .09);
}
.ph-count.danger {
  background: rgba(220, 38, 38, .09);
}
.panel-body {
  max-height: 520px;
  padding: 11px;
  gap: 9px;
}
.vcard {
  padding: 10px 11px;
  border-radius: 9px;
  border: 1px solid #e7edf4;
  border-left-width: 3px;
  box-shadow: 0 2px 5px rgba(15, 35, 65, .025);
}
.vcard--bad {
  background: linear-gradient(110deg, #fff7f6, #fff);
  border-color: #f3d9d7;
  border-left-color: #dc4444;
}
.vcard--ok { border-left-color: #20a46b; }
.video-wrap {
  min-height: 360px;
  background: radial-gradient(ellipse at center, #1b2b3e 0%, #0a111b 78%);
}
.video-img { min-height: 360px; object-fit: contain; }
.video-mask {
  background: radial-gradient(ellipse at center, #1b2b3e 0%, #0a111b 78%);
}
.video-badge {
  top: 13px; left: 13px;
  padding: 5px 10px;
  border: 1px solid rgba(255,255,255,.22);
  border-radius: 5px;
  letter-spacing: .12em;
}
.console {
  padding: 14px 16px;
  border-radius: 13px;
  border-color: #dce4ee;
  box-shadow: 0 4px 16px rgba(15, 35, 65, .04);
}
.con-row {
  min-height: 34px;
  padding-bottom: 5px;
}
.con-row + .con-row {
  border-top: 1px solid #edf1f5;
  padding-top: 8px;
}
.con-label {
  color: #43536a;
  font-weight: 650;
}
.wall {
  padding: 14px 16px 16px;
  border-radius: 13px;
  border-color: #dce4ee;
  box-shadow: 0 4px 16px rgba(15, 35, 65, .04);
}
.wall-head {
  min-height: 30px;
  padding-bottom: 10px;
  border-bottom: 1px solid #edf1f5;
}
.wall-title { font-size: 14px; color: #26364a; }
.shot {
  border-radius: 9px;
  background: #f7f9fc;
  transition: transform .2s ease, box-shadow .2s ease;
}
.shot:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 18px rgba(15, 35, 65, .12);
}
@media (max-width: 1280px) {
  .stage {
    grid-template-columns: minmax(0, 1fr);
    gap: 14px;
  }
  .panel--left, .panel--right, .panel--center { transform: none; }
  .panel-body { max-height: 320px; }
}
@media (max-width: 720px) {
  .live-bar { padding: 10px; }
  .con-row { align-items: flex-start; }
  .wall-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (prefers-reduced-motion: reduce) {
  .panel, .vcard, .shot, .fs-btn { transition: none !important; animation: none !important; }
}

/* Dedicated monitoring console: dark, immersive and clearly separated from admin workflows */
.live-page { margin:-28px -34px -40px; min-height:100%; padding:25px 28px 36px; gap:16px; color:#dce7f4; background:radial-gradient(ellipse at 52% -12%,rgba(47,93,145,.28),transparent 42%),linear-gradient(180deg,#0c1726 0%,#0a1320 100%); }
.live-intro { display:flex; align-items:center; justify-content:space-between; gap:18px; padding:2px 2px 4px; }
.live-intro__kicker { display:flex; align-items:center; gap:8px; margin-bottom:7px; color:#8eaed0; font-size:10px; font-weight:750; letter-spacing:.1em; }
.live-intro__kicker i { width:4px; height:4px; border-radius:50%; background:#79a8da; }
.live-intro h1 { margin:0; color:#f4f8fd; font-size:23px; font-weight:750; letter-spacing:-.035em; }
.live-intro p { margin:6px 0 0; color:#8fa2b8; font-size:11px; }
.live-intro__state { display:flex; align-items:center; gap:9px; padding:9px 13px; border:1px solid rgba(164,190,220,.18); border-radius:9px; color:#aebed0; background:rgba(255,255,255,.035); font-size:11px; white-space:nowrap; }
.live-intro__state.is-running { color:#9de0bf; border-color:rgba(67,181,128,.28); background:rgba(32,135,91,.1); }
.live-bar { padding:13px 15px; border:1px solid #29394d; border-radius:12px; background:#121f30; box-shadow:0 8px 22px rgba(0,0,0,.16); }
.bar-title { color:#eaf1f9; }
.bar-meta { color:#a2b2c5; background:#1a2a3d; }
.src-bar { color:#a9bacd; border-top-color:#2a3a4d; }
.src-bar .src-path { color:#d5e3f3; background:#1b2b3e; }
.stage { grid-template-columns:minmax(180px,.7fr) minmax(700px,2.3fr) minmax(200px,.75fr); gap:14px; align-items:stretch; perspective:none; }.stage { grid-template-columns:minmax(220px,.82fr) minmax(440px,2.15fr) minmax(240px,.9fr); gap:14px; align-items:stretch; perspective:none; }
.panel, .panel--left, .panel--right, .panel--center, .stage:hover .panel--left, .stage:hover .panel--right { transform:none; will-change:auto; border:1px solid #29394d; border-radius:13px; background:#121f30; box-shadow:0 12px 28px rgba(0,0,0,.17); }
.panel--center { overflow:hidden; border-color:#31455e; background:#080f19; }
.panel--center { overflow:hidden; border-color:#31455e; background:#080f19; }
.panel--center .video-wrap { min-width:0; min-height:390px; }
.panel--center .video-img { min-height:390px; }
.world-state-below { min-width:0; }
.panel-head { min-height:46px; padding:11px 14px; border-bottom-color:#29394d; background:#17263a; }.ph-title { color:#dce7f4; }
.ph-count { color:#7bd4a7; background:rgba(52,190,125,.1); }
.ph-count.danger { color:#ff9696; background:rgba(226,78,78,.12); }
.panel-body { max-height:570px; padding:10px; gap:8px; background:#101c2b; }
.vcard { padding:10px 11px; border-color:#2b3b4f; border-radius:9px; background:#172538; box-shadow:none; }
.vcard--ok { border-left-color:#47b982; }
.vcard--bad { border-color:#633d47; border-left-color:#e25f68; background:linear-gradient(110deg,rgba(125,43,55,.26),rgba(33,35,48,.9)); }
.vc-id { color:#edf4fc; }
.vc-type, .vc-dir, .vc-speed { color:#9fb0c4; }
.vc-kmh { color:#f0f5fb; }
.empty { color:#8498ae; }
.video-wrap { min-height:390px; background:radial-gradient(ellipse at center,#1a2c42 0%,#070e17 78%); }
.video-img { min-height:390px; object-fit:contain; }
.video-mask { color:#a4b4c7; background:radial-gradient(ellipse at center,#1a2c42 0%,#070e17 78%); }
.video-mask .hint { color:#70869e; }
.console, .wall { border:1px solid #29394d; border-radius:12px; color:#dce7f4; background:#121f30; box-shadow:0 8px 22px rgba(0,0,0,.12); }
.con-label, .con-tip, .wall-sub { color:#93a7bd; }
.con-row + .con-row, .wall-head { border-color:#29394d; }
.wall-title { color:#e2ebf5; }
.shot { border-color:#34465d; background:#18283c; }
.shot:hover { box-shadow:0 8px 18px rgba(0,0,0,.25); }
.live-page :deep(.el-input__wrapper), .live-page :deep(.el-select__wrapper) { background:#1a2a3e; box-shadow:0 0 0 1px #34475f inset; }
.live-page :deep(.el-input__inner), .live-page :deep(.el-select__placeholder), .live-page :deep(.el-select__selected-item) { color:#e1eaf5; }
.live-page :deep(.el-button:not(.el-button--primary)) { color:#d1deed; border-color:#3b4e65; background:#1a2a3e; }
.live-page :deep(.el-button:not(.el-button--primary):hover) { color:#fff; border-color:#6487b0; background:#223850; }
@media (max-width:1280px) { .stage { grid-template-columns:minmax(0,1fr); } .panel-body { max-height:330px; } }
@media (min-width:821px) and (max-width:1100px) { .live-page { margin:-22px -22px -40px; padding:22px; } }@media (max-width:820px) { .live-page { margin:-18px -16px -26px; padding:18px 16px 26px; } .live-intro { align-items:flex-start; flex-direction:column; } .live-intro__state { align-self:flex-start; } }
.runtime-context { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); overflow:hidden; border:1px solid #29394d; border-radius:12px; background:#121f30; box-shadow:0 8px 22px rgba(0,0,0,.12); }
.runtime-context > div { display:flex; min-width:0; flex-direction:column; align-items:flex-start; gap:5px; padding:13px 15px; }
.runtime-context > div + div { border-left:1px solid #29394d; }
.runtime-context__label { color:#8fa5bd; font-size:10px; font-weight:700; letter-spacing:.04em; }
.runtime-context strong { color:#e2ebf5; font-size:12px; line-height:1.5; }
.runtime-context__hint { color:#778da5; font-size:10px; line-height:1.5; }
.runtime-context__carla { flex-direction:column !important; align-items:stretch !important; justify-content:flex-start; gap:8px !important; }
.runtime-context__twin { flex-direction:row !important; align-items:center !important; justify-content:space-between; gap:8px !important; }
.runtime-context__carla > div, .runtime-context__twin > div { display:flex; min-width:0; flex-direction:column; gap:5px; }
.runtime-context__carla-actions { display:flex; gap:6px; }
.runtime-context__carla-actions :deep(.el-button) { flex:1; min-width:0; margin-left:0; }
@media (max-width:1180px) { .runtime-context { grid-template-columns:repeat(2,minmax(0,1fr)); } .runtime-context > div:nth-child(3) { border-left:0; border-top:1px solid #29394d; } .runtime-context > div:nth-child(4) { border-top:1px solid #29394d; } }
@media (max-width:620px) { .runtime-context { grid-template-columns:minmax(0,1fr); } .runtime-context > div + div, .runtime-context > div:nth-child(3), .runtime-context > div:nth-child(4) { border-left:0; border-top:1px solid #29394d; } }
</style>
