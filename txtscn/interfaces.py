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

from __future__ import annotations
from abc import ABC, abstractmethod

from PySide6.QtCore import Signal


class IModeProvider(ABC):
    """Provides an interface for mode providers."""

    @abstractmethod
    def get_mode(self) -> str:
        """Returns the analysis mode."""
        ...  # Should be implemented by concrete subclasses.


class IFileScanner(ABC):
    """Provides an interface for file scanning."""

    @abstractmethod
    def filter_file(self, file_path_name: str, mode: str) -> tuple[bool, str]:
        """Filters the given file and returns a tuple (is_scanning_target, file_type).

        Args:
            file_path_name (str): The path and name of the file to be filtered.
            mode (str): The scanning mode to be used.
        Returns:
            tuple[bool, str]: scanning target indicator and the file type.
        """
        ...  # Should be implemented by concrete subclasses.


class ILineScanner(ABC):
    """Provides an interface for line scanning."""

    @abstractmethod
    def scan_line(
        self, line: str, pattern: str, mode: str, ignore_case: bool, use_regex: bool
    ) -> str:
        """Scans a single line of text.

        Args:
            line (str): The line of text to be scanned.
            pattern (str): The pattern to search for in the line.
            mode (str): The analysis mode. (reserved)
            ignore_case (bool): Whether to ignore case when scanning.
            use_regex (bool): Whether to use regular expressions for scanning.
        Returns:
            str: The report text.
        """
        ...  # Should be implemented by concrete subclasses.


class IToolFactory(ABC):
    """Provides an interface for the tool factory."""

    @abstractmethod
    def create_mode_provider(self) -> IModeProvider:
        """Creates and returns a mode provider."""
        ...  # Should be implemented by concrete subclasses.

    @abstractmethod
    def create_file_scanner(self) -> IFileScanner:
        """Creates and returns a file scanner."""
        ...  # Should be implemented by concrete subclasses.

    @abstractmethod
    def create_line_scanner(self) -> ILineScanner:
        """Creates and returns a line scanner."""
        ...  # Should be implemented by concrete subclasses.


class ITextScanningService(ABC):
    """Provides an interface for the text scanning service."""

    @abstractmethod
    def register_mode_provider(self, provider: IModeProvider) -> None:
        """Registers a mode provider.

        Args:
            provider (IModeProvider): The mode provider to be registered.
        Returns:
            None
        """
        ...  # Should be implemented by concrete subclasses.

    @abstractmethod
    def register_file_scanner(self, scanner: IFileScanner) -> None:
        """Registers a file scanner.

        Args:
            scanner (IFileScanner): The file scanner to be registered.
        Returns:
            None
        """
        ...  # Should be implemented by concrete subclasses.

    @abstractmethod
    def register_line_scanner(self, file_type: str, scanner: ILineScanner) -> None:
        """Registers a line scanner for the given file type.

        Args:
            file_type (str): The type of the file for which the line scanner is registered.
            scanner (ILineScanner): The line scanner to be registered.
        Returns:
            None
        """
        ...  # Should be implemented by concrete subclasses.

    @abstractmethod
    def scan_files(
        self,
        root_path: str,
        pattern: str,
        ignore_case: bool,
        use_regex: bool,
        new_file_signal: Signal,
        line_scanned_signal: Signal,
        message_signal: Signal,
        progress_signal: Signal,
    ) -> None:
        """Scans all files under the given root path recursively using the specified mode.

        Args:
            root_path (str): The root path under which files are to be scanned.
            pattern (str): The pattern to search for in the files.
            ignore_case (bool): Whether to ignore case when searching.
            use_regex (bool): Whether to use regex for searching.
            new_file_signal (Signal[str, str]): Indicates a new file scan (file name, path).
            line_scanned_signal (Signal[int, str]): Indicates a line has been scanned (line number, report).
            message_signal (Signal[str]): The signal to emit messages during scanning.
            progress_signal (Signal[int]): The signal to emit progress updates during scanning.
        Returns:
            None
        """
        ...  # Should be implemented by concrete subclasses.
