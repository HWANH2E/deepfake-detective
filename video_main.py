import argparse
import json
import sys
import traceback

from pathlib import Path

from detectors.video_detector import VideoDetector


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Deepfake Detective v0.4.0 "
            "- Video Deepfake Detection"
        )
    )

    parser.add_argument(
        "video",
        help="분석할 동영상 경로"
    )

    parser.add_argument(
        "--sample-fps",
        type=float,
        default=2.0,
        help="초당 최대 분석 프레임 수"
    )

    parser.add_argument(
        "--max-frames",
        type=int,
        default=60,
        help="최대 분석 프레임 수"
    )

    parser.add_argument(
        "--max-seconds",
        type=float,
        default=120.0,
        help="최대 분석 영상 범위"
    )

    parser.add_argument(
        "--face-only",
        action="store_true",
        help="얼굴 합성 탐지만 실행"
    )

    parser.add_argument(
        "--output",
        default=None,
        help="JSON 분석 보고서 저장 경로"
    )

    args = parser.parse_args()

    print("=" * 60)
    print("DEEPFAKE DETECTIVE v0.4.0")
    print("VIDEO DEEPFAKE DETECTION SYSTEM")
    print("=" * 60)

    try:

        detector = VideoDetector()

        result = detector.analyze(
            args.video,
            sample_fps=args.sample_fps,
            max_frames=args.max_frames,
            max_seconds=args.max_seconds,
            analyze_full_frame=(
                not args.face_only
            ),
        )

        # 분석 결과 요약

        summary = {
            key: value

            for key, value in result.items()

            if key != "frames"
        }

        print("\n" + "=" * 60)
        print("VIDEO ANALYSIS RESULT")
        print("=" * 60)

        print(
            json.dumps(
                summary,
                ensure_ascii=False,
                indent=4,
                default=str
            )
        )

        # JSON 보고서 저장

        if args.output:

            output_path = Path(
                args.output
            ).resolve()

            output_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            # 기존 파일 덮어쓰기 방지

            with output_path.open(
                "x",
                encoding="utf-8"
            ) as file:

                json.dump(
                    result,
                    file,
                    ensure_ascii=False,
                    indent=4,
                    default=str
                )

            print(
                f"\n[INFO] 보고서 저장: "
                f"{output_path}"
            )

        print(
            "\n※ 탐지 결과는 확정적인 증거가 아닙니다."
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
