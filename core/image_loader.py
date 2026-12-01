from pathlib import Path
from PIL import Image, ImageOps


SUPPORTED_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".webp", ".bmp"
}


def load_image(file_path: str) -> Image.Image:
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"파일을 찾을 수 없습니다: {path}"
        )

    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError("지원하지 않는 이미지 형식입니다.")

    # 이미지 무결성 검사
    with Image.open(path) as source:
        source.verify()

    # 이미지 다시 열기 및 전처리
    with Image.open(path) as source:
        corrected_image = ImageOps.exif_transpose(source)
        processed_image = corrected_image.convert("RGB")

    return processed_image
