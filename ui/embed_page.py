import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFileDialog, QButtonGroup
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from qfluentwidgets import (
    ScrollArea, CardWidget, PushButton, RadioButton,
    TitleLabel, BodyLabel, SubtitleLabel, InfoBar,
    InfoBarPosition, PrimaryPushButton
)
from ui.worker import EmbedWorker


class ImageDropCard(CardWidget):
    """
    Reusable card that shows a file preview and a browse button.
    """

    def __init__(self, title: str, placeholder: str, parent=None):
        super().__init__(parent)
        self.file_path = None

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(12)

        self.title_label = SubtitleLabel(title)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.preview_label = QLabel()
        self.preview_label.setFixedSize(220, 180)
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setStyleSheet(
            "border: 2px dashed #555; border-radius: 8px; color: #888;"
        )
        self.preview_label.setText(placeholder)
        self.preview_label.setWordWrap(True)

        self.upload_btn = PushButton("Browse File")
        self.upload_btn.clicked.connect(self._open_file_dialog)

        self.file_label = BodyLabel("No file selected")
        self.file_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.title_label)
        layout.addWidget(self.preview_label, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.file_label)
        layout.addWidget(self.upload_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setFixedSize(280, 340)

    def _open_file_dialog(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select File",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.tif *.tiff);;All Files (*)"
        )
        if path:
            self.file_path = path
            short_name = os.path.basename(path)
            self.file_label.setText(short_name)
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                pixmap = pixmap.scaled(
                    220, 180,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.preview_label.setPixmap(pixmap)
                self.preview_label.setText("")

    def get_path(self):
        return self.file_path


class EmbedPage(ScrollArea):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("EmbedPage")

        self._result_image_path = None
        self._worker = None

        self.content = QWidget()
        self.setWidget(self.content)
        self.setWidgetResizable(True)

        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self.content)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(40, 30, 40, 30)

        # ── Title ────────────────────────────────────────────────────
        title = TitleLabel("Insert Watermark")
        main_layout.addWidget(title)

        desc = BodyLabel(
            "Upload a host medical image and the watermark you want to hide. "
            "Select an algorithm and click Embed."
        )
        desc.setWordWrap(True)
        main_layout.addWidget(desc)

        # ── Upload Cards ─────────────────────────────────────────────
        upload_row = QHBoxLayout()
        upload_row.setSpacing(24)

        self.host_card = ImageDropCard(
            "Host Image",
            "Browse for the\nmedical image\n(PNG, JPG, BMP...)"
        )
        self.hidden_card = ImageDropCard(
            "Watermark Image",
            "Browse for the\nwatermark to hide\n(PNG, JPG...)"
        )

        upload_row.addWidget(self.host_card)
        upload_row.addWidget(self.hidden_card)
        upload_row.addStretch()
        main_layout.addLayout(upload_row)

        # ── Algorithm Selection ──────────────────────────────────────
        algo_card = CardWidget()
        algo_layout = QVBoxLayout(algo_card)
        algo_layout.setSpacing(14)
        algo_layout.addWidget(SubtitleLabel("Select Algorithm"))

        self.algo_group = QButtonGroup(self)
        radio_row = QHBoxLayout()
        self.radio_buttons = {}

        for i, algo in enumerate(["DCT", "DFT", "DWT", "LSB"]):
            rb = RadioButton(algo)
            if i == 0:
                rb.setChecked(True)
            self.algo_group.addButton(rb, i)
            self.radio_buttons[algo] = rb
            radio_row.addWidget(rb)

        radio_row.addStretch()
        algo_layout.addLayout(radio_row)
        main_layout.addWidget(algo_card)

        # ── Embed Button ─────────────────────────────────────────────
        btn_row = QHBoxLayout()
        self.embed_btn = PrimaryPushButton("Embed Watermark")
        self.embed_btn.setFixedWidth(200)
        self.embed_btn.clicked.connect(self._run_embed)
        btn_row.addWidget(self.embed_btn)
        btn_row.addStretch()
        main_layout.addLayout(btn_row)

        # ── Result Preview ───────────────────────────────────────────
        result_card = CardWidget()
        result_layout = QVBoxLayout(result_card)
        result_layout.setSpacing(12)

        result_layout.addWidget(SubtitleLabel("Result — Watermarked Image"))

        self.result_preview = QLabel("Result will appear here after embedding")
        self.result_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_preview.setFixedHeight(250)
        self.result_preview.setStyleSheet(
            "border: 1px solid #444; border-radius: 8px; color: #888;"
        )

        self.save_btn = PushButton("Save Result Image")
        self.save_btn.setEnabled(False)
        self.save_btn.clicked.connect(self._save_result)

        result_layout.addWidget(self.result_preview)
        result_layout.addWidget(self.save_btn)
        main_layout.addWidget(result_card)

        main_layout.addStretch()

    # ── Helpers ──────────────────────────────────────────────────────

    def _get_selected_algorithm(self):
        return list(self.radio_buttons.keys())[self.algo_group.checkedId()]

    def _run_embed(self):
        host   = self.host_card.get_path()
        hidden = self.hidden_card.get_path()
        algo   = self._get_selected_algorithm()

        if not host:
            InfoBar.warning("Missing Input", "Please select a host image.",
                            parent=self, position=InfoBarPosition.TOP)
            return
        if not hidden:
            InfoBar.warning("Missing Input", "Please select the watermark image.",
                            parent=self, position=InfoBarPosition.TOP)
            return

        os.makedirs("output", exist_ok=True)
        output_path = os.path.join("output", f"watermarked_{algo}.png")

        self.embed_btn.setEnabled(False)
        self.embed_btn.setText("Processing...")

        self._worker = EmbedWorker(algo, host, hidden, output_path)
        self._worker.finished.connect(self._on_embed_done)
        self._worker.error.connect(self._on_embed_error)
        self._worker.start()

    def _on_embed_done(self, result_path: str,execution_time: float):
        self.embed_btn.setEnabled(True)
        self.embed_btn.setText("Embed Watermark")
        self._show_result(result_path)
        InfoBar.success("Done!", f"Saved to: {result_path} in {execution_time:.2f} seconds",
                        parent=self, position=InfoBarPosition.TOP, duration=4000)

    def _on_embed_error(self, error_msg: str):
        self.embed_btn.setEnabled(True)
        self.embed_btn.setText("Embed Watermark")
        InfoBar.error("Error", error_msg,
                      parent=self, position=InfoBarPosition.TOP, duration=6000)

    def _show_result(self, image_path: str):
        self._result_image_path = image_path
        pixmap = QPixmap(image_path)
        if not pixmap.isNull():
            pixmap = pixmap.scaled(
                600, 250,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.result_preview.setPixmap(pixmap)
            self.result_preview.setText("")
        self.save_btn.setEnabled(True)

    def _save_result(self):
        if not self._result_image_path:
            return
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save Watermarked Image", "watermarked_output.png",
            "Images (*.png *.jpg *.bmp)"
        )
        if save_path:
            import shutil
            shutil.copy(self._result_image_path, save_path)
            InfoBar.success("Saved", f"Saved to: {save_path}",
                            parent=self, position=InfoBarPosition.TOP, duration=3000)