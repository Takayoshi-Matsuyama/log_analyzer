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

from dataclasses import dataclass

from pathlib import Path

from PySide6.QtCore import QRunnable, QThreadPool, QObject, Signal, Slot
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLineEdit,
    QProgressBar,
    QMainWindow,
    QPushButton,
    QStatusBar,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


from txtscn.interfaces import ITextScanningService


@dataclass
class TextEditFileInfo:
    """Represents information about a file."""

    file_path_name: str
    start_line: int
    end_line: int


class WorkerSignals(QObject):
    """Represents the signals available for a worker thread."""

    # Signal to indicate that scanning a new file has started (file name, path)
    new_file_signal = Signal(str, str)
    # Signal to indicate a line has been scanned (zero-based line index, report message)
    line_scanned_signal = Signal(int, str)

    # Signal to indicate a message from the worker
    message_signal = Signal(str)
    # Signal to indicate progress percentage
    progress_signal = Signal(int)
    # Signal to indicate the worker has finished
    finished_signal = Signal()


class Worker(QRunnable):
    """Worker class for executing concurrent tasks."""

    def __init__(self, scanning_service: ITextScanningService, directory_path: str):
        super().__init__()
        self.scanning_service = scanning_service
        self.directory_path = directory_path
        self.signals = WorkerSignals()

    @Slot()
    def run(self):
        """Runs the concurrent task."""
        # print("Starting concurrent task....")
        # self.signals.message_signal.emit("Starting concurrent task....")

        if not self.directory_path:
            print("No directory selected!")
            self.signals.message_signal.emit("No directory selected!")
            return

        self.scanning_service.scan_files(
            self.directory_path,
            self.signals.new_file_signal,
            self.signals.line_scanned_signal,
            self.signals.message_signal,
            self.signals.progress_signal,
        )

        print("Concurrent task finished.")
        self.signals.message_signal.emit("Concurrent task finished.")
        self.signals.finished_signal.emit()


class OutputTextEdit(QTextEdit):
    """Custom QTextEdit with additional functionality."""

    def __init__(self, parent=None, main_window=None):
        super().__init__(parent)
        self.main_window = main_window

    def contextMenuEvent(self, event) -> None:
        """Handles the context menu event for the custom text edit."""
        # Create the standard context menu
        context_menu = self.createStandardContextMenu(event.pos())

        # Add custom actions to the context menu
        context_menu.addSeparator()
        show_file_content_action = context_menu.addAction(
            "Show File Content", self.show_file_content
        )
        context_menu.addSeparator()
        clear_action = context_menu.addAction("Clear", self.clear_content)

        # Disable if there is no text
        isNotEmpty = not self.document().isEmpty()
        show_file_content_action.setEnabled(isNotEmpty)
        clear_action.setEnabled(isNotEmpty)

        # Show the context menu
        context_menu.exec(event.globalPos())

        # Delete the context menu after it is used
        context_menu.deleteLater()

    def clear_content(self):
        """Clears the content of the text edit."""
        self.clear()
        if self.main_window:
            self.main_window.clear_file_info()

    def show_file_content(self):
        """Shows the content of the file in the log output text edit."""
        cursor = self.textCursor()
        print(f"{type(cursor)}=")  # class 'PySide6.QtGui.QTextCursor'
        # Get the current line index (0-based, first line is 0)
        line_index = cursor.blockNumber()
        print(
            f"{type(self.main_window)=}"
        )  # type(self.main_window)=<class 'txtscn.main_window.MainWindow'>

        file_info = None
        for info in self.main_window._file_info_list:
            if info.start_line <= line_index <= info.end_line:
                file_info = info
                with open(file_info.file_path_name, "r") as f:
                    lines = f.readlines()
                    self.main_window.file_content_text_edit.append("".join(lines))
                break

        if not file_info:
            self.main_window.file_content_text_edit.append(
                f"No file info found for line index: {line_index}"
            )

        ...


