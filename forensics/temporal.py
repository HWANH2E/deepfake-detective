import math

from collections import defaultdict

import numpy as np


def calculate_iou(box_a, box_b):

    ax, ay, aw, ah = box_a
    bx, by, bw, bh = box_b

    x1 = max(ax, bx)
    y1 = max(ay, by)

    x2 = min(ax + aw, bx + bw)
    y2 = min(ay + ah, by + bh)

    intersection = (
        max(0, x2 - x1)
        * max(0, y2 - y1)
    )

    union = aw * ah + bw * bh - intersection

    if union <= 0:
        return 0.0

    return intersection / union


# ==========================================
# 얼굴 추적
# ==========================================

class FaceTracker:

    def __init__(self, iou_threshold=0.3):

        self.iou_threshold = iou_threshold
        self.next_id = 1
        self.previous = {}

    def update(self, boxes):

        candidates = []

        # 이전 얼굴과 현재 얼굴의 IoU 계산

        for track_id, previous_box in self.previous.items():

            for index, current_box in enumerate(boxes):

                iou = calculate_iou(
                    previous_box,
                    current_box
                )

                if iou >= self.iou_threshold:

                    candidates.append(
                        (iou, track_id, index)
                    )

        # IoU가 높은 후보부터 매칭

        candidates.sort(reverse=True)

        assigned_tracks = set()
        assigned_boxes = {}

        for _, track_id, index in candidates:

            if track_id in assigned_tracks:
                continue

            if index in assigned_boxes:
                continue

            assigned_tracks.add(track_id)

            assigned_boxes[index] = track_id

        # 새로운 얼굴에 추적 ID 부여

        current = {}

        for index, box in enumerate(boxes):

            if index not in assigned_boxes:

                assigned_boxes[index] = self.next_id

                self.next_id += 1

            track_id = assigned_boxes[index]

            current[track_id] = box

        self.previous = current

        return [
            assigned_boxes[index]
            for index in range(len(boxes))
        ]


# ==========================================
# 통계 분석
# ==========================================

def summarize_values(values):

    if not values:
        return None

    array = np.asarray(
        values,
        dtype=np.float64
    )

    return {
        "count": len(values),
        "mean": round(float(np.mean(array)), 4),
        "std": round(float(np.std(array)), 4),
        "min": round(float(np.min(array)), 4),
        "max": round(float(np.max(array)), 4),
    }


# ==========================================
# 시간적 특징 분석
# ==========================================

def analyze_temporal(frame_results):

    tracks = defaultdict(list)

    frame_differences = []

    for frame in frame_results:

        difference = frame.get(
            "frame_difference"
        )

        if difference is not None:

            frame_differences.append(
                difference
            )

        for face in frame["faces"]:

            tracks[face["track_id"]].append({
                "timestamp": frame["timestamp"],
                "fake_score": face["fake_score"],
                "brightness": face["brightness"],
                "center": face["center"],
            })

    track_results = []

    for track_id, observations in tracks.items():

        scores = [
            item["fake_score"]
            for item in observations
        ]

        score_changes = []
        brightness_changes = []
        movement_speeds = []

        for previous, current in zip(
            observations,
            observations[1:]
        ):

            delta_time = (
                current["timestamp"]
                - previous["timestamp"]
            )

            if delta_time <= 0:
                continue

            score_changes.append(
                abs(
                    current["fake_score"]
                    - previous["fake_score"]
                )
            )

            brightness_changes.append(
                abs(
                    current["brightness"]
                    - previous["brightness"]
                )
            )

            movement = math.dist(
                previous["center"],
                current["center"]
            )

            movement_speeds.append(
                movement / delta_time
            )

        track_results.append({
            "track_id": track_id,

            "observations": len(observations),

            "duration_seconds": round(
                observations[-1]["timestamp"]
                - observations[0]["timestamp"],
                4
            ),

            "fake_score_statistics": (
                summarize_values(scores)
            ),

            "score_change_statistics": (
                summarize_values(score_changes)
            ),

            "brightness_change_statistics": (
                summarize_values(brightness_changes)
            ),

            "movement_speed_statistics": (
                summarize_values(movement_speeds)
            ),

            "temporal_status": (
                "analyzed"
                if len(observations) >= 2
                else "insufficient_data"
            ),
        })

    valid_tracks = sum(
        len(items) >= 2
        for items in tracks.values()
    )

    return {
        "method": "IoU tracking and temporal statistics",

        "track_count": len(tracks),

        "analyzable_tracks": valid_tracks,

        "frame_difference_statistics": (
            summarize_values(frame_differences)
        ),

        "tracks": track_results,

        "status": (
            "analyzed"
            if valid_tracks > 0
            else "insufficient_data"
        ),
    }
