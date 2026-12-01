from pathlib import Path
from PIL import Image,ExifTags

AI_KEYWORDS = (
    "stable diffusion",
    "midjourney",
    "dall-e",
    "dall.e",
    "comfyul",
    "automatic1111",
    "novelai",
    "adobe firefly",
    "invokeai",
    "trainedalgorithmicmedia",
    "compositewithrainedalgorithmicmedia"
)

EXIF_FIELDS = (
    "Make",
    "Model",
    "Software",
    "DateTime",
    "DateTimeOriginal",
    "DateTimeDigitized",
    "ExposureTime",
    "FNumber",
    "ISOSpeedRatings"
    "FocalLength",
    "LensModel",
    "ImageDescription",
    "UserComment"
)

def analyze_metadata(file_path: str) -> dict:

    path = Path(file_path)

    with Image.open(path) as image:

        result = {
            "file_format": image.format,
            "image_mode": image.mode,
            "width": image.width,
            "heigth": image.height,
            "exif_exists": False,
            "xmp_exists": False,
            "gps_exists": False, 
            "exif": {},
            "png_text_keys": [],
            "ai_indicators": [],
            "warnings": []
        }

        search_fields = {}

        # EXIF 메타데이터 분석
        exif = image.getexif()

        if exif:

            result["exif_exists"] = True

            exif_data = {
                ExifTags.TAGS.get(tag_id, tag_id): value
                for tag_id, value in exif.items()
            }

            #촬영시간,조리개 등 하위 EXIF 정보 추출
            try:
                nested_exif = exif.getifd(
                    ExifTags.IFD.Exif
                )

                exif_data.update({
                    ExifTags.TAGS.get(tag_id, tag_id): value
                    for tag_id, value in nested_exif.items()
                })

            except Exception as error:
                result["warnings"].append(
                    f"하위 EXIF 읽기 실패: {error}"
                )

            # GPS 좌표 자체는 출력하지 않음
            result["gps_exists"] = (
                0x8825 in exif
            )

            for field in EXIF_FIELDS:

                if field in exif_data:
                    value - str(exif_data[field])[:2000]

                    result["exif"][field] = value
                    search_fields[f"EXIF.(field)"] = value

            # PNG 텍스트 메타데이터 분석
            png_text = getattr(image, "text", {})

            for key, value in png_text.items():

                result["png_text_keys"].append(str(key))

                search_fields[f"PNG.{key}"] = str(value)[:65536]

            # 일반 이미지 메타데이터 분석
            for key, value in image.info.items():

                if isinstance(value, str):

                    search_fields[f"INFO.{key}"] = value[:65536]

            # XMP 메타데이터 분석
            try:
                if hasattr(image, "getxmp"):

                    xmp_data = image.getxmp()

                    if xmp_data:

                        result["xmp_exists"] = True
                        search_fields["XMP"] = str(xmp_data)[:65536]

            except Exception as error:

                result["warnings"].append(
                    f"XMP 피싱 실패: {error}"
                )

            # 파싱되지 않은 원시 XMP 정보 확인
            for key in ("xmp", "XML:com.adobe.xmp"):

                raw_xmp = image.info.get(key)

                if raw_xmp:

                    result["xmp_exists"] = True

                    if isinstance(raw_xmp, bytes):
                        raw_xmp = raw_xmp.decode(
                            "utf-8",
                            errors="replace"
                        )

                search_fields[f"RAW_XMP.{key}"] = str(
                    raw_xmp
                )[:65536]

        # AI 생성 관련 문자열 탐색
        for field, value in search_fields.items():

            text = value.casefold()

            for keyword in AI_KEYWORDS:

                if keyword.casefold() in text:
                    result["ai_indicators"].append({
                        "keyword": keyword,
                        "source": field
                    })

        result["ai_keyword_detected"] = bool(
            result["ai_indicators"]
        )

        return result