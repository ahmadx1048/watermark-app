from qfluentwidgets import FluentWindow, FluentIcon, setTheme, Theme
from ui.embed_page import EmbedPage
from ui.extract_page import ExtractPage


class MainWindow(FluentWindow):

    def __init__(self):
        super().__init__()                          # ALWAYS first

        setTheme(Theme.DARK)                        # safe after super().__init__()
        self.setWindowTitle("Medical Image Watermarking")
        self.resize(1100, 750)

        self.embed_page   = EmbedPage(self)
        self.extract_page = ExtractPage(self)

        self._init_navigation()

    def _init_navigation(self):
        self.addSubInterface(
            self.embed_page,
            FluentIcon.EMBED,
            "Insert Watermark",
        )
        self.addSubInterface(
            self.extract_page,
            FluentIcon.SEARCH,
            "Extract Watermark",
        )
        self.navigationInterface.setCurrentItem(
            self.embed_page.objectName()
        )