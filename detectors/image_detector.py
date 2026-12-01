import torch 

from PIL import Image
from transformers import (
    AutoImageProcessor,
    AutoModelForImageClassification
)

class ImageDetector:

    MODEL_NAME = (
        "dima806/ai_vs_human_generated_image_detection"
    )

    def __init__(self):
        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        print(f"[INFO] 실행 장치: {self.device}")
        print("[INFO] AI 탐지 모델 로딩 중 ...")

        self.processor = AutoImageProcessor.from_pretrained(
            self.MODEL_NAME,
            trust_remote_code=False
        )

        self.model = (
            AutoModelForImageClassification.from_pretrained(
                self.MODEL_NAME,
                use_safetensors=True,
                trust_remote_code=False
            )
        )

        self.model.to(self.device)
        self.model.eval()

        print("[INFO] 모델 로딩 완료")

    def predict(self, image: Image.Image) -> dict:

        inputs = self.processor(
            images= image,
            return_tensors="pt"
        ).to(self.device)

        with torch.inference_mode():
            outputs = self.model(**inputs)

            probabilities = torch.softmax(
                outputs.logits,
                dim=-1
            )[0]

        scores = {
            self.model.config.id2label[index]:
            probability.item() * 100

            for index, probability
            in enumerate(probabilities)
        }

        ai_score = scores["AI-generated"]
        human_score = scores["human"]

        if ai_score >=80:
            verdict = "AI 생성 의심 높음"

        elif ai_score >= 20:
            verdict = "판별 보류"

        else:
            verdict = "AI 생성 의심 낮음"

        return {
            "model": self.MODEL_NAME,
            "device": str(self.device),
            "ai_score": round(ai_score, 2),
            "human_score": round(human_score, 2),
            "verdict": verdict
        }

        
