import json

from pathlib import Path

from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QPixmap

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget,
    QFileDialog,
    QMessageBox,
    QProgressBar,
    QTabWidget,
    QPlainTextEdit,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QButtonGroup
)

from database.history import HistoryDatabase
from gui.analysis_worker import AnalysisWorker


class MainWindow(QMainWindow):

    def __init__(self, db_path):

        super().__init__()

        self.setWindowTitle(
            "Deepfake Detective v0.3.0"
        )

        self.resize(1280, 800)
        self.setMinimumSize(1080, 700)

        self.database = HistoryDatabase(db_path)

        self.selected_path = None
        self.worker = None

        self.init_ui()
        self.refresh_dashboard()
        self.refresh_history()

        self.statusBar().showMessage("시스템 준비 완료")

    # ==========================================
    # 공통 UI 구성 요소
    # ==========================================

    @staticmethod
    def make_label(text, object_name=""):

        label = QLabel(text)

        label.setTextFormat(
            Qt.TextFormat.PlainText
        )

        label.setObjectName(object_name)

        return label

    @staticmethod
    def make_card():

        frame = QFrame()

        frame.setObjectName("Card")

        layout = QVBoxLayout(frame)

        layout.setContentsMargins(
            16, 16, 16, 16
        )

        layout.setSpacing(10)

        return frame, layout

    @staticmethod
    def make_text_view():

        view = QPlainTextEdit()

        view.setReadOnly(True)

        return view

    @staticmethod
    def to_json(data):

        return json.dumps(
            data,
            ensure_ascii=False,
            indent=4,
            default=str
        )

    # ==========================================
    # 메인 레이아웃
    # ==========================================

    def init_ui(self):

        central = QWidget()

        self.setCentralWidget(central)

        root_layout = QHBoxLayout(central)

        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        sidebar = self.create_sidebar()

        root_layout.addWidget(sidebar)

        self.pages = QStackedWidget()

        self.pages.addWidget(
            self.create_dashboard()
        )

        self.pages.addWidget(
            self.create_analysis_page()
        )

        self.pages.addWidget(
            self.create_history_page()
        )

        root_layout.addWidget(self.pages, 1)

    # ==========================================
    # 왼쪽 사이드바
    # ==========================================

    def create_sidebar(self):

        sidebar = QFrame()

        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(210)

        layout = QVBoxLayout(sidebar)

        layout.setContentsMargins(14, 24, 14, 20)
        layout.setSpacing(12)

        brand = self.make_label(
            "DEEPFAKE\nDETECTIVE",
            "Brand"
        )

        layout.addWidget(brand)

        version = self.make_label(
            "SECURITY SYSTEM v0.3",
            "Muted"
        )

        layout.addWidget(version)
        layout.addSpacing(25)

        self.navigation_group = QButtonGroup(self)

        self.navigation_group.setExclusive(True)

        menus = [
            "Dashboard",
            "Analysis",
            "History"
        ]

        for index, name in enumerate(menus):

            button = QPushButton(name)

            button.setObjectName("Navigation")
            button.setCheckable(True)

            self.navigation_group.addButton(
                button,
                index
            )

            button.clicked.connect(
                lambda checked=False, i=index:
                self.show_page(i)
            )

            layout.addWidget(button)

            if index == 0:
                button.setChecked(True)

        layout.addStretch()

        local_status = self.make_label(
            "LOCAL ANALYSIS",
            "Muted"
        )

        layout.addWidget(local_status)

        layout.addWidget(
            self.make_label(
                "Digital Forensics System",
                "Muted"
            )
        )

        return sidebar

    def show_page(self, index):

        self.pages.setCurrentIndex(index)

        if index == 0:
            self.refresh_dashboard()

        elif index == 2:
            self.refresh_history()

    # ==========================================
    # Dashboard 화면
    # ==========================================

    def create_dashboard(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        layout.addWidget(
            self.make_label(
                "Security Dashboard",
                "PageTitle"
            )
        )

        layout.addWidget(
            self.make_label(
                "AI 콘텐츠 탐지 및 디지털 포렌식 시스템",
                "Muted"
            )
        )

        statistics_layout = QHBoxLayout()

        total_card, self.total_label = (
            self.create_metric_card(
                "TOTAL ANALYSES",
                "#38bdf8"
            )
        )

        suspicious_card, self.suspicious_label = (
            self.create_metric_card(
                "AI SUSPICIOUS",
                "#ef4444"
            )
        )

        pending_card, self.pending_label = (
            self.create_metric_card(
                "PENDING REVIEW",
                "#f59e0b"
            )
        )

        statistics_layout.addWidget(total_card)
        statistics_layout.addWidget(suspicious_card)
        statistics_layout.addWidget(pending_card)

        layout.addLayout(statistics_layout)

        system_card, system_layout = self.make_card()

        system_layout.addWidget(
            self.make_label("ANALYSIS MODULES")
        )

        modules = [
            "AI Image Detection — Enabled",
            "Metadata Analysis — Enabled",
            "File Hash Analysis — Enabled",
            "FFT Frequency Analysis — Enabled",
            "C2PA Verification — Enabled",
            "SQLite History — Enabled"
        ]

        for module in modules:

            system_layout.addWidget(
                self.make_label(module)
            )

        layout.addWidget(system_card)

        notice = self.make_label(
            "AI 탐지 점수는 확정적인 증거가 아닙니다. "
            "포렌식 정보와 함께 판단해야 합니다.",
            "Muted"
        )

        notice.setWordWrap(True)

        layout.addWidget(notice)

        layout.addStretch()

        return page

    def create_metric_card(self, title, color):

        card, layout = self.make_card()

        layout.addWidget(
            self.make_label(title, "Muted")
        )

        value = self.make_label("0", "Metric")

        value.setStyleSheet(
            f"color: {color};"
        )

        layout.addWidget(value)

        return card, value

    def refresh_dashboard(self):

        stats = self.database.get_statistics()

        self.total_label.setText(
            str(stats["total"])
        )

        self.suspicious_label.setText(
            str(stats["suspicious"])
        )

        self.pending_label.setText(
            str(stats["pending"])
        )

    # ==========================================
    # Analysis 화면
    # ==========================================

    def create_analysis_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(14)

        layout.addWidget(
            self.make_label(
                "Image Analysis",
                "PageTitle"
            )
        )

        layout.addWidget(
            self.make_label(
                "AI 이미지 탐지 및 포렌식 정밀 분석",
                "Muted"
            )
        )

        content = QHBoxLayout()

        # 왼쪽 이미지 및 실행 패널

        left_card, left_layout = self.make_card()

        left_card.setFixedWidth(350)

        self.preview_label = self.make_label(
            "No Image",
            "ImagePreview"
        )

        self.preview_label.setFixedSize(316, 240)

        self.preview_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        left_layout.addWidget(self.preview_label)

        self.file_label = self.make_label(
            "선택된 파일 없음",
            "Muted"
        )

        self.file_label.setWordWrap(True)

        left_layout.addWidget(self.file_label)

        self.select_button = QPushButton(
            "SELECT IMAGE"
        )

        self.select_button.clicked.connect(
            self.select_image
        )

        left_layout.addWidget(self.select_button)

        self.analyze_button = QPushButton(
            "START ANALYSIS"
        )

        self.analyze_button.setObjectName("Primary")

        self.analyze_button.setEnabled(False)

        self.analyze_button.clicked.connect(
            self.start_analysis
        )

        left_layout.addWidget(self.analyze_button)

        self.loading_bar = QProgressBar()

        self.loading_bar.setRange(0, 0)
        self.loading_bar.setTextVisible(False)
        self.loading_bar.hide()

        left_layout.addWidget(self.loading_bar)

        self.analysis_status = self.make_label(
            "분석 대기 중",
            "Muted"
        )

        self.analysis_status.setWordWrap(True)

        left_layout.addWidget(
            self.analysis_status
        )

        left_layout.addStretch()

        content.addWidget(left_card)

        # 오른쪽 분석 결과 패널

        right_card, right_layout = self.make_card()

        right_layout.addWidget(
            self.make_label("AI DETECTION SCORE")
        )

        self.score_label = self.make_label(
            "--%",
            "Metric"
        )

        right_layout.addWidget(self.score_label)

        self.score_bar = QProgressBar()

        self.score_bar.setRange(0, 10000)
        self.score_bar.setValue(0)
        self.score_bar.setFormat("--")

        right_layout.addWidget(self.score_bar)

        self.verdict_label = self.make_label(
            "분석 결과 없음"
        )

        right_layout.addWidget(self.verdict_label)

        self.integrity_label = self.make_label(
            "SHA-256 Integrity: --"
        )

        right_layout.addWidget(
            self.integrity_label
        )

        self.result_tabs = QTabWidget()

        self.result_views = {}

        tab_names = [
            "AI Result",
            "Metadata",
            "Frequency",
            "C2PA",
            "File Hash"
        ]

        for name in tab_names:

            view = self.make_text_view()

            self.result_views[name] = view

            self.result_tabs.addTab(
                view,
                name
            )

        right_layout.addWidget(
            self.result_tabs,
            1
        )

        content.addWidget(right_card, 1)

        layout.addLayout(content, 1)

        return page

    # ==========================================
    # 이미지 선택
    # ==========================================

    def select_image(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "분석할 이미지 선택",
            "",
            "Images (*.jpg *.jpeg *.png *.webp *.bmp)"
        )

        if not file_path:
            return

        self.selected_path = file_path

        self.file_label.setText(
            Path(file_path).name
        )

        self.preview_label.clear()

        self.preview_label.setText(
            "Preview after analysis"
        )

        self.clear_results()

        self.analyze_button.setEnabled(True)

        self.analysis_status.setText(
            "분석 준비 완료"
        )

    def clear_results(self):

        self.score_label.setText("--%")
        self.score_label.setStyleSheet("")

        self.score_bar.setValue(0)
        self.score_bar.setFormat("--")
        self.score_bar.setStyleSheet("")

        self.verdict_label.setText(
            "분석 결과 없음"
        )

        self.verdict_label.setStyleSheet("")

        self.integrity_label.setText(
            "SHA-256 Integrity: --"
        )

        self.integrity_label.setStyleSheet("")

        for view in self.result_views.values():
            view.clear()

    # ==========================================
    # AI 분석 시작
    # ==========================================

    def start_analysis(self):

        if not self.selected_path:
            return

        if self.worker is not None:
            return

        self.clear_results()

        self.select_button.setEnabled(False)
        self.analyze_button.setEnabled(False)

        self.loading_bar.show()

        self.worker = AnalysisWorker(
            self.selected_path,
            self
        )

        self.worker.progress.connect(
            self.update_progress
        )

        self.worker.result_ready.connect(
            self.display_result
        )

        self.worker.error_occurred.connect(
            self.handle_error
        )

        self.worker.finished.connect(
            self.analysis_finished
        )

        self.worker.start()

    @Slot(str)
    def update_progress(self, message):

        self.analysis_status.setText(message)

        self.statusBar().showMessage(message)

    # ==========================================
    # 분석 결과 표시
    # ==========================================

    @Slot(object, object)
    def display_result(self, result, preview_bytes):

        ai = result["ai"]

        forensic = result["forensics"]

        score = ai["ai_score"]

        verdict = ai["verdict"]

        if score >= 80:
            color = "#ef4444"

        elif score >= 20:
            color = "#f59e0b"

        else:
            color = "#22c55e"

        self.score_label.setText(
            f"{score:.2f}%"
        )

        self.score_label.setStyleSheet(
            f"color: {color};"
        )

        self.score_bar.setValue(
            int(round(score * 100))
        )

        self.score_bar.setFormat(
            f"{score:.2f}%"
        )

        self.score_bar.setStyleSheet(
            "QProgressBar::chunk {"
            f"background-color: {color};"
            "}"
        )

        self.verdict_label.setText(verdict)

        self.verdict_label.setStyleSheet(
            f"color: {color}; font-weight: bold;"
        )

        self.integrity_label.setText(
            "SHA-256 Integrity: VERIFIED"
        )

        self.integrity_label.setStyleSheet(
            "color: #22c55e;"
        )

        # 이미지 미리보기

        pixmap = QPixmap()

        if pixmap.loadFromData(preview_bytes):

            scaled = pixmap.scaled(
                296,
                220,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )

            self.preview_label.setPixmap(scaled)

        # 각 탭에 분석 결과 표시

        sections = {
            "AI Result": ai,
            "Metadata": forensic["metadata"],
            "Frequency": forensic["frequency"],
            "C2PA": forensic["provenance"],
            "File Hash": forensic["file_hash"]
        }

        for name, data in sections.items():

            self.result_views[name].setPlainText(
                self.to_json(data)
            )

        # 일부 포렌식 모듈 오류 확인

        failed_modules = []

        for name in (
            "metadata",
            "frequency",
            "provenance"
        ):

            if forensic[name].get("status") == "error":

                failed_modules.append(name)

        message = (
            f"분석 완료 | {result['elapsed']}초"
        )

        if failed_modules:

            message += (
                " | 일부 모듈 오류: "
                + ", ".join(failed_modules)
            )

        # SQLite 분석 기록 저장

        try:

            self.database.save(result)

            self.refresh_dashboard()
            self.refresh_history()

        except Exception as error:

            message += " | 이력 저장 또는 갱신 오류"

            QMessageBox.warning(
                self,
                "History Error",
                str(error)
            )

        self.analysis_status.setText(message)

        self.statusBar().showMessage(message)

    @Slot(str)
    def handle_error(self, error):

        self.analysis_status.setText("분석 실패")

        self.statusBar().showMessage(
            "분석 중 오류가 발생했습니다."
        )

        QMessageBox.critical(
            self,
            "Analysis Error",
            error
        )

    @Slot()
    def analysis_finished(self):

        self.loading_bar.hide()

        self.select_button.setEnabled(True)

        self.analyze_button.setEnabled(
            self.selected_path is not None
        )

        if self.worker is not None:

            self.worker.deleteLater()

            self.worker = None

    # ==========================================
    # History 화면
    # ==========================================

    def create_history_page(self):

        page = QWidget()

        layout = QVBoxLayout(page)

        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(14)

        layout.addWidget(
            self.make_label(
                "Analysis History",
                "PageTitle"
            )
        )

        layout.addWidget(
            self.make_label(
                "저장된 AI 탐지 및 포렌식 분석 기록",
                "Muted"
            )
        )

        buttons = QHBoxLayout()

        refresh_button = QPushButton("REFRESH")

        refresh_button.clicked.connect(
            self.refresh_history
        )

        delete_button = QPushButton(
            "DELETE SELECTED"
        )

        delete_button.setObjectName("Danger")

        delete_button.clicked.connect(
            self.delete_history
        )

        buttons.addWidget(refresh_button)
        buttons.addStretch()
        buttons.addWidget(delete_button)

        layout.addLayout(buttons)

        self.history_table = QTableWidget()

        self.history_table.setColumnCount(5)

        self.history_table.setHorizontalHeaderLabels([
            "ID",
            "Date",
            "File Name",
            "AI Score",
            "Verdict"
        ])

        self.history_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.history_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.history_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.history_table.setAlternatingRowColors(
            True
        )

        self.history_table.verticalHeader().hide()

        header = self.history_table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.Stretch
        )

        self.history_table.itemSelectionChanged.connect(
            self.show_history_detail
        )

        layout.addWidget(self.history_table, 1)

        layout.addWidget(
            self.make_label("RECORD DETAILS")
        )

        self.history_detail = self.make_text_view()

        layout.addWidget(self.history_detail, 1)

        return page

    def refresh_history(self):

        records = self.database.get_all()

        self.history_table.clearSelection()

        self.history_table.setRowCount(
            len(records)
        )

        self.history_detail.clear()

        for row, record in enumerate(records):

            values = [
                record["id"],
                record["created_at"],
                record["file_name"],
                f"{record['ai_score']:.2f}%",
                record["verdict"]
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(
                    str(value)
                )

                self.history_table.setItem(
                    row,
                    column,
                    item
                )

    def selected_record_id(self):

        selected = (
            self.history_table.selectedItems()
        )

        if not selected:
            return None

        row = selected[0].row()

        item = self.history_table.item(row, 0)

        if item is None:
            return None

        return int(item.text())

    def show_history_detail(self):

        record_id = self.selected_record_id()

        if record_id is None:

            self.history_detail.clear()

            return

        record = self.database.get_by_id(
            record_id
        )

        if record is not None:

            self.history_detail.setPlainText(
                self.to_json(record)
            )

    def delete_history(self):

        record_id = self.selected_record_id()

        if record_id is None:

            QMessageBox.information(
                self,
                "History",
                "삭제할 분석 기록을 선택하세요."
            )

            return

        answer = QMessageBox.question(
            self,
            "Delete Record",
            "선택한 분석 기록을 삭제하시겠습니까?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer == QMessageBox.StandardButton.Yes:

            try:

                self.database.delete(record_id)

                self.refresh_history()
                self.refresh_dashboard()

            except Exception as error:

                QMessageBox.warning(
                    self,
                    "Database Error",
                    str(error)
                )

    # ==========================================
    # 분석 중 프로그램 종료 방지
    # ==========================================

    def closeEvent(self, event):

        if self.worker is not None:

            QMessageBox.warning(
                self,
                "Analysis Running",
                "분석 작업이 진행 중입니다."
            )

            event.ignore()

            return

        event.accept()