import argparse
import json
import sys
import time
import traceback

from core.image_loader import load_image
from forensics.file_hash import calculate_hashes
from forensics.forensic_engine import ForensicEngine


def print_section(title: str, data: dict):

    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    print(json.dumps(
        data,
        indent=4,
        ensure_ascii=False,
        default=str
    ))


def main():

    parser = argparse.ArgumentParser(
        description="Deepfake Detective v0.2"
    )

    parser.add_argument(
        "image",
        help="분석할 이미지 파일 경로"
    )

    parser.add_argument(
        "--forensics-only",
        action="store_true",
        help="AI 모델 없이 디지털 포렌식만 실행"
    )

    args = parser.parse_args()

    print("=" * 60)
    print("DEEPFAKE DETECTIVE v0.2")
    print("AI Detection & Digital Forensics")
    print("=" * 60)

    try:

        start_time = time.perf_counter()

        # 원본 파일 해시 계산
        print("[INFO] 원본 파일 해시 계산 중...")

        original_hashes = calculate_hashes(
            args.image
        )

        # 이미지 파일 불러오기
        image = load_image(args.image)

        print(f"[INFO] 이미지: {args.image}")

        print(
            f"[INFO] 해상도: "
            f"{image.width} x {image.height}"
        )

        # AI 이미지 탐지
        ai_result = None

        if not args.forensics_only:

            from detectors.image_detector import (
                ImageDetector
            )

            detector = ImageDetector()

            ai_result = detector.predict(image)

        # 디지털 포렌식 분석
        print("[INFO] 디지털 포렌식 분석 중...")

        forensic_engine = ForensicEngine()

        forensic_result = forensic_engine.analyze(
            args.image,
            image,
            original_hashes
        )

        elapsed = time.perf_counter() - start_time

        # 파일 변경 시 분석 결과 사용 중단
        if not forensic_result["integrity_verified"]:

            print(
                "[ERROR] 분석 전후 파일 해시가 일치하지 않습니다.",
                file=sys.stderr
            )

            print(
                "[ERROR] 분석 결과를 신뢰할 수 없습니다.",
                file=sys.stderr
            )

            return 2

        # AI 탐지 결과 출력
        if ai_result is not None:

            print_section(
                "[01] AI DETECTION RESULT",
                ai_result
            )

        # 파일 해시 결과 출력
        print_section(
            "[02] FILE HASH ANALYSIS",
            forensic_result["file_hash"]
        )

        # 메타데이터 결과 출력
        print_section(
            "[03] METADATA ANALYSIS",
            forensic_result["metadata"]
        )

        # 주파수 분석 결과 출력
        print_section(
            "[04] FREQUENCY ANALYSIS",
            forensic_result["frequency"]
        )

        # C2PA 검증 결과 출력
        print_section(
            "[05] C2PA PROVENANCE ANALYSIS",
            forensic_result["provenance"]
        )

        # 최종 요약
        summary = {
            "file_integrity": "VERIFIED",
            "processing_time_seconds": round(
                elapsed, 3
            ),
            "ai_detection_executed": (
                ai_result is not None
            ),
            "metadata_ai_keyword_detected": (
                forensic_result["metadata"].get(
                    "ai_keyword_detected"
                )
            ),
            "c2pa_status": forensic_result[
                "provenance"
            ].get("status", "unknown")
        }

        print_section(
            "[06] ANALYSIS SUMMARY",
            summary
        )


      
    except Exception as error:

        print(
            f"[ERROR] {error}",
            file=sys.stderr
        )

        traceback.print_exc()

        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
