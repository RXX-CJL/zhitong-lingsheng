# Smooth Detection Overlay Demo Implementation Plan

**Goal:** Add a low-overhead CARLA demo page with a smooth browser-rendered vehicle overlay while keeping prediction visibly distinct from detection.

**Architecture:** FastAPI serves a cached raw-frame MJPEG stream and a read-only, frame-tagged tracking snapshot. A standalone HTML Canvas page renders confirmed detections and short-lived track extrapolations independently of the existing annotated stream.

**Tech Stack:** Python 3.12, FastAPI StreamingResponse, OpenCV JPEG encoding, vanilla HTML/CSS/JavaScript Canvas.

---

### Task 1: Frame-tagged detector snapshots

**Files:**
- Modify: `E:\output\1\api\realtime_detector.py`

- [x] Record the frame count associated with the frame passed to `_process_frame_async`.
- [x] On inference completion, publish the result frame ID and wall-clock completion time beside `last_detection_result` under `self.lock`.
- [x] Add a thread-safe method returning a small overlay snapshot with source, source dimensions, detection frame ID, age, measured detection FPS, and tracks containing ID, class, bbox, confidence, and px/sec velocity from recent track history.
- [x] Add a lock-protected raw JPEG cache keyed by `frame_count`; resize only the cached demo image to a bounded display width and encode once per source frame.
- [x] Keep a short raw JPEG encode-rate window so the demo can show the delivered raw-frame FPS.

### Task 2: Read-only demo endpoints

**Files:**
- Modify: `E:\output\1\api\routers\realtime.py`

- [x] Add `GET /api/realtime/demo` returning the standalone HTML page.
- [x] Add `GET /api/realtime/demo/overlay` returning the detector snapshot as JSON.
- [x] Add `GET /api/realtime/demo/raw` streaming only a newly cached raw JPEG when the source frame ID changes; offload snapshot/JPEG work from the async event loop.
- [x] Start the old annotated-render thread only when a client asks for the existing annotated stream; detector startup alone must not pay that cost.
- [x] Keep `/stream`, `/status`, detection, tracking, and event endpoints unchanged.

### Task 3: Browser-rendered overlay

**Files:**
- Create: `E:\output\1\api\templates\smooth_demo.html`

- [x] Layer a transparent Canvas over the raw MJPEG image and size coordinates from the snapshot's source width/height.
- [x] Poll overlay JSON at about 15 Hz; source-frame tracking updates remain independent from detector cadence.
- [x] Draw refreshed detections as solid green boxes and LK optical-flow tracks as dashed cyan boxes labeled “跟踪”.
- [x] Keep display-only tracks for up to 1.8s through short detection gaps, then hide stale boxes.
- [x] Display source, DET FPS, latest detection frame, age, and raw frame ID without showing predicted boxes as violations.

### Task 4: Delivery record

**Files:**
- Modify: `E:\output\1\docs\HANDOFF.md`
- Modify: `E:\output\1\docs\tasks\SMOOTH_BOX_DEMO_DESIGN_2026-11-28.md`

- [x] Record code paths and the live baseline evidence; clearly distinguish static inspection from unperformed runtime validation.
- [x] Review the diff for accidental changes to detector settings, event rules, or existing routes.

---

## Integrated Follow-up: Admin, QR Entry, and Frame-rate Tracking

### Task 5: Per-source-frame display tracker

- [x] Add LK optical-flow updates for each captured frame, seeded and corrected by YOLO tracked boxes.
- [x] Keep visual-only boxes briefly across detector misses; exclude them from rule/event/traffic inputs.
- [x] Add focused synthetic-motion checks for displacement and miss expiry.

### Task 6: Make the admin the primary entry

- [x] Replace the admin center video with the shared cached raw stream and browser Canvas overlay.
- [x] Keep existing source selection, start/stop, vehicle/event panels, and traffic metrics in LiveMonitor.
- [x] Redirect the admin QR and the old `/demo` screen entry to the same real-time perception window.
- [x] Verify the management page and QR phone window against a 4K real-road clip; inspect box rendering at desktop and 390px widths.
- [x] Trace CARLA's stationary vehicles to the static world state and confirm Traffic Manager can move spawned actors.
- [ ] Place generated CARLA traffic inside the current camera view and complete visual box-continuity acceptance on that scene.

### Final verification snapshot (2026-11-28)

- `api/tests/test_demo_visual_tracker.py`: 2 passed; Python compilation, Vite production build (2263 modules), and `git diff --check` passed.
- Headless Chromium showed the admin overlay over the moving 4K road clip, loaded the QR image pointing to `/api/realtime/demo?entry=qr`, and rendered aligned video/Canvas content at a 390px phone viewport. The admin page retains source selection, start/stop, and business panels.
- Sampled performance on this computer: admin about 4.1 raw FPS / 1.9 YOLO FPS; phone view about 5.7 raw FPS / 2.3 YOLO FPS. UHD input remains compute-heavy.
- CARLA actor motion was verified after generating traffic, but spawned vehicles were mostly outside the current camera view. CARLA visual continuity remains open until visible moving traffic is staged.
