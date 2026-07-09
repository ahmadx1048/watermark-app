import sys
from PyQt6.QtWidgets import QApplication

# QApplication MUST be created before any widget or UI import
app = QApplication(sys.argv)
app.setApplicationName("MedWatermark")

from ui.main_window import MainWindow

window = MainWindow()
window.show()

sys.exit(app.exec())