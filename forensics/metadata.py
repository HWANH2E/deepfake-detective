
from pathlib import Path

from PIL import Image, ExifTags


# ==========================================
# AI 생성 관련 키워드
# ==========================================

AI_KEYWORDS = (
    "stable diffusion",
    "midjourney",
    "dall-e",
    "dall·e",
    "dall-e 3",
    "comfyui",
    "automatic1111",
    "novelai",
    "adobe firefly",
    "invokeai",
    "trainedalgorithmicmedia",
    "compositewithtrainedalgorithmicmedia",
)


# ==========================================
# 분석 대상 EXIF 필드
# ==========================================

EXIF_FIELDS = (
    "Make",
    "Model",
    "Software",
    "DateTime",
    "DateTimeOriginal",
    "DateTimeDigitized",
    "ExposureTime",
    "FNumber",
    "ISOSpeedRatings",
    "FocalLength",
    "LensModel",
    "ImageDescription",
    "UserComment",
)


# ==========================================
# 메타데이터 문자열 변환
# ==========================================

def as_text(value, limit=65536):

    if isinstance(value, bytes):

        return value[:limit].decode(
            "utf-8",
            errors="replace"
        )

    return str(value)[:limit]


# ==========================================
# 메타데이터 분석
# ==========================================

def analyze_metadata(file_path: str) -> dict:

    path = Path(file_path)

    if not path.is_file():

        raise FileNotFoundError(
            f"파일을 찾을 수 없습니다: {path}"
        )

    with Image.open(path) as image:

        # 분석 결과 초기화

        result = {
            "file_format": image.format,
            "image_mode": image.mode,
            "width": image.width,
            "height": image.height,

            "exif_exists": False,
            "xmp_exists": False,
            "gps_exists": False,

            "exif": {},
            "png_text_keys": [],

            "ai_indicators": [],
            "ai_keyword_detected": False,

            "warnings": [],
            "status": "analyzed",
        }

        search_fields = {}

        # ==================================
        # PNG 메타데이터 전체 로딩
        # ==================================

        if image.format == "PNG":

            image.load()

        # ==================================
        # EXIF 메타데이터 분석
        # ==================================

        try:

            exif = image.getexif()

            if exif:

                result["exif_exists"] = True

                # GPS 정보 존재 여부

                result["gps_exists"] = (
                    0x8825 in exif
                )

                # 기본 EXIF 정보 추출

                exif_data = {
                    ExifTags.TAGS.get(
                        tag_id,
                        tag_id
                    ): raw_value

                    for tag_id, raw_value
                    in exif.items()
                }

                # 하위 EXIF 정보 추출

                try:

                    nested = exif.get_ifd(
                        0x8769
                    )

                    exif_data.update({
                        ExifTags.TAGS.get(
                            tag_id,
                            tag_id
                        ): raw_value

                        for tag_id, raw_value
                        in nested.items()
                    })

                except Exception as error:

                    result["warnings"].append(
                        f"하위 EXIF 읽기 실패: {error}"
                    )

                # 지정된 EXIF 필드 추출

                for field in EXIF_FIELDS:

                    if field not in exif_data:

                        continue

                    field_value = as_text(
                        exif_data[field],
                        2000
                    )

                    result["exif"][field] = (
                        field_value
                    )

                    search_fields[f"EXIF.{field}"] = (
                        field_value
                    )

        except Exception as error:

            result["warnings"].append(
                f"EXIF 읽기 실패: {error}"
            )

        # ==================================
        # PNG 텍스트 메타데이터 분석
        # ==================================

        if image.format == "PNG":

            png_text = getattr(
                image,
                "text",
                {}
            )

            for key, raw_value in png_text.items():

                result["png_text_keys"].append(
                    str(key)
                )

                search_fields[f"PNG.{key}"] = (
                    as_text(raw_value)
                )

        # ==================================
        # 일반 이미지 메타데이터 분석
        # ==================================

        for key, raw_value in image.info.items():

            if isinstance(raw_value, str):

                search_fields[f"INFO.{key}"] = (
                    as_text(raw_value)
                )

        # ==================================
        # XMP 메타데이터 분석
        # ==================================

        try:

            if hasattr(image, "getxmp"):

                xmp_data = image.getxmp()

                if xmp_data:

                    result["xmp_exists"] = True

                    search_fields["XMP"] = (
                        as_text(xmp_data)
                    )

        except Exception as error:

            result["warnings"].append(
                f"XMP 파싱 실패: {error}"
            )

        # ==================================
        # 원시 XMP 메타데이터 분석
        # ==================================

        for key in (
            "xmp",
            "XML:com.adobe.xmp"
        ):

            raw_xmp = image.info.get(key)

            if raw_xmp:

                result["xmp_exists"] = True

                search_fields[f"RAW_XMP.{key}"] = (
                    as_text(raw_xmp)
                )

        # ==================================
        # AI 생성 관련 키워드 탐색
        # ==================================

        for source, field_value in search_fields.items():

            text = field_value.casefold()

            for keyword in AI_KEYWORDS:

                if keyword.casefold() in text:

                    result["ai_indicators"].append({
                        "keyword": keyword,
                        "source": source,
                    })

        # AI 관련 키워드 발견 여부

        result["ai_keyword_detected"] = bool(
            result["ai_indicators"]
        )

        # 일부 메타데이터 분석 실패 여부

        if result["warnings"]:

            result["status"] = "partial"

    # ======================================
    # 최종 분석 결과 반환
    # ======================================

    return result
