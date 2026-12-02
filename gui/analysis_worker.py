import io
import time
import traceback

from pathlib import Path
from datetime import datetime

from PySide6.QtCore import QThread, Signal

from core.image_loader import load_image
from forensics.file_hash import calculate_hashes
from forensics.forensic_engine import ForensicEngine


class AnalysisWorker(QThread):

    progress = Signal(str)
    result_ready = Signal(object, object)
    error_occurred = Signal(str)

    def __init__(self, file_path: str, parent=None):

        super().__init__(parent)

        self.file_path = file_path

    def run(self):

        try:

            start_time = time.perf_counter()

            self.progress.emit(
                "원본 파일 해시 계산 중..."
            )

            original_hashes = calculate_hashes(
                self.file_path
            )

            self.progress.emit(
                "이미지 불러오는 중..."
            )

            image = load_image(self.file_path)

            self.progress.emit(
                "AI 탐지 모델 로딩 중..."
            )

            from detectors.image_detector import (
                ImageDetector
            )

            detector = ImageDetector()

            self.progress.emit(
                "AI 이미지 분석 중..."
            )

            ai_result = detector.predict(image)

            self.progress.emit(
                "디지털 포렌식 분석 중..."
            )

            engine = ForensicEngine()

            forensic_result = engine.analyze(
                self.file_path,
                image,
                original_hashes
            )

            if not forensic_result["integrity_verified"]:

                raise RuntimeError(
                    "분석 전후 파일 해시가 일치하지 않습니다."
                )

            # GUI 미리보기용 이미지
            preview = image.copy()

            preview.thumbnail((640, 480))

            buffer = io.BytesIO()

            preview.save(buffer, format="PNG")

            elapsed = time.perf_counter() - start_time

            result = {
                "created_at": datetime.now()
                .astimezone().isoformat(
                    timespec="seconds"
                ),

                "file_name": Path(self.file_path).name,

                "width": image.width,
                "height": image.height,

                "ai": ai_result,

                "forensics": forensic_result,

                "elapsed": round(elapsed, 3)
            }

            self.progress.emit("분석 완료")

            self.result_ready.emit(
                result,
                buffer.getvalue()
            )

        except Exception as error:

            traceback.print_exc()

            self.error_occurred.emit(str(error))
