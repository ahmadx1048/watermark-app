from PyQt6.QtCore import QThread, pyqtSignal


class EmbedWorker(QThread):
    """
    Runs embed() in a background thread so the UI stays responsive.
    Signals fire back on the main thread — safe to update widgets there.
    """

    finished = pyqtSignal(str, float)   # output image path
    error    = pyqtSignal(str)   # error message

    def __init__(self, algorithm, host_path, watermark_path, output_path, alpha=None):
        super().__init__()
        self.algorithm      = algorithm
        self.host_path      = host_path
        self.watermark_path = watermark_path
        self.output_path    = output_path
        self.alpha          = alpha

    def run(self):
        try:
            from backend.watermark_api import embed
            result, execution_time = embed(
                self.algorithm,
                self.host_path,
                self.watermark_path,
                self.output_path,
                self.alpha
            )
            self.finished.emit(result, execution_time)
        except Exception as e:
            self.error.emit(str(e))


class ExtractWorker(QThread):
    """
    Runs extract() in a background thread.
    """

    finished = pyqtSignal(str, float)   # extracted watermark path
    error    = pyqtSignal(str)   # error message

    def __init__(self, algorithm, watermarked_path,
                 original_path=None, output_dir="output", alpha=None):
        super().__init__()
        self.algorithm        = algorithm
        self.watermarked_path = watermarked_path
        self.original_path    = original_path
        self.output_dir       = output_dir
        self.alpha            = alpha

    def run(self):
        try:
            from backend.watermark_api import extract
            result, execution_time = extract(
                self.algorithm,
                self.watermarked_path,
                self.original_path,
                self.output_dir,
                self.alpha
            )
            self.finished.emit(result, execution_time)
        except Exception as e:
            self.error.emit(str(e))