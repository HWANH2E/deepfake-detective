import sys
import traceback

from pathlib import Path

from PySide6.QtCore import QStandardPaths

from PySide6.QtWidgets import (
    QApplication,
    QMessageBox
)

from gui.main_window import MainWindow 


def main():

    app = QApplication(sys.argv)

    app.setApplicationName(
        "DeepFakeDetective"
    )

    app.setStyle("Fusion")

    # QSS 스타일시트 로딩
    base_dir = Path(__file__).resolve().parent

    style_path = (
        base_dir / "gui"/"style.qss"
    )

    if style_path.is_file():

        app.setStyleSheet(
            style_path.read_text(
                encoding = "utf-8"
            )
        )

    # 사용자 전용 데이터베이스 저장 경로
    data_dir = Path(
        QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation
            .AppLocalDataLocation
        )
    )

    db_path = data_dir / "history.sqlite3"

    print(f"[INFO] DATABASE: {db_path}")
    
    try:

        window = MainWindow(db_path)

        window.show()

    except Exception as error:

        traceback.print_exc()

        QMessageBox.critical(
            None,
            "startup Error",
            str(error)
        )

        return 1
    
    return app.exec()

if __name__ == "__main__" :
    sys.exit(main())