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
        # Implement the default line scanning logic here
        if use_regex:
            flags = re.IGNORECASE if ignore_case else 0
            if re.search(pattern, line, flags):
                return line.rstrip("\r\n")
            else:
                return ""
        else:
            if ignore_case:
                subject_pattern = pattern.upper()
                subject_line = line.upper()
            else:
                subject_pattern = pattern
                subject_line = line

            if subject_pattern in subject_line:
                # Remove newline characters from the line and return it.
                return line.rstrip("\r\n")
            else:
                return ""
