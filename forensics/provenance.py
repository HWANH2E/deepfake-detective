
import json
import traceback

from pathlib import Path

import c2pa


def analyze_provenance(file_path: str) -> dict:

    path = Path(file_path)

    result = {
        "manifest_found": None,
        "validation_state": None,
        "active_manifest": None,
        "claim_generator": None,
        "claim_generator_info": [],
        "signature_info": {},
        "actions": [],
        "validation_status": [],
        "validation_results": {},
        "status": "unknown",
        "remote_fetch_enabled": False,
        "error": None
    }

    # C2PA 검증 설정
    settings = {
        "verify": {
            "verify_after_reading": True,
            "verify_trust": True,
            "remote_manifest_fetch": False,
            "ocsp_fetch": False
        }
    }

    try:

        if not path.is_file():

            raise FileNotFoundError(
                f"파일을 찾을 수 없습니다: {path}"
            )

        # C2PA Context 생성
        with c2pa.Context.from_dict(settings) as context:

            # 바이너리 파일 스트림 생성
            with path.open("rb") as stream:

                reader = c2pa.Reader.try_create(
                    stream,
                    context=context
                )

                # Manifest가 없는 경우
                if reader is None:

                    result["manifest_found"] = False
                    result["status"] = "not_found"

                    return result

                # Manifest 데이터 읽기
                with reader:

                    manifest_store = json.loads(
                        reader.json()
                    )

        result["manifest_found"] = True

        # 검증 상태 추출
        validation_state = manifest_store.get(
            "validation_state"
        )

        result["validation_state"] = validation_state

        result["validation_status"] = manifest_store.get(
            "validation_status", []
        )

        result["validation_results"] = manifest_store.get(
            "validation_results", {}
        )

        # 활성 Manifest 확인
        active_manifest = manifest_store.get(
            "active_manifest"
        )

        result["active_manifest"] = active_manifest

        manifests = manifest_store.get(
            "manifests", {}
        )

        active_data = manifests.get(
            active_manifest, {}
        )

        # 생성 도구 정보
        result["claim_generator"] = active_data.get(
            "claim_generator"
        )

        result["claim_generator_info"] = active_data.get(
            "claim_generator_info", []
        )

        # 디지털 서명 정보
        result["signature_info"] = active_data.get(
            "signature_info", {}
        )

        # 콘텐츠 생성 및 편집 이력 추출
        assertions = active_data.get(
            "assertions", []
        )

        for assertion in assertions:

            label = assertion.get("label", "")

            if label.startswith("c2pa.actions"):

                data = assertion.get("data", {})

                if isinstance(data, dict):

                    result["actions"].extend(
                        data.get("actions", [])
                    )

        # 검증 결과 분류
        state = str(validation_state).casefold()

        if state in ("trusted", "valid", "invalid"):

            result["status"] = state

        else:

            result["status"] = "unknown"

    except c2pa.C2paError.ManifestNotFound:

        result["manifest_found"] = False
        result["status"] = "not_found"

    except Exception as error:

        result["status"] = "error"
        result["error"] = str(error)
        result["error_type"] = type(error).__name__

        traceback.print_exc()

    return result
