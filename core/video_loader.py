import math

from pathlib import Path

import cv2


SUPPORTED_EXTENSIONS = {
    ".mp4",
    ".avi",
    ".mov",
    ".mkv",
    ".webm",
    ".m4v",
}


class VideoLoader:

    def __init__(
        self,
        file_path: str,
        sample_fps: float = 2.0,
        max_frames: int = 60,
        max_seconds: float = 120.0,
    ):

        self.path = Path(file_path).resolve()

        if not self.path.is_file():
            raise FileNotFoundError(
                f"동영상을 찾을 수 없습니다: {self.path}"
            )

        if self.path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise ValueError(
                "지원하지 않는 동영상 형식입니다."
            )

        if not 0 < sample_fps <= 30:
            raise ValueError("sample_fps는 0 초과 30 이하여야 합니다.")

        if not 1 <= max_frames <= 600:
            raise ValueError("max_frames는 1~600이어야 합니다.")

        if not 0 < max_seconds <= 600:
            raise ValueError("max_seconds는 0 초과 600 이하여야 합니다.")

        self.sample_fps = sample_fps
        self.max_frames = max_frames
        self.max_seconds = max_seconds

        self.capture = None
        self.info = {}

        self.scanned_frames = 0
        self.sampled_frames = 0
        self.read_stopped = False

    def __enter__(self):

        self.capture = cv2.VideoCapture(
            str(self.path)
        )

        try:

            if not self.capture.isOpened():
                raise RuntimeError(
                    "동영상을 열 수 없습니다."
                )

            fps = float(
                self.capture.get(cv2.CAP_PROP_FPS)
            )

            if not math.isfinite(fps) or fps <= 0:
                raise ValueError(
                    "유효한 FPS 정보를 읽을 수 없습니다."
                )

            raw_count = self.capture.get(
                cv2.CAP_PROP_FRAME_COUNT
            )

            frame_count = (
                int(raw_count)
                if math.isfinite(raw_count) and raw_count > 0
                else 0
            )

            width = int(
                self.capture.get(
                    cv2.CAP_PROP_FRAME_WIDTH
                )
            )

            height = int(
                self.capture.get(
                    cv2.CAP_PROP_FRAME_HEIGHT
                )
            )

            scan_limit = max(
                1,
                math.ceil(fps * self.max_seconds)
            )

            if frame_count > 0:
                scan_limit = min(
                    scan_limit,
                    frame_count
                )

            step = max(
                1,
                math.ceil(fps / self.sample_fps),
                math.ceil(scan_limit / self.max_frames)
            )

            self.info = {
                "file_name": self.path.name,
                "fps": round(fps, 4),
                "frame_count": frame_count or None,
                "width": width,
                "height": height,
                "duration_seconds": (
                    round(frame_count / fps, 3)
                    if frame_count
                    else None
                ),
                "scan_limit": scan_limit,
                "sample_step": step,
                "max_frames": self.max_frames,
                "max_seconds": self.max_seconds,
                "timestamp_method": "frame_index / fps",
            }

            self.fps = fps

            return self

        except Exception:

            self.capture.release()
            self.capture = None

            raise

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback
    ):

        if self.capture is not None:

            self.capture.release()
            self.capture = None

    def frames(self):

        if self.capture is None:
            raise RuntimeError(
                "VideoLoader를 먼저 열어야 합니다."
            )

        step = self.info["sample_step"]

        for frame_index in range(
            self.info["scan_limit"]
        ):

            success = self.capture.grab()

            if not success:

                self.read_stopped = True
                break

            self.scanned_frames += 1

            if frame_index % step != 0:
                continue

            success, frame = self.capture.retrieve()

            if not success or frame is None:

                self.read_stopped = True
                break

            self.sampled_frames += 1

            yield {
                "frame_index": frame_index,
                "timestamp": round(
                    frame_index / self.fps,
                    4
                ),
                "image": frame,
            }

    def coverage(self):

        count = self.info["frame_count"]

        return {
            "scanned_frames": self.scanned_frames,
            "sampled_frames": self.sampled_frames,

            "scanned_seconds": round(
                self.scanned_frames / self.fps,
                3
            ),

            "sampled_frame_ratio": (
                round(
                    self.sampled_frames / count * 100,
                    4
                )
                if count
                else None
            ),

            "full_range_scanned": (
                self.scanned_frames >= count
                and not self.read_stopped
                if count
                else None
            ),

            "read_stopped_early": self.read_stopped,
        }
