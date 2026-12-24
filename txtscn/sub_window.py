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
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class SubWindow(QMainWindow):
    """Represents a sub window for displaying additional content."""

    def __init__(self, parent=None):
        """Initializes the sub window with an optional parent widget."""

        super().__init__(parent)
        self.setWindowTitle("Sub Window")
        self.resize(600, 400)

        # --- Regex Tips ----
        regex_tips_label = QLabel("Regex Tips:", self)

        regex_tips_text_edit = QTextEdit(self)
        regex_tips_text_edit.setReadOnly(True)
        regex_tips_text_edit.setPlainText(
            "Here are some tips for using regular expressions:\n"
            "1. Use `.` to match any character.\n"
            "2. Use `*` to match zero or more occurrences.\n"
            "3. Use `+` to match one or more occurrences.\n"
            "4. Use `?` to match zero or one occurrence.\n"
            "5. Use `\\d` to match any digit.\n"
            "6. Use `\\w` to match any word character.\n"
            "7. Use `^` to match the start of a line.\n"
            "8. Use `$` to match the end of a line.\n"
        )

        # --- Layout ---
        layout = QVBoxLayout()
        layout.addWidget(regex_tips_label)
        layout.addWidget(regex_tips_text_edit)

        central_widget = QWidget(self)
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)


def submain():
    """Runs the sub window as a standalone application."""
    from PySide6.QtWidgets import QApplication
    import sys

    app = QApplication(sys.argv)
    window = SubWindow()
    window.show()
    sys.exit(app.exec())


# Entry point for testing the sub window
if __name__ == "__main__":
    submain()
