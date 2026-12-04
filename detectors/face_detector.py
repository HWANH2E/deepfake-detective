from pathlib import Path

import cv2
from PIL import Image


class FaceDetector:

    def __init__(self, max_faces=5):

        if max_faces < 1:
            raise ValueError(
                "max_faces는 1 이상이어야 합니다."
            )

        cascade_path = (
            Path(cv2.data.haarcascades)
            / "haarcascade_frontalface_default.xml"
        )

        self.cascade = cv2.CascadeClassifier(
            str(cascade_path)
        )

        if self.cascade.empty():

            raise RuntimeError(
                "얼굴 탐지 모델 로딩 실패"
            )

        self.max_faces = max_faces

    def detect(self, frame):

        grayscale = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        grayscale = cv2.equalizeHist(
            grayscale
        )

        boxes = self.cascade.detectMultiScale(
            grayscale,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(64, 64)
        )

        boxes = sorted(
            boxes,
            key=lambda box: box[2] * box[3],
            reverse=True
        )

        return [
            tuple(map(int, box))
            for box in boxes[:self.max_faces]
        ]

    @staticmethod
    def crop_face(
        frame,
        box,
        padding=0.20
    ):

        x, y, width, height = box

        frame_height, frame_width = frame.shape[:2]

        pad_x = int(width * padding)
        pad_y = int(height * padding)

        x1 = max(0, x - pad_x)
        y1 = max(0, y - pad_y)

        x2 = min(
            frame_width,
            x + width + pad_x
        )

        y2 = min(
            frame_height,
            y + height + pad_y
        )

        cropped = frame[y1:y2, x1:x2]

        if cropped.size == 0:
            raise ValueError(
                "얼굴 영역 추출 실패"
            )

        rgb = cv2.cvtColor(
            cropped,
            cv2.COLOR_BGR2RGB
        )

        return Image.fromarray(rgb)
