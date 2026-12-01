import numpy as np
from PIL import Image

def analyze_frequency(image: Image.Image) -> dict:

    # 흑백 이미지 변환
    grayscale = image.convert("L")

    width, height = grayscale.size

    # 과도한 메모리 사용 방지
    # 리사이징 대신 최대 512 X 512 중앙 영역 사용
    crop_width = min(width,512)
    crop_height = min (height,512)

    if crop_width <2 or crop_height < 2:
        raise ValueError("주파수 분석에 필요한 이미지가 너무 작습니다.")

    left = (width - crop_width) // 2
    top = (height - crop_height) // 2

    grayscale = grayscale.crop((
        left,
        top,
        left + crop_width,
        top + crop_height
    ))

    # NumPy 배열 변환
    image_array = np.asarray(
        grayscale,
        dtype=np.float64
    )

    # 평균 밝기 성분 제거

    centered = image_array - np.mean(image_array)

    # 2차원 FFT
    fft = np.fft.fft2(centered)

    # 저주파를 중앙으로 이동
    fft_shift = np.fft.fftshift(fft)

    # 저주파 에너지 계산
    power_spectrum = np.abs(fft_shift) ** 2

    # 주파수 좌표 생성
    fy = np.fft.fftshift(
        np.fft.fftfreq(crop_height)
    )

    fx = np.fft.fftshift(
        np.fft.fftfreq(crop_width)
    )

    radius = np.sqrt(
        fy[:, None] ** 2 + fx[None, :] ** 2
    )

    # 주파수 영역 분리
    low_mask = radius < 0.25
    high_mask = radius >= 0.25

    low_energy = float (
        np.sum(power_spectrum[low_mask])
    )

    high_energy = float (
        np.sum(power_spectrum[high_mask])
    )

    total_energy = low_energy + high_energy

    if total_energy > 0:

        low_ratic = low_energy / total_energy * 100

        high_ratic = high_energy / total_energy * 100

    else :

        low_ratic = None
        high_ratic = None

    # 로그 스펙트럼 계산
    log_spectrum = np.log1p(
        np.abs(fft_shift)
    )

    return {
        "method": "2D FFT",
        "analysis_width": crop_width,
        "analysis_height": crop_height,
        "frequency_cutoff": 0.25,
        "frequency_unit": "cycles/pixel",
        "mean_brightness": round(
            float(np.mean(image_array)), 4
        ),
        "low_frequency_ratic": (
            round(low_ratic, 4)
            if low_ratic is not None
            else None
        ),
        "high_frequency_ratic": (
            round(high_ratic, 4)
            if high_ratic is not None
            else None
        ),
        "spectrum_mean": round(
            float(np.mean(log_spectrum)), 4
        ),
        "spectrum_std": round(
            float(np.std(log_spectrum)), 4
        ),
        "status": (
            "analyzed"
            if total_energy > 0
            else "insufficient_variation"
        )
    }