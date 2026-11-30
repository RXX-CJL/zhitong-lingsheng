# -*- coding: utf-8 -*-
"""SinD 真实路口孪生接口。"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from sind_data import LICENSE_NOTE, list_recordings, load_window

router = APIRouter(prefix="/api/twin/sind", tags=["sind-twin"])


@router.get("/recordings")
def get_recordings():
    """可用的 SinD 记录列表。

    数据目录不存在时返回 503，并在 detail 里给出可操作的路径/环境变量说明，
    不静默返回空列表。
    """
    try:
        recordings = list_recordings()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    return {"success": True, "recordings": recordings,
            "license_note": LICENSE_NOTE}


@router.get("/tracks")
def get_tracks(recording: str = Query(..., description="记录 key，如 tj_8_2_1"),
               start_s: float = Query(0, ge=0, description="窗口起点（秒）"),
               duration_s: float = Query(60, ge=1, le=300,
                                        description="窗口长度（秒）"),
               fps: int = Query(5, ge=1, le=10,
                                description="回放帧率（数据集原始 10Hz）")):
    """一个时间窗的轨迹、信号、地图、统计与建议。"""
    try:
        data = load_window(recording, start_s=start_s,
                           duration_s=duration_s, fps=fps)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"success": True, **data}
