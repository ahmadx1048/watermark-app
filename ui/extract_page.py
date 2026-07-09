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
from ui.worker import ExtractWorker

# Algorithms that require the original image to extract
NEEDS_ORIGINAL = {"DCT", "DFT", "DWT"}


class ExtractPage(ScrollArea):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ExtractPage")

        self._input_path    = None
        self._original_path = None
        self._worker        = None

        self.content = QWidget()
        self.setWidget(self.content)
        self.setWidgetResizable(True)

        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self.content)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(40, 30, 40, 30)

        # ── Title ────────────────────────────────────────────────────
        main_layout.addWidget(TitleLabel("Extract Watermark"))

        desc = BodyLabel(
            "Upload a previously watermarked image. "
            "For DCT, DFT and DWT you also need to provide the original image. "
            "LSB works without it."
        )
        desc.setWordWrap(True)
        main_layout.addWidget(desc)

        # ── Watermarked Image Upload ──────────────────────────────────
        wm_card = CardWidget()
        wm_layout = QHBoxLayout(wm_card)
        wm_layout.setSpacing(20)

        self.input_preview = QLabel("No image loaded")
        self.input_preview.setFixedSize(200, 160)
        self.input_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.input_preview.setStyleSheet(
            "border: 2px dashed #555; border-radius: 8px; color: #888;"
        )

        wm_info = QVBoxLayout()
        wm_info.setSpacing(8)
        self.wm_file_label = BodyLabel("No file selected")
        browse_wm_btn = PushButton("Browse Watermarked Image")
        browse_wm_btn.clicked.connect(self._browse_watermarked)
        wm_info.addWidget(SubtitleLabel("Watermarked Image"))
        wm_info.addWidget(self.wm_file_label)
        wm_info.addWidget(browse_wm_btn)
        wm_info.addStretch()

        wm_layout.addWidget(self.input_preview)
        wm_layout.addLayout(wm_info)
        wm_layout.addStretch()
        main_layout.addWidget(wm_card)

        # ── Original Image Upload (hidden for LSB) ────────────────────
        self.original_card = CardWidget()
        orig_layout = QHBoxLayout(self.original_card)
        orig_layout.setSpacing(20)

        self.original_preview = QLabel("No image loaded")
        self.original_preview.setFixedSize(200, 160)
        self.original_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.original_preview.setStyleSheet(
            "border: 2px dashed #555; border-radius: 8px; color: #888;"
        )

        orig_info = QVBoxLayout()
        orig_info.setSpacing(8)
        self.orig_file_label = BodyLabel("No file selected")
        browse_orig_btn = PushButton("Browse Original Image")
        browse_orig_btn.clicked.connect(self._browse_original)
        orig_info.addWidget(SubtitleLabel("Original Image (for verification)"))
        orig_info.addWidget(self.orig_file_label)
        orig_info.addWidget(browse_orig_btn)
        orig_info.addStretch()

        orig_layout.addWidget(self.original_preview)
        orig_layout.addLayout(orig_info)
        orig_layout.addStretch()
        main_layout.addWidget(self.original_card)   # visible by default (DCT is default)

        # ── Algorithm Selection ──────────────────────────────────────
        algo_card = CardWidget()
        algo_layout = QVBoxLayout(algo_card)
        algo_layout.setSpacing(14)
        algo_layout.addWidget(SubtitleLabel("Select Algorithm Used During Embedding"))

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

        # Connect radio change → show/hide original card
        self.algo_group.buttonClicked.connect(self._on_algo_changed)

        # ── Extract Button ───────────────────────────────────────────
        btn_row = QHBoxLayout()
        self.extract_btn = PrimaryPushButton("Extract Watermark")
        self.extract_btn.setFixedWidth(200)
        self.extract_btn.clicked.connect(self._run_extract)
        btn_row.addWidget(self.extract_btn)
        btn_row.addStretch()
        main_layout.addLayout(btn_row)

        # ── Result Preview ───────────────────────────────────────────
        result_card = CardWidget()
        result_layout = QVBoxLayout(result_card)
        result_layout.setSpacing(12)

        result_layout.addWidget(SubtitleLabel("Extracted Watermark"))

        self.result_preview = QLabel("Extracted watermark will appear here")
        self.result_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_preview.setFixedHeight(250)
        self.result_preview.setStyleSheet(
            "border: 1px solid #444; border-radius: 8px; color: #888;"
        )

        self.save_btn = PushButton("Save Extracted Watermark")
        self.save_btn.setEnabled(False)
        self.save_btn.clicked.connect(self._save_result)

        result_layout.addWidget(self.result_preview)
        result_layout.addWidget(self.save_btn)
        main_layout.addWidget(result_card)

        main_layout.addStretch()

        self._extracted_path = None

    # ── Helpers ──────────────────────────────────────────────────────

    def _get_selected_algorithm(self):
        return list(self.radio_buttons.keys())[self.algo_group.checkedId()]

    def _on_algo_changed(self, button):
        """Show the original image card only for algorithms that need it."""
        self.original_card.setVisible(button.text() in NEEDS_ORIGINAL)

    def _browse_watermarked(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Watermarked Image", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.tif *.tiff);;All Files (*)"
        )
        if path:
            self._input_path = path
            self.wm_file_label.setText(os.path.basename(path))
            self._load_preview(path, self.input_preview, 200, 160)

    def _browse_original(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Original Image", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.tif *.tiff);;All Files (*)"
        )
        if path:
            self._original_path = path
            self.orig_file_label.setText(os.path.basename(path))
            self._load_preview(path, self.original_preview, 200, 160)

    def _load_preview(self, path: str, label: QLabel, w: int, h: int):
        pixmap = QPixmap(path)
        if not pixmap.isNull():
            pixmap = pixmap.scaled(
                w, h,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            label.setPixmap(pixmap)
            label.setText("")

    def _run_extract(self):
        algo = self._get_selected_algorithm()

        if not self._input_path:
            InfoBar.warning("Missing Input", "Please select a watermarked image.",
                            parent=self, position=InfoBarPosition.TOP)
            return

        if algo in NEEDS_ORIGINAL and not self._original_path:
            InfoBar.warning(
                "Missing Input",
                f"{algo} requires the original image to extract the watermark.",
                parent=self, position=InfoBarPosition.TOP
            )
            return

        os.makedirs("output", exist_ok=True)

        self.extract_btn.setEnabled(False)
        self.extract_btn.setText("Processing...")

        self._worker = ExtractWorker(
            algorithm=algo,
            watermarked_path=self._input_path,
            original_path=self._original_path,   # None for LSB — that's fine
            output_dir="output"
        )
        self._worker.finished.connect(self._on_extract_done)
        self._worker.error.connect(self._on_extract_error)
        self._worker.start()

    def _on_extract_done(self, extracted_path: str,execution_time: float):
        self.extract_btn.setEnabled(True)
        self.extract_btn.setText("Extract Watermark")
        self._extracted_path = extracted_path
        self._load_preview(extracted_path, self.result_preview, 600, 250)
        self.save_btn.setEnabled(True)
        InfoBar.success("Done!", f"Watermark extracted successfully in {execution_time:.2f} seconds",
                        parent=self, position=InfoBarPosition.TOP, duration=4000)

    def _on_extract_error(self, error_msg: str):
        self.extract_btn.setEnabled(True)
        self.extract_btn.setText("Extract Watermark")
        InfoBar.error("Error", error_msg,
                      parent=self, position=InfoBarPosition.TOP, duration=6000)

    def _save_result(self):
        if not self._extracted_path:
            return
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save Extracted Watermark", "extracted_watermark.png",
            "Images (*.png *.jpg *.bmp)"
        )
        if save_path:
            import shutil
            shutil.copy(self._extracted_path, save_path)
            InfoBar.success("Saved", f"Saved to: {save_path}",
                            parent=self, position=InfoBarPosition.TOP, duration=3000)