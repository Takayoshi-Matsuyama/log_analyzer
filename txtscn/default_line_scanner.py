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

import re

from txtscn.interfaces import ILineScanner


class DefaultLineScanner(ILineScanner):
    """Represents the default line scanner implementation."""

    def scan_line(
        self, line: str, pattern: str, mode: str, ignore_case: bool
    ) -> tuple[str, list]:
        """Scans a single line of text (regular expression is used by default).

        Args:
            line (str): The line of text to be scanned.
            pattern (str): The pattern to search for in the line.
            mode (str): The analysis mode. (reserved)
            ignore_case (bool): Whether to ignore case when scanning.
        Returns:
            str: The report text.
            list: The list of matched keywords.
        """
        flags = re.IGNORECASE if ignore_case else 0

        matched_strings = re.findall(pattern, line, flags)

        if matched_strings:
            return line.rstrip("\r\n"), matched_strings
        else:
            return "", []
