from PIL import Image

from forensics.file_hash import (
    calculate_hashes,
    verify_integrity
)

from forensics.metadata import analyze_metadata
from forensics.frequency import analyze_frequency
from forensics.provenance import analyze_provenance

class ForensicEngine:

    @staticmethod
    def safe_analyze(function, *args) -> dict:

        try:
            return function(*args)

        except Exception as error:

            return {
                "status": "error",
                "error": str(error)
            }

    def analyze(
        self,
        file_path: str,
        image: Image.Image,
        original_hashes: dict | None = None
    ) -> dict:

        # 최초 해시 정보
        if original_hashes is None:

            original_hashes = calculate_hashes(
                file_path
            )

        # 메타데이터 분석
        metadata_result = self.safe_analyze(
            analyze_metadata,
            file_path
        )

        # 주파수 분석
        frequency_result = self.safe_analyze(
            analyze_frequency,
            image
        )

        # C2PA 출처 검증
        provenance_result = self.safe_analyze(
            analyze_provenance,
            file_path
        )

        # 원본 파일 해시 재검증
        integrity_verified = verify_integrity(
            file_path,
            original_hashes["sha256"]
        )

        # 최종 분석 결과 반환

        return {
            "file_hash": original_hashes,
            "metadata": metadata_result,
            "frequency": frequency_result,
            "provenance": provenance_result,
            "integrity_verified": integrity_verified
        }
            