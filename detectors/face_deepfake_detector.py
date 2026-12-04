import torch

from PIL import Image

from transformers import (
    AutoImageProcessor,
    AutoModelForImageClassification
)


class FaceDeepfakeDetector:

    MODEL_NAME = (
        "dima806/deepfake_vs_real_image_detection"
    )

    def __init__(self):

        self.device = torch.device(
            "cuda"
            if torch.cuda.is_available()
            else "cpu"
        )

        print(
            f"[INFO] 얼굴 합성 탐지 장치: {self.device}"
        )

        print(
            "[INFO] 얼굴 합성 탐지 모델 로딩 중..."
        )

        self.processor = (
            AutoImageProcessor.from_pretrained(
                self.MODEL_NAME,
                trust_remote_code=False
            )
        )

        self.model = (
            AutoModelForImageClassification
            .from_pretrained(
                self.MODEL_NAME,
                use_safetensors=True,
                trust_remote_code=False
            )
        )

        self.model.to(self.device)
        self.model.eval()

        self.labels = {
            int(index): str(label).casefold()

            for index, label
            in self.model.config.id2label.items()
        }

        if set(self.labels.values()) != {
            "real",
            "fake"
        }:

            raise RuntimeError(
                f"지원하지 않는 모델 라벨: {self.labels}"
            )

        print(
            "[INFO] 얼굴 합성 탐지 모델 로딩 완료"
        )

    def predict(self, image: Image.Image) -> dict:

        inputs = self.processor(
            images=image.convert("RGB"),
            return_tensors="pt"
        ).to(self.device)

        with torch.inference_mode():

            outputs = self.model(**inputs)

            probabilities = torch.softmax(
                outputs.logits,
                dim=-1
            )[0]

        scores = {
            self.labels[index]: score.item() * 100

            for index, score
            in enumerate(probabilities)
        }

        return {
            "model": self.MODEL_NAME,
            "device": str(self.device),

            "fake_score": round(
                scores["fake"], 4
            ),

            "real_score": round(
                scores["real"], 4
            ),
        }
