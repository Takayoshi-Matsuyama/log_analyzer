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

from PySide6.QtWidgets import QMessageBox


def try_question_message_box(title: str, message: str) -> bool:
    """Displays a question message box and returns True if the user clicks 'Yes'.

    Args:
        title (str): The title of the message box.
        message (str): The message to display in the message box.

    Returns:
        bool: True if the user clicks 'Yes', False otherwise.
    """
    msg_box = QMessageBox()
    msg_box.setWindowTitle(title)
    msg_box.setText(message)
    msg_box.setIcon(QMessageBox.Question)
    msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)

    result = msg_box.exec()

    return result == QMessageBox.Yes


def main():
    import sys
    from PySide6.QtWidgets import QApplication

    # Not call QApplication.exec() here (not start the event loop),
    # because we want to exit the application after the message box is closed.
    QApplication(sys.argv)

    result = try_question_message_box("Confirmation", "Do you want to proceed?")
    print(f"User clicked {'Yes' if result else 'No'}")

    sys.exit(0)


if __name__ == "__main__":
    main()
