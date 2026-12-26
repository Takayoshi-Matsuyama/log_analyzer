# Copyright 2026 Takayoshi Matsuyama
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from PySide6.QtWidgets import (
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class MessageWindow(QMainWindow):
    """Represents a message window for displaying messages."""

    def __init__(self, message: str, parent=None):
        """Initializes the message window with the given message.

        Args:
            message (str): The message to display in the window.
            parent (QWidget, optional): The parent widget. Defaults to None.
        """
        super().__init__(parent)
        self.setWindowTitle("Text Scanner")
        self.resize(400, 300)

        # --- Message Display ---
        message_label = QLabel(message, self)

        # --- OK Button ---
        ok_button = QPushButton("OK", self)
        ok_button.clicked.connect(self.close)

        # --- Layout ---
        layout = QVBoxLayout()
        layout.addWidget(message_label)
        layout.addWidget(ok_button)

        central_widget = QWidget(self)
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)


def message_main():
    """Runs the message window as a standalone application."""
    import sys
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    window = MessageWindow("This is a test message.")
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    message_main()
