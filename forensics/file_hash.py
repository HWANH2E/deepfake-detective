import hashlib

from pathlib import Path 
from datetime import datetime, timezone

def calculate_hashes(file_path: str) -> dict:

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"파일을 찾을 수 없습니다.: {path}"
        )

    md5 = hashlib.md5(usedforsecurity=False)
    sha1 = hashlib.sha1(usedforsecurity=False)
    sha256 = hashlib.sha256()

    with path.open("rb") as file:

        while chunk  := file.read(1024 * 1024):
            md5.update(chunk)
            sha1.update(chunk)
            sha256.update(chunk)

        stat = path.stat()

    return {
        "file_name": path.name,
        "file_extension": path.suffix.lower(),
        "file_size_bytes": stat.st_size,
        "file_size_kb": round(stat.st_size / 1024, 2),

        "modified_time_utc": datetime.fromtimestamp(
            stat.st_mtime,
            tz=timezone.utc
        ).isoformat(),

        "md5": md5.hexdigest(),
        "sha1": sha1.hexdigest(),
        "sha256": sha256.hexdigest()
    }

def verify_integrity(file_path: str, original_hash: str) -> bool:

    current_hash = calculate_hashes(file_path)["sha256"]

    return current_hash == original_hash