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

import os
import subprocess
from pathlib import Path

from PySide6.QtCore import QRunnable, Qt, QThreadPool, QObject, Signal, Slot
from PySide6.QtGui import QTextCharFormat, QColor, QTextCursor, QTextDocument
from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QSpinBox,
    QLineEdit,
    QProgressBar,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QStatusBar,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


from txtscn.interfaces import ITextScanningService
from txtscn.setting_manager import SettingManager
from txtscn.sub_window import SubWindow


class TextEditFileInfo:
    """Represents information about a file."""

    def __init__(self, file_path_name: str, start_line_idx: int, end_line_idx: int):
        self.file_path_name = file_path_name
        self.start_e_line_idx = start_line_idx
        self.end_e_line_idx = end_line_idx
        # Mapping from log_output_text_edit line index to the source line index
        self.line_dict: dict[int, int] = {}


class WorkerSignals(QObject):
    """Represents the signals available for a worker thread."""

    # Signal to indicate that scanning a new file has started (file name, path)
    new_file_signal = Signal(str, str)
    # Signal to indicate a line has been scanned
    # (zero-based line index, report message, matched strings)
    line_scanned_signal = Signal(int, str, list)

    # Signal to indicate a message from the worker
    message_signal = Signal(str)
    # Signal to indicate progress percentage
    progress_signal = Signal(int)
    # Signal to indicate the worker has finished
    finished_signal = Signal()


class Worker(QRunnable):
    """Worker class for executing concurrent tasks."""

    def __init__(
        self,
        scanning_service: ITextScanningService,
        directory_path: str,
        pattern: str,
        ignore_case: bool,
    ):
        super().__init__()
        self.scanning_service = scanning_service
        self.directory_path = directory_path
        self.pattern = pattern
        self.ignore_case = ignore_case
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

        # Damp scanning settings
        print(f"{self.pattern=}")
        print(f"{self.ignore_case=}")

        self.scanning_service.scan_files(
            self.directory_path,
            self.pattern,
            self.ignore_case,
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

        # Check if the document is not empty
        isNotEmpty = not self.document().isEmpty()

        # === "Show File Content" ===
        context_menu.addSeparator()
        show_file_content_action = context_menu.addAction(
            "Show File Content", lambda: self.show_file_content(event.pos())
        )

        # === "Open with Another Editor" ===
        open_with_another_editor_action = context_menu.addAction(
            "Open with Another Editor",
            lambda: self.open_with_another_editor(event.pos()),
        )
        open_with_another_editor_action.setEnabled(isNotEmpty)

        # === "Clear" ===
        context_menu.addSeparator()
        clear_action = context_menu.addAction("Clear", self.clear_content)

        show_file_content_action.setEnabled(isNotEmpty)
        clear_action.setEnabled(isNotEmpty)

        # === "Open File Location" ===
        open_file_location_action = context_menu.addAction(
            "Open File Location", lambda: self.open_file_location(event.pos())
        )

        # Disable if there is no text
        open_file_location_action.setEnabled(isNotEmpty)

        # Show the context menu
        context_menu.exec(event.globalPos())

        # Delete the context menu after it is used
        context_menu.deleteLater()

    def clear_content(self):
        """Clears the content of the text edit."""
        self.clear()
        if self.main_window:
            self.main_window.clear_file_info()

    def show_file_content(self, pos):
        """Shows the content of the file in the log output text edit."""

        # Get the current line index (0-based)
        cursor = self.cursorForPosition(pos)
        e_line_index = cursor.blockNumber()

        # Find the file info corresponding to the current line index
        file_info = next(
            (
                info
                for info in self.main_window._file_info_list
                if info.start_e_line_idx <= e_line_index <= info.end_e_line_idx
            ),
            None,
        )

        if file_info is None:
            self.main_window.file_content_text_edit.append(
                f"No file info found for line index: {e_line_index}"
            )
            return

        # Damp the current line text
        print(f"{cursor.block().text()=}")
        # Damp the file info
        print(f"{file_info.file_path_name=}")
        print(f"{file_info.start_e_line_idx=}")
        print(f"{file_info.end_e_line_idx=}")
        print(f"{file_info.line_dict[e_line_index]=}")
        # Damp the SpinBox value
        print(f"{self.main_window.preceding_line_num_spin_box.value()=}")
        print(f"{self.main_window.succeeding_line_num_spin_box.value()=}")

        # Calculate line range of the file
        preceding_f_line_num = self.main_window.preceding_line_num_spin_box.value()
        succeeding_f_line_num = self.main_window.succeeding_line_num_spin_box.value()
        center_f_line_index = file_info.line_dict[e_line_index]
        start_f_line_index = max(center_f_line_index - preceding_f_line_num, 0)
        end_f_line_index = center_f_line_index + succeeding_f_line_num

        # Display the file path and name
        self.main_window.file_content_text_edit.append("---------------")
        self.main_window.file_content_text_edit.append(file_info.file_path_name)
        self.main_window.file_content_text_edit.append("---------------")

        # Display the file content
        f_line_idx = 0
        with open(file_info.file_path_name, "r") as f:
            for line in f:
                # File line number (1-based)
                f_line_num = f_line_idx + 1

                # Display only the lines within the specified range
                if start_f_line_index <= f_line_idx <= end_f_line_index:
                    self.main_window.file_content_text_edit.append(
                        f"{f_line_num}: {line.rstrip("\r\n")}"  # Remove redundant line endings
                    )

                f_line_idx += 1

    def open_with_another_editor(self, pos):
        """Opens the current line's file with another editor."""

        # Get the current line index (0-based)
        cursor = self.cursorForPosition(pos)
        e_line_index = cursor.blockNumber()

        file_info = next(
            (
                info
                for info in self.main_window._file_info_list
                if info.start_e_line_idx <= e_line_index <= info.end_e_line_idx
            ),
            None,
        )

        if file_info is None:
            self.main_window.file_content_text_edit.append(
                f"No file info found for line index: {e_line_index}"
            )
            return

        editor_path = "notepad"  # Default editor
        if hasattr(self.main_window, "setting_manager"):
            editor_path = self.main_window.setting_manager.editor_path
        else:
            editor_path = "notepad"  # Fallback to default editor if setting manager is not available

        if os.path.exists(file_info.file_path_name):
            if os.name == "nt":  # Windows
                subprocess.run([editor_path, file_info.file_path_name])
            elif os.name == "posix":  # Linux/Unix
                subprocess.run(["xdg-open", file_info.file_path_name])
        else:
            self.main_window.file_content_text_edit.append(
                f"File does not exist: {file_info.file_path_name}"
            )

    def open_file_location(self, pos):
        """Opens the file location of the current line in the file explorer."""

        # Get the current line index (0-based)
        cursor = self.cursorForPosition(pos)
        e_line_index = cursor.blockNumber()

        file_info = next(
            (
                info
                for info in self.main_window._file_info_list
                if info.start_e_line_idx <= e_line_index <= info.end_e_line_idx
            ),
            None,
        )

        if file_info is None:
            self.main_window.file_content_text_edit.append(
                f"No file info found for line index: {e_line_index}"
            )
            return

        folder_path = os.path.dirname(file_info.file_path_name)
        if os.path.exists(folder_path):
            if os.name == "nt":  # Windows
                subprocess.run(["explorer", folder_path])
            elif os.name == "posix":  # Linux/Unix
                subprocess.run(["xdg-open", folder_path])
        else:
            self.main_window.file_content_text_edit.append(
                f"Folder does not exist: {folder_path}"
            )


class FileContentTextEdit(QTextEdit):
    def __init__(self, parent=None, main_window=None):
        super().__init__(parent)
        self.main_window = main_window

    def contextMenuEvent(self, event):
        # Create the standard context menu
        context_menu = self.createStandardContextMenu()
        # Add custom actions to the context menu
        context_menu.addSeparator()
        context_menu.addAction("Clear", self.clear)
        # Show the context menu at the cursor position
        context_menu.exec_(event.globalPos())


class MainWindow(QMainWindow):
    """Represents the main window of the application."""

    def __init__(
        self,
        subtitle: str,
        setting_manager: SettingManager,
        scanning_service: ITextScanningService,
    ):
        """Initializes the main window.

        Args:
            subtitle (str): The subtitle to be displayed in the window title.
            setting_manager (SettingManager): The setting manager to be used by the main window.
            scanning_service (ITextScanningService): The scanning service to be used by the main window.
        """
        super().__init__()
        self.setting_manager = setting_manager
        self.scanning_service = scanning_service
        self.thread_pool = QThreadPool()

        # Mapping Info: Source files and range of output line numbers
        self._file_info_list: list[TextEditFileInfo] = []

        window_title = f"Text Scanner ({subtitle})"
        self.setWindowTitle(window_title)
        self.resize(800, 600)

        # --- Status Bar ---
        status_bar = QStatusBar(self)
        status_bar.showMessage("Ready")
        self.setStatusBar(status_bar)

        # --- Line Edit (Directory Path) ---
        directory_path_label = QLabel("Root Folder:", self)
        self.directory_path_line_edit = QLineEdit(self)
        self.directory_path_line_edit.setPlaceholderText(
            "Select a root directory to scan"
        )
        self.directory_path_line_edit.setReadOnly(True)

        # --- Button (Select Directory) ---
        select_directory_button = QPushButton("Select")
        select_directory_button.clicked.connect(self.on_select_directory_button_clicked)

        # --- Searching Settings ---
        searching_pattern_label = QLabel("Regex:", self)
        self.search_pattern_line_edit = QLineEdit(self)
        self.search_pattern_line_edit.setPlaceholderText("Enter search pattern")

        self.ignore_case_checkbox = QCheckBox("Ignore Case", self)

        self.show_tips_button = QPushButton("Show Tips", self)
        self.show_tips_button.clicked.connect(self.on_show_tips_button_clicked)

        # --- Button (Start Scan) ---
        start_scan_button = QPushButton("Start Scan")
        start_scan_button.clicked.connect(self.on_start_scan_button_clicked)

        # --- Text Edit (Log Output) ---
        log_output_label = QLabel("Scan Result:", self)
        self.log_output_text_edit = OutputTextEdit(self, main_window=self)
        self.log_output_text_edit.setReadOnly(True)

        # --- Text Edit (File Content) ---
        file_content_label = QLabel("Quick File Viewer:", self)
        self.file_content_text_edit = FileContentTextEdit(self)
        self.file_content_text_edit.setReadOnly(True)

        # --- File Extraction Settings ---
        # preceding line num
        preceding_line_num_label = QLabel("Preceding Line Num:", self)
        self.preceding_line_num_spin_box = QSpinBox(self)
        self.preceding_line_num_spin_box.setMinimum(3)
        self.preceding_line_num_spin_box.setMaximum(100)

        # succeeding line num
        succeeding_line_num_label = QLabel("Succeeding Line Num:", self)
        self.succeeding_line_num_spin_box = QSpinBox(self)
        self.succeeding_line_num_spin_box.setMinimum(3)
        self.succeeding_line_num_spin_box.setMaximum(100)

        # --- Progress Bar ---
        self.progress_bar = QProgressBar(self)

        # --- Layout ---
        path_hbox_layout = QHBoxLayout()
        path_hbox_widget = QWidget()
        path_hbox_widget.setLayout(path_hbox_layout)
        path_hbox_layout.addWidget(directory_path_label)
        path_hbox_layout.addWidget(self.directory_path_line_edit)
        path_hbox_layout.addWidget(select_directory_button)

        search_hbox_layout = QHBoxLayout()
        search_hbox_widget = QWidget()
        search_hbox_widget.setLayout(search_hbox_layout)
        search_hbox_layout.addWidget(searching_pattern_label)
        search_hbox_layout.addWidget(self.search_pattern_line_edit)
        search_hbox_layout.addWidget(self.ignore_case_checkbox)
        search_hbox_layout.addWidget(self.show_tips_button)

        output_vbox_layout = QVBoxLayout()
        output_vbox_widget = QWidget()
        output_vbox_widget.setLayout(output_vbox_layout)
        output_vbox_layout.addWidget(log_output_label)
        output_vbox_layout.addWidget(self.log_output_text_edit)

        file_extraction_hbox_layout = QHBoxLayout()
        file_extraction_hbox_widget = QWidget()
        file_extraction_hbox_widget.setLayout(file_extraction_hbox_layout)
        file_extraction_hbox_layout.addWidget(preceding_line_num_label)
        file_extraction_hbox_layout.addWidget(self.preceding_line_num_spin_box)
        file_extraction_hbox_layout.addWidget(succeeding_line_num_label)
        file_extraction_hbox_layout.addWidget(self.succeeding_line_num_spin_box)

        file_content_vbox_layout = QVBoxLayout()
        file_content_vbox_widget = QWidget()
        file_content_vbox_widget.setLayout(file_content_vbox_layout)
        file_content_vbox_layout.addWidget(file_content_label)
        file_content_vbox_layout.addWidget(file_extraction_hbox_widget)
        file_content_vbox_layout.addWidget(self.file_content_text_edit)

        text_edit_splitter = QSplitter(Qt.Horizontal)
        text_edit_splitter.setSizePolicy(
            QSizePolicy.Policy.Expanding,  # Horizontal
            QSizePolicy.Policy.Expanding,  # Vertical
        )
        text_edit_splitter.addWidget(output_vbox_widget)
        text_edit_splitter.addWidget(file_content_vbox_widget)

        vbox_layout = QVBoxLayout()
        vbox_widget = QWidget()
        vbox_widget.setLayout(vbox_layout)
        vbox_layout.addWidget(path_hbox_widget)
        vbox_layout.addWidget(search_hbox_widget)
        vbox_layout.addWidget(start_scan_button)
        vbox_layout.addWidget(
            text_edit_splitter, 1
        )  # 1: Give the splitter a stretch factor to expand with the window.
        vbox_layout.addWidget(self.progress_bar)

        self.setCentralWidget(vbox_widget)

        # Initialize the text highlight format for search results.
        self._text_highlight_fmt = QTextCharFormat()
        self._text_highlight_fmt.setForeground(QColor("red"))
        self._text_highlight_fmt.setBackground(QColor("#f9e12b"))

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

    def on_show_tips_button_clicked(self):
        """Handles the show tips button click event."""
        print("Show Tips button clicked!")
        sub_window = SubWindow(self)
        sub_window.show()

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
        worker = Worker(
            self.scanning_service,
            directory_path,
            self.search_pattern_line_edit.text(),
            self.ignore_case_checkbox.isChecked(),
        )
        worker.signals.new_file_signal.connect(self.on_new_file)
        worker.signals.line_scanned_signal.connect(self.on_line_scanned)
        worker.signals.message_signal.connect(self.on_message)
        worker.signals.progress_signal.connect(self.progress_bar.setValue)
        worker.signals.finished_signal.connect(self.worker_finished)

        # Start concurrent scanning.
        self.thread_pool.start(worker)

    def on_new_file(self, file_name: str, file_path: str):
        """Handles the new file signal.

        Args:
            file_name (str): The name of the new file.
            file_path (str): The path to the new file.
        """
        # Append method creates a new block, so we get the cursor index after appending.
        self.log_output_text_edit.append(f"{file_name} - {file_path}")
        cursor_index = self.log_output_text_edit.textCursor().blockNumber()

        # Store the file information with TextEdit line indices.
        file_path_name = str(Path(file_path) / file_name)
        self._file_info_list.append(
            TextEditFileInfo(
                file_path_name, start_line_idx=cursor_index, end_line_idx=cursor_index
            )
        )
        print(f"{cursor_index=} : {file_path_name}")

    def on_line_scanned(
        self, src_line_idx: int, report_message: str, matched_strings: list
    ):
        """Handles the line scanned signal. Shows the report message highlighting the matched keywords.

        Args:
            src_line_idx (int): The zero-based index of the scanned line.
            report_message (str): The report message for the scanned line.
            matched_strings (list): The list of matched strings for the scanned line.
        """

        # Convert the zero-based source line index to a one-based line number for display.
        src_line_num = src_line_idx + 1
        prefix = f"{src_line_num}: "

        # Append the report message to the text edit.
        self.log_output_text_edit.append(f"{prefix}{report_message}")

        # Get the block that was just appended.
        doc = self.log_output_text_edit.document()
        target_block = doc.lastBlock()
        cursor_index = target_block.blockNumber()

        # Highlight the matched strings within the appended block.
        if matched_strings:
            # Skip the line number prefix so numbers like "1" don't highlight the line number itself.
            search_start_pos = target_block.position() + len(prefix)

            for matched in set(matched_strings):
                if not matched:
                    continue

                search_cursor = QTextCursor(doc)
                search_cursor.setPosition(search_start_pos)

                while True:
                    # QTextDocument.find() will search for the matched string
                    # starting from the search cursor.
                    # And returns a cursor with the match selected,
                    # which allows us to apply formatting to it.
                    # https://doc.qt.io/qtforpython-6/PySide6/QtGui/QTextDocument.html
                    found_cursor = doc.find(
                        matched,
                        search_cursor,
                        QTextDocument.FindFlag.FindCaseSensitively,
                    )
                    if (
                        found_cursor.isNull()
                        or found_cursor.blockNumber() != cursor_index
                    ):
                        break

                    # Apply the formatting to the found text.
                    found_cursor.mergeCharFormat(self._text_highlight_fmt)
                    search_cursor = found_cursor

        # Update the cursor index after appending the report message.
        cursor_index = self.log_output_text_edit.textCursor().blockNumber()

        # Update the file information with the scanned line number.
        # From the scanning order, we assume the last file in the list is the one being scanned.
        file_info = self._file_info_list[-1] if self._file_info_list else None
        if file_info:
            file_info.end_e_line_idx = cursor_index
            file_info.line_dict[cursor_index] = src_line_idx
            print(f"{cursor_index=} : {src_line_num}: {report_message}")

    def on_message(self, message: str):
        """Handles the message signal.

        Args:
            message (str): The message to be logged.
        """
        self.log_output_text_edit.append(message)

    def worker_finished(self):
        """Handles the worker finished signal."""
        print("Worker finished.")
        self.log_output_text_edit.append("Worker finished.")