class MainWindow(QMainWindow):
    """Represents the main window of the application."""

    def __init__(self, scanning_service: ITextScanningService):
        """Initializes the main window.

        Args:
            scanning_service (ITextScanningService): The scanning service to be used by the main window.
        """
        super().__init__()
        self.scanning_service = scanning_service
        self.thread_pool = QThreadPool()

        # Mapping Info: Source files and range of output line numbers
        self._file_info_list: list[TextEditFileInfo] = []

        self.setWindowTitle("Log Analyzer")
        self.resize(800, 600)

        # --- Status Bar ---
        status_bar = QStatusBar(self)
        status_bar.showMessage("Ready")
        self.setStatusBar(status_bar)

        # --- Line Edit (Directory Path) ---
        self.directory_path_line_edit = QLineEdit(self)
        self.directory_path_line_edit.setPlaceholderText(
            "Select a root directory to scan"
        )
        self.directory_path_line_edit.setReadOnly(True)

        # --- Button (Select Directory) ---
        select_directory_button = QPushButton("Select Directory")
        select_directory_button.clicked.connect(self.on_select_directory_button_clicked)

        # --- Button (Start Scan) ---
        start_scan_button = QPushButton("Start Scan")
        start_scan_button.clicked.connect(self.on_start_scan_button_clicked)

        # --- Text Edit (Log Output) ---
        self.log_output_text_edit = OutputTextEdit(self, main_window=self)
        self.log_output_text_edit.setReadOnly(True)

        # --- Text Edit (File Content) ---
        self.file_content_text_edit = QTextEdit(self)
        self.file_content_text_edit.setReadOnly(True)

        # --- Progress Bar ---
        self.progress_bar = QProgressBar(self)

        # --- Layout ---
        path_hbox_layout = QHBoxLayout()
        path_hbox_widget = QWidget()
        path_hbox_widget.setLayout(path_hbox_layout)
        path_hbox_layout.addWidget(self.directory_path_line_edit)
        path_hbox_layout.addWidget(select_directory_button)

        output_hbox_layout = QHBoxLayout()
        output_hbox_widget = QWidget()
        output_hbox_widget.setLayout(output_hbox_layout)
        output_hbox_layout.addWidget(self.log_output_text_edit)
        output_hbox_layout.addWidget(self.file_content_text_edit)

        vbox_layout = QVBoxLayout()
        vbox_widget = QWidget()
        vbox_widget.setLayout(vbox_layout)
        vbox_layout.addWidget(path_hbox_widget)
        vbox_layout.addWidget(start_scan_button)
        vbox_layout.addWidget(output_hbox_widget)
        vbox_layout.addWidget(self.progress_bar)

        self.setCentralWidget(vbox_widget)

    def clear_file_info(self):
        """Clears the stored file information."""
        self._file_info_list.clear()

    def on_select_directory_button_clicked(self):
        """Handles the select directory button click event."""
        print("Select Directory button clicked!")

        # --- Select the root directory to scan.---
        directory_name = QFileDialog.getExistingDirectory(self, "Select Directory", "")
        print(f"Selected folder: {directory_name}")
        if directory_name:
            self.directory_path_line_edit.setText(directory_name)

    def on_start_scan_button_clicked(self):
        """Handles the start scan button click event."""
        print("Start Scan button clicked!")

        cursor_index = self.log_output_text_edit.textCursor().blockNumber()
        print(f"{cursor_index=}: on_start_scan_button_clicked")

        directory_path = self.directory_path_line_edit.text()
        if not directory_path:
            print("No directory selected!")
            return

        # Reset the progress bar before starting a new scan.
        self.progress_bar.setValue(0)

        # Prepare a concurrent worker to scan files.
        worker = Worker(self.scanning_service, directory_path)
        worker.signals.new_file_signal.connect(self.on_new_file)
        worker.signals.line_scanned_signal.connect(self.on_line_scanned)
        worker.signals.message_signal.connect(self.on_message)
        worker.signals.progress_signal.connect(self.progress_bar.setValue)
        worker.signals.finished_signal.connect(self.worker_finished)

        # ===== TEST =====
        cursor_index = self.file_content_text_edit.textCursor().blockNumber()
        print(f"{cursor_index=}: on_start_scan_button_clicked")

        cursor_index = self.file_content_text_edit.textCursor().blockNumber()
        test_message = f"{cursor_index=}: Test message 0"
        self.file_content_text_edit.append(test_message)
        print(test_message)

        cursor_index = self.file_content_text_edit.textCursor().blockNumber()
        test_message = f"{cursor_index=}: Test message 1"
        self.file_content_text_edit.append(test_message)
        print(test_message)

        cursor_index = self.file_content_text_edit.textCursor().blockNumber()
        test_message = f"{cursor_index=}: Test message 2"
        self.file_content_text_edit.append(test_message)
        print(test_message)

        cursor_index = self.file_content_text_edit.textCursor().blockNumber()
        test_message = f"{cursor_index=}: Test message 3"
        self.file_content_text_edit.append(test_message)
        print(test_message)

        # Start concurrent scanning.
        self.thread_pool.start(worker)

    def on_new_file(self, file_name: str, file_path: str):
        """Handles the new file signal.

        Args:
            file_name (str): The name of the new file.
            file_path (str): The path to the new file.
        """
        cursor_index = self.log_output_text_edit.textCursor().blockNumber()
        # self.log_output_text_edit.append(f"{file_name} - {file_path}")

        # Store the file information with TextEdit line indices.
        file_path_name = str(Path(file_path) / file_name)
        self._file_info_list.append(
            TextEditFileInfo(file_path_name, cursor_index, cursor_index)
        )
        print(f"{cursor_index=} : {file_path_name}")

    def on_line_scanned(self, line_index: int, report_message: str):
        """Handles the line scanned signal.

        Args:
            line_index (int): The zero-based index of the scanned line.
            report_message (str): The report message for the scanned line.
        """
        cursor_index = self.log_output_text_edit.textCursor().blockNumber()
        line_number = line_index + 1
        self.log_output_text_edit.append(f"{line_number}: {report_message}")
        # Update the file information with the scanned line number.
        # From the scanning order, we assume the last file in the list is the one being scanned.
        file_info = self._file_info_list[-1] if self._file_info_list else None
        if file_info:
            file_info.end_line = cursor_index
            print(f"{cursor_index=} : {line_number}: {report_message}")

    def on_message(self, message: str):
        """Handles the message signal.

        Args:
            message (str): The message to be logged.
        """
        cursor_index = self.log_output_text_edit.textCursor().blockNumber()
        # self.log_output_text_edit.append(message)
        print(f"{cursor_index=} : {message}")

    def worker_finished(self):
        """Handles the worker finished signal."""
        print("Worker finished.")
        self.log_output_text_edit.append("Worker finished.")
