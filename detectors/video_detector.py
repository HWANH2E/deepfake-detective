import math
import time

import cv2
import numpy as np

from PIL import Image

from core.video_loader import VideoLoader

from detectors.face_detector import FaceDetector
from detectors.face_deepfake_detector import (
    FaceDeepfakeDetector
)

from forensics.file_hash import (
    calculate_hashes,
    verify_integrity
)

from forensics.temporal import (
    FaceTracker,
    analyze_temporal,
    summarize_values
)


class VideoDetector:

    def __init__(self):

        self.face_detector = FaceDetector()

        self.deepfake_detector = None
        self.image_detector = None

    # ==========================================
    # 모델 초기화
    # ==========================================

    def load_face_model(self):

        if self.deepfake_detector is None:

            self.deepfake_detector = (
                FaceDeepfakeDetector()
            )

    def load_image_model(self):

        if self.image_detector is None:

            from detectors.image_detector import (
                ImageDetector
            )

            self.image_detector = ImageDetector()

    # ==========================================
    # 모델 점수 검증
    # ==========================================

    @staticmethod
    def validate_score(value):

        score = float(value)

        if not math.isfinite(score):
            raise ValueError(
                "유효하지 않은 AI 탐지 점수입니다."
            )

        if not 0 <= score <= 100:
            raise ValueError(
                "AI 탐지 점수 범위 오류"
            )

        return score

    # ==========================================
    # 개별 프레임 분석
    # ==========================================

    def analyze_frame(
        self,
        item,
        tracker,
        analyze_full_frame=True,
    ):

        frame = item["image"]

        frame_height, frame_width = frame.shape[:2]

        timestamp = item["timestamp"]

        boxes = self.face_detector.detect(frame)

        track_ids = tracker.update(boxes)

        face_results = []

        # 얼굴 합성 탐지

        if boxes:

            self.load_face_model()

        for box, track_id in zip(
            boxes,
            track_ids
        ):

            face_image = (
                self.face_detector.crop_face(
                    frame,
                    box
                )
            )

            result = (
                self.deepfake_detector.predict(
                    face_image
                )
            )

            fake_score = self.validate_score(
                result["fake_score"]
            )

            x, y, width, height = box

            brightness = float(
                np.asarray(
                    face_image.convert("L")
                ).mean()
            )

            center = [
                (x + width / 2) / frame_width,
                (y + height / 2) / frame_height,
            ]

            face_results.append({
                "track_id": track_id,

                "bounding_box": list(box),

                "fake_score": fake_score,

                "real_score": result[
                    "real_score"
                ],

                "brightness": round(
                    brightness, 4
                ),

                "center": center,
            })

        # 전체 프레임 AI 이미지 분석

        full_frame_score = None

        if analyze_full_frame:

            self.load_image_model()

            rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            image = Image.fromarray(rgb)

            image_result = (
                self.image_detector.predict(
                    image
                )
            )

            full_frame_score = (
                self.validate_score(
                    image_result["ai_score"]
                )
            )

        # 프레임 내 가장 높은 얼굴 합성 점수

        face_scores = [
            face["fake_score"]
            for face in face_results
        ]

        return {
            "frame_index": item["frame_index"],
            "timestamp": timestamp,

            "width": frame_width,
            "height": frame_height,

            "face_count": len(face_results),

            "max_face_fake_score": (
                max(face_scores)
                if face_scores
                else None
            ),

            "mean_face_fake_score": (
                round(
                    float(np.mean(face_scores)),
                    4
                )
                if face_scores
                else None
            ),

            "full_frame_ai_score": full_frame_score,

            "faces": face_results,
        }

    # ==========================================
    # 프레임별 탐지 결과 요약
    # ==========================================

    @staticmethod
    def summarize_scores(
        records,
        score_key,
        coverage,
    ):

        observations = [
            (record["timestamp"], record[score_key])

            for record in records

            if record[score_key] is not None
        ]

        scores = [
            score
            for _, score in observations
        ]

        high_timestamps = [
            timestamp
            for timestamp, score in observations
            if score >= 80
        ]

        observation_ratio = (
            len(scores) / len(records)
            if records
            else 0.0
        )

        # 임시 판정 기준

        if not scores:

            verdict = "판별 보류"

        elif len(high_timestamps) >= 2:

            verdict = "높은 의심 점수 반복 관찰"

        elif (
            len(scores) < 3
            or observation_ratio < 0.5
            or coverage["full_range_scanned"] is not True
        ):

            verdict = "판별 보류"

        elif max(scores) >= 20:

            verdict = "판별 보류"

        else:

            verdict = "AI 생성 의심 낮음"

        return {
            "statistics": summarize_values(scores),

            "observations": len(scores),

            "observation_ratio": round(
                observation_ratio * 100,
                2
            ),

            "high_score_count": len(
                high_timestamps
            ),

            "high_score_timestamps": (
                high_timestamps
            ),

            "verdict": verdict,
        }

    # ==========================================
    # 동영상 전체 분석
    # ==========================================

    def analyze(
        self,
        file_path: str,
        sample_fps=2.0,
        max_frames=60,
        max_seconds=120.0,
        analyze_full_frame=True,
    ):

        start_time = time.perf_counter()

        # 원본 동영상 해시 계산

        print(
            "[INFO] 원본 동영상 해시 계산 중..."
        )

        original_hashes = calculate_hashes(
            file_path
        )

        tracker = FaceTracker()

        frame_results = []

        previous_gray = None

        # 동영상 프레임 추출

        with VideoLoader(
            file_path,
            sample_fps=sample_fps,
            max_frames=max_frames,
            max_seconds=max_seconds,
        ) as loader:

            video_info = dict(loader.info)

            print(
                f"[INFO] 동영상 FPS: "
                f"{video_info['fps']}"
            )

            print(
                f"[INFO] 프레임 추출 간격: "
                f"{video_info['sample_step']}"
            )

            for item in loader.frames():

                frame = item["image"]

                print(
                    f"[INFO] Frame "
                    f"{item['frame_index']} | "
                    f"{item['timestamp']:.2f}초"
                )

                result = self.analyze_frame(
                    item,
                    tracker,
                    analyze_full_frame,
                )

                # 시간적 프레임 변화 분석

                grayscale = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2GRAY
                )

                grayscale = cv2.resize(
                    grayscale,
                    (64, 64),
                    interpolation=cv2.INTER_AREA
                )

                if previous_gray is not None:

                    difference = cv2.absdiff(
                        previous_gray,
                        grayscale
                    )

                    result["frame_difference"] = (
                        round(
                            float(
                                difference.mean()
                            ),
                            4
                        )
                    )

                else:

                    result["frame_difference"] = None

                previous_gray = grayscale

                frame_results.append(result)

            coverage = loader.coverage()

        if not frame_results:

            raise RuntimeError(
                "분석 가능한 프레임이 없습니다."
            )

        # 얼굴 합성 분석 결과 요약

        face_summary = self.summarize_scores(
            frame_results,
            "max_face_fake_score",
            coverage,
        )

        # 전체 프레임 분석 결과 요약

        if analyze_full_frame:

            frame_summary = self.summarize_scores(
                frame_results,
                "full_frame_ai_score",
                coverage,
            )

        else:

            frame_summary = {
                "status": "skipped",
                "verdict": "판별 보류",
            }

        # 시간적 특징 분석

        temporal_result = analyze_temporal(
            frame_results
        )

        # 원본 동영상 무결성 재검증

        integrity_verified = verify_integrity(
            file_path,
            original_hashes["sha256"]
        )

        if not integrity_verified:

            raise RuntimeError(
                "분석 전후 파일 해시가 일치하지 않습니다."
            )

        # 종합 판정

        verdicts = [
            face_summary["verdict"],
            frame_summary["verdict"],
        ]

        if "높은 의심 점수 반복 관찰" in verdicts:

            final_verdict = (
                "AI 생성 또는 얼굴 합성 의심 높음"
            )

        elif all(
            verdict == "AI 생성 의심 낮음"
            for verdict in verdicts
        ):

            final_verdict = "AI 생성 의심 낮음"

        else:

            final_verdict = "판별 보류"

        elapsed = (
            time.perf_counter()
            - start_time
        )

        return {
            "content_type": "video",

            "video_info": video_info,

            "sampling": coverage,

            "models": {
                "face_model": (
                    self.deepfake_detector.MODEL_NAME
                    if self.deepfake_detector
                    else None
                ),

                "frame_model": (
                    self.image_detector.MODEL_NAME
                    if analyze_full_frame
                    and self.image_detector
                    else None
                ),
            },

            "face_detection": face_summary,

            "full_frame_detection": frame_summary,

            "temporal_analysis": temporal_result,

            "file_hash": original_hashes,

            "integrity_verified": integrity_verified,

            "verdict": final_verdict,

            "processing_time_seconds": round(
                elapsed, 3
            ),

            "frames": frame_results,

            "limitations": [
                "탐지 점수는 보정된 확률이 아닙니다.",
                "샘플링된 프레임만 분석합니다.",
                "시간적 특징은 보조 분석 자료입니다.",
                "판정 기준은 개발용 임시 기준입니다.",
            ],
        }
