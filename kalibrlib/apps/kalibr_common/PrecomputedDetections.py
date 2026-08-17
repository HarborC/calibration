from __future__ import annotations

from pathlib import Path

import aslam_cv as acv
import numpy as np


_MODEL_SLOT_TO_GRID_OFFSET = ((0, 1), (0, 0), (1, 0), (1, 1))


def _timestamp_to_time(timestamp_ns: int):
    return acv.Time(int(timestamp_ns) // 1_000_000_000, int(timestamp_ns) % 1_000_000_000)


def _kalibr_corner_index(model_index: int) -> int:
    tag_index, slot = divmod(model_index, 4)
    tag_row, tag_col = divmod(tag_index, 6)
    row_offset, col_offset = _MODEL_SLOT_TO_GRID_OFFSET[slot]
    return (tag_row * 2 + row_offset) * 12 + tag_col * 2 + col_offset


def load_aprilgrid_observations(
    cache_path: str | Path,
    *,
    camera_id: str,
    target: object,
    confidence_threshold: float,
    minimum_corners: int,
):
    arrays_path = Path(cache_path).resolve() / "observations.npz"
    with np.load(arrays_path, allow_pickle=False) as arrays:
        camera_ids = np.asarray(arrays["camera_id"], dtype=np.str_)
        timestamps = np.asarray(arrays["timestamp_ns"], dtype=np.int64)
        points = np.asarray(arrays["xy_px"], dtype=np.float32)
        confidence = np.asarray(arrays["confidence"], dtype=np.float32)
        heights = np.asarray(arrays["image_height"], dtype=np.int32)
        widths = np.asarray(arrays["image_width"], dtype=np.int32)

    if points.ndim != 3 or points.shape[1:] != (144, 2) or confidence.shape != points.shape[:2]:
        raise ValueError("NN detection cache must contain 144 AprilGrid corners per observation")
    observations = []
    for index in np.flatnonzero(camera_ids == str(camera_id)):
        valid = np.isfinite(points[index]).all(axis=1) & (confidence[index] >= float(confidence_threshold))
        if int(np.count_nonzero(valid)) < int(minimum_corners):
            continue
        observation = acv.GridCalibrationTargetObservation(target)
        observation.setTime(_timestamp_to_time(int(timestamps[index])))
        observation.setImage(np.zeros((int(heights[index]), int(widths[index])), dtype=np.uint8))
        for model_index in np.flatnonzero(valid):
            observation.updateImagePoint(
                _kalibr_corner_index(int(model_index)),
                np.asarray(points[index, model_index], dtype=np.float64),
            )
        observations.append(observation)
    if not observations:
        raise RuntimeError(f"No valid NN observations for camera {camera_id} in {arrays_path}")
    return observations
