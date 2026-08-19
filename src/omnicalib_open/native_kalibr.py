from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from .cache import normalize_detector_name, read_cache
from .models import RigSpec
from .rig import require_kalibr_models


def default_kalibr_root() -> Path:
    return Path(__file__).resolve().parents[2] / "kalibrlib"


def resolve_kalibr_root(path: str | Path | None = None) -> Path:
    root = Path(path).resolve() if path is not None else default_kalibr_root().resolve()
    applications = root / "apps"
    runtime = root / "install" / "lib"
    executable = applications / "kalibr_calibrate_cameras"
    if not applications.is_dir() or not executable.is_file():
        raise FileNotFoundError(f"kalibrlib applications are unavailable: {root}")
    if not runtime.is_dir():
        raise FileNotFoundError(
            f"kalibrlib is not built: expected runtime libraries in {runtime}; run {root / 'build.sh'}"
        )
    return root


def _prepend_path(value: str, current: str | None) -> str:
    return value if not current else f"{value}{os.pathsep}{current}"


def kalibrlib_environment(root: str | Path | None = None) -> tuple[Path, dict[str, str]]:
    resolved_root = resolve_kalibr_root(root)
    runtime = resolved_root / "install" / "lib"
    source_root = Path(__file__).resolve().parents[1]
    environment = os.environ.copy()
    environment["PYTHONPATH"] = _prepend_path(
        str(resolved_root / "apps"),
        _prepend_path(str(runtime), _prepend_path(str(source_root), environment.get("PYTHONPATH"))),
    )
    environment["LD_LIBRARY_PATH"] = _prepend_path(
        str(runtime),
        _prepend_path(str(Path(sys.prefix) / "lib"), environment.get("LD_LIBRARY_PATH")),
    )
    environment.setdefault("MPLBACKEND", "Agg")
    environment.setdefault("KALIBR_NO_REPORT", "1")
    return resolved_root, environment


def _copy_bag_to_output(source: Path, output: Path, *, overwrite: bool) -> Path:
    destination = output / "calibration.bag"
    if destination.exists():
        if not overwrite:
            raise FileExistsError(f"native Kalibr input bag exists: {destination}")
        destination.unlink()
    shutil.copy2(source, destination)
    return destination


def run_native_kalibr(
    *,
    detector: str,
    clean_bag: str | Path,
    selected_cache: str | Path | None,
    rig: RigSpec,
    target_path: str | Path,
    output_dir: str | Path,
    kalibr_root: str | Path | None = None,
    overwrite: bool = False,
) -> None:
    detector_name = normalize_detector_name(detector)
    models = require_kalibr_models(rig)
    if detector_name == "nn" and selected_cache is None:
        raise ValueError("NN-Detector calibration requires the selected detection cache")

    root, environment = kalibrlib_environment(kalibr_root)
    output = Path(output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)
    bag = _copy_bag_to_output(Path(clean_bag).resolve(), output, overwrite=overwrite)
    command = [
        sys.executable,
        str(root / "apps" / "kalibr_calibrate_cameras"),
        "--bag",
        str(bag),
        "--topics",
        *[camera.topic for camera in rig.cameras],
        "--models",
        *models,
        "--target",
        str(Path(target_path).resolve()),
        "--camera-ids",
        *rig.camera_ids,
        "--dont-show-report",
    ]
    if detector_name == "nn":
        manifest, _ = read_cache(selected_cache, expected_detector="nn")
        command.extend(
            [
                "--precomputed-detections",
                str(Path(selected_cache).resolve()),
                "--nn-conf-thr",
                str(float(manifest["confidence_threshold"])),
            ]
        )
    subprocess.run(command, cwd=output, env=environment, check=True)


def run_native_acv_extractor(
    *,
    bag_path: str | Path,
    rig_path: str | Path,
    target_path: str | Path,
    output_path: str | Path,
    report_path: str | Path,
    kalibr_root: str | Path | None = None,
    num_processes: int = 0,
) -> None:
    _, environment = kalibrlib_environment(kalibr_root)
    command = [
        sys.executable,
        "-m",
        "omnicalib_open.native_acv_extract",
        "--bag",
        str(Path(bag_path).resolve()),
        "--rig",
        str(Path(rig_path).resolve()),
        "--target",
        str(Path(target_path).resolve()),
        "--output",
        str(Path(output_path).resolve()),
        "--report",
        str(Path(report_path).resolve()),
        "--num-processes",
        str(max(0, int(num_processes))),
    ]
    subprocess.run(command, env=environment, check=True)
