import traceback
import argparse
import sys 
import time 

from core.image_loader import load_image
from detectors.image_detector import ImageDetector


def main():
    parser = argparse.ArgumentParser(
        description = "Deepfake Detective"
    )

    parser.add_argument(
        "image",
        help="분석할 이미지 파일 경로"
    )

    args = parser.parse_args()

    print("=" * 50)
    print("DEEPFAKE DETECTIVE")
    print("AI Image Detection System")
    print("=" * 50)

    try:
        image = load_image(args.image)

        print(f"[INFO] 이지미: {args.image}")
        print(f"[INFO] 해상도: {image.width} x {image.height}")

        detector = ImageDetector()

        start_time = time.perf_counter()

        result = detector.predict(image)

        elapsed = time.perf_counter() - start_time

        print("\n" + "=" * 50)
        print("DETECTION RESULT")
        print("=" * 50)

        print(f"AI Score    : {result['ai_score']:.2f}%")
        print(f"Human Score : {result['human_score']:.2f}%")
        print(f"Verdict     : {result['verdict']}")
        print(f"Device      : {result['device']}")
        print(f"Time        : {elapsed:.3f}s")

        print("=" * 50)
        print("※ 탐지 점수는 AI 생성의 확정적 증거가 아닙니다.")

    except Exception as error:
        print(f"[ERROR] {error}", file=sys.stderr)
        traceback.print_exc()
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())