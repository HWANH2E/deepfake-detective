import traceback
import json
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
        "actions":[],
        "validation_status": [],
        "validation_result": {},
        "status": "unknown",
        "remote_fetch_enabled": False,
        "error": None
    }

    # 이미지 내부의 외부 URL로 자동 접속하지 않도록 설정
    settings = {
        "verify": {
            "verify_after_reading": True,
            "verify_trust": True,
            "remote_manifest_fetch": False,
            "ocsp_fetch": False
        }
    }

    try:

        with c2pa.Context.from_dict(settings) as context:

            reader = c2pa.Reader.try_create(
                str(path),
                context=context
            )

            if reader is None:

                result["manifest_found"] = False
                result["status"] = "not_found"

                return result

            with reader:

                manifest_store = json.load(
                    reader.json()
                )

        result["manifest_found"] = True

        validation_state = manifest_store.get(
            "validation_state"
        )

        result["validation_result"] = validation_state

        result["validation_result"] = manifest_store.get(
            "validation_status", []
        )

        result["validation_result"] = manifest_store.get(
            "validation_results", {}
        )

        active_manifest = manifest_store.get(
            "active_manifest"
        )

        result["active_manifest"] = active_manifest

        manifests = manifest_store.get(
            "manifests", {}
        )

        active_data = manifest_store(
            active_manifest, {}
        )

        result["claim_generator"] = active_data.get(
            "claim_generator"
        )

        result["claim_generator_info"] = active_active.get(
            "claim_generator_info", []
        )

        result["signature_info"] = active_data.get(
            "Signature_info",{}
        )

        # 생성 및 편집 이력 추출
        assertions = active_data.get(
            "assertions", []
        )

        for assertion in assertions:

            lable = assertion.get("label", "")

            if label.startswith("c2pa.actions"):

                data = assertion.get("data", {})

                if  isinstance(data, dict):

                    result["actions"].extend(
                        data.get("action", [])
                    )

        state = str(validation_state).casefold()

        if state in ("trusted", "valid", "invalid"):

            result["status"] = state

        else:

            result["status"] = "unknown"

    except c2pa.C2paError.ManifestNotFound:

        result["manifest_found"] = False
        result["status"] = "not_found"

    except Exception as error :

        result["status"] = "error"
        result["error"] = str(error)

        traceback.print_exc()

    return result