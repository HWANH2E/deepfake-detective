
import tempfile
import unittest

from pathlib import Path

import cv2
import numpy as np

from core.video_loader import VideoLoader

from detectors.face_detector import FaceDetector

from forensics.temporal import (
    FaceTracker,
    calculate_iou,
    analyze_temporal,
    summarize_values,
)


class TestVideo(unittest.TestCase):

    # ==========================================
    # IoU 계산 테스트
    # ==========================================

    def test_iou_same_box(self):

        box = (10, 10, 100, 100)

        self.assertAlmostEqual(
            calculate_iou(box, box),
            1.0
        )

    def test_iou_no_overlap(self):

        box_a = (0, 0, 100, 100)

        box_b = (200, 200, 100, 100)

        self.assertEqual(
            calculate_iou(box_a, box_b),
            0.0
        )

    # ==========================================
    # 얼굴 추적 테스트
    # ==========================================

    def test_face_tracking(self):

        tracker = FaceTracker()

        first = tracker.update([
            (10, 10, 100, 100)
        ])

        second = tracker.update([
            (15, 15, 100, 100)
        ])

        self.assertEqual(first, second)

    def test_new_face_tracking(self):

        tracker = FaceTracker()

        first = tracker.update([
            (10, 10, 100, 100)
        ])

        second = tracker.update([
            (300, 300, 100, 100)
        ])

        self.assertNotEqual(first, second)

    def test_no_duplicate_track_ids(self):

        tracker = FaceTracker()

        tracker.update([
            (10, 10, 100, 100)
        ])

        result = tracker.update([
            (12, 12, 100, 100),
            (15, 15, 100, 100),
        ])

        self.assertEqual(
            len(result),
            len(set(result))
        )

    # ==========================================
    # 얼굴 영역 추출 테스트
    # ==========================================

    def test_face_crop(self):

        frame = np.zeros(
            (200, 200, 3),
            dtype=np.uint8
        )

        image = FaceDetector.crop_face(
            frame,
            (50, 50, 100, 100),
            padding=0.2
        )

        self.assertEqual(
            image.size,
            (140, 140)
        )

        self.assertEqual(
            image.mode,
            "RGB"
        )

    # ==========================================
    # 프레임 추출 테스트
    # ==========================================

    def test_video_sampling(self):

        with tempfile.TemporaryDirectory() as directory:

            video_path = (
                Path(directory) / "test.avi"
            )

            writer = cv2.VideoWriter(
                str(video_path),
                cv2.VideoWriter_fourcc(*"MJPG"),
                10.0,
                (64, 64)
            )

            if not writer.isOpened():

                writer.release()

                self.skipTest(
                    "MJPG 코덱을 사용할 수 없습니다."
                )

            try:

                for index in range(20):

                    frame = np.full(
                        (64, 64, 3),
                        index * 10,
                        dtype=np.uint8
                    )

                    writer.write(frame)

            finally:

                writer.release()

            with VideoLoader(
                str(video_path),
                sample_fps=2.0,
                max_frames=10
            ) as loader:

                frames = list(loader.frames())

                coverage = loader.coverage()

                self.assertEqual(
                    len(frames),
                    4
                )

                self.assertEqual(
                    [
                        item["frame_index"]
                        for item in frames
                    ],
                    [0, 5, 10, 15]
                )

                self.assertEqual(
                    coverage["scanned_frames"],
                    20
                )

                self.assertTrue(
                    coverage["full_range_scanned"]
                )

    # ==========================================
    # 시간적 특징 분석 테스트
    # ==========================================

    def test_temporal_analysis(self):

        frames = [
            {
                "timestamp": 0.0,
                "frame_difference": None,
                "faces": [
                    {
                        "track_id": 1,
                        "fake_score": 40.0,
                        "brightness": 100.0,
                        "center": [0.5, 0.5],
                    }
                ],
            },

            {
                "timestamp": 0.5,
                "frame_difference": 5.0,
                "faces": [
                    {
                        "track_id": 1,
                        "fake_score": 80.0,
                        "brightness": 110.0,
                        "center": [0.6, 0.5],
                    }
                ],
            },
        ]

        result = analyze_temporal(frames)

        self.assertEqual(
            result["track_count"],
            1
        )

        self.assertEqual(
            result["analyzable_tracks"],
            1
        )

        self.assertEqual(
            result["status"],
            "analyzed"
        )

        track = result["tracks"][0]

        self.assertAlmostEqual(
            track["fake_score_statistics"]["mean"],
            60.0
        )

        self.assertAlmostEqual(
            track["score_change_statistics"]["mean"],
            40.0
        )

        self.assertAlmostEqual(
            track["movement_speed_statistics"]["mean"],
            0.2
        )

    def test_empty_statistics(self):

        self.assertIsNone(
            summarize_values([])
        )

    def test_no_faces(self):

        result = analyze_temporal([
            {
                "timestamp": 0.0,
                "frame_difference": None,
                "faces": [],
            }
        ])

        self.assertEqual(
            result["status"],
            "insufficient_data"
        )


if __name__ == "__main__":
    unittest.main()
