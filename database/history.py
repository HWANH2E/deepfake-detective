import json
import sqlite3

from contextlib import closing
from pathlib import Path


class HistoryDatabase:

    # ==========================================
    # 데이터베이스 초기화
    # ==========================================

    def __init__(self, db_path):

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize()

    # ==========================================
    # 데이터베이스 연결
    # ==========================================

    def connect(self):

        conn = sqlite3.connect(
            self.db_path,
            timeout=10
        )

        conn.row_factory = sqlite3.Row

        return conn

    # ==========================================
    # 테이블 생성 및 마이그레이션
    # ==========================================

    def initialize(self):

        with closing(self.connect()) as conn, conn:

            conn.execute("BEGIN IMMEDIATE")

            conn.execute('''
                CREATE TABLE IF NOT EXISTS analysis_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    file_name TEXT NOT NULL,
                    ai_score REAL NOT NULL,
                    verdict TEXT NOT NULL,
                    payload TEXT NOT NULL
                )
            ''')

            # 기존 데이터베이스 컬럼 조회

            columns = conn.execute(
                "PRAGMA table_info(analysis_history)"
            ).fetchall()

            column_names = {
                column["name"]
                for column in columns
            }

            # 기존 컬럼명 오류 자동 수정

            if (
                "create_at" in column_names
                and "created_at" not in column_names
            ):

                conn.execute('''
                    ALTER TABLE analysis_history
                    RENAME COLUMN create_at TO created_at
                ''')

                column_names.remove("create_at")
                column_names.add("created_at")

                print(
                    "[INFO] Database migration: "
                    "create_at -> created_at"
                )

            # 필수 컬럼 존재 여부 검사

            required = {
                "id",
                "created_at",
                "file_name",
                "ai_score",
                "verdict",
                "payload"
            }

            missing = required - column_names

            if missing:

                raise RuntimeError(
                    "Missing database columns: "
                    + ", ".join(sorted(missing))
                )

    # ==========================================
    # 분석 결과 저장
    # ==========================================

    def save(self, result: dict) -> int:

        query = '''
            INSERT INTO analysis_history (
                created_at,
                file_name,
                ai_score,
                verdict,
                payload
            )
            VALUES (?, ?, ?, ?, ?)
        '''

        params = (
            result["created_at"],
            result["file_name"],
            result["ai"]["ai_score"],
            result["ai"]["verdict"],
            json.dumps(
                result,
                ensure_ascii=False,
                default=str
            ),
        )

        with closing(self.connect()) as conn, conn:

            cursor = conn.execute(
                query,
                params
            )

            return cursor.lastrowid

    # ==========================================
    # 전체 분석 이력 조회
    # ==========================================

    def get_all(self) -> list:

        with closing(self.connect()) as conn:

            rows = conn.execute('''
                SELECT
                    id,
                    created_at,
                    file_name,
                    ai_score,
                    verdict
                FROM analysis_history
                ORDER BY id DESC
            ''').fetchall()

            return [
                dict(row)
                for row in rows
            ]

    # ==========================================
    # 특정 분석 이력 상세 조회
    # ==========================================

    def get_by_id(self, record_id: int):

        with closing(self.connect()) as conn:

            row = conn.execute('''
                SELECT payload
                FROM analysis_history
                WHERE id = ?
            ''', (record_id,)).fetchone()

            if row is None:

                return None

            result = json.loads(
                row["payload"]
            )

            # 기존 JSON 데이터 호환성 처리

            if (
                "created_at" not in result
                and "create_at" in result
            ):

                result["created_at"] = result.pop(
                    "create_at"
                )

            return result

    # ==========================================
    # 분석 이력 삭제
    # ==========================================

    def delete(self, record_id: int):

        with closing(self.connect()) as conn, conn:

            conn.execute('''
                DELETE FROM analysis_history
                WHERE id = ?
            ''', (record_id,))

    # ==========================================
    # 대시보드 통계 조회
    # ==========================================

    def get_statistics(self) -> dict:

        query = '''
            SELECT
                COUNT(*) AS total,

                COUNT(
                    CASE
                        WHEN verdict = ?
                        THEN 1
                    END
                ) AS suspicious,

                COUNT(
                    CASE
                        WHEN verdict = ?
                        THEN 1
                    END
                ) AS pending

            FROM analysis_history
        '''

        params = (
            "AI 생성 의심 높음",
            "판별 보류"
        )

        with closing(self.connect()) as conn:

            row = conn.execute(
                query,
                params
            ).fetchone()

            return dict(row)
