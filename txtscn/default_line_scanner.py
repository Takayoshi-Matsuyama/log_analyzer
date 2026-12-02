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

from txtscn.interfaces import ILineScanner


class DefaultLineScanner(ILineScanner):
    """Represents the default line scanner implementation."""

    def scan_line(self, line: str, mode: str) -> str:
        """Scans a single line of text.

        Args:
            line (str): The line of text to be scanned.
            mode (str): The analysis mode.
        Returns:
            str: The report text.
        """
        # Implement the default line scanning logic here
        upper_line = line.upper()
        if "ERROR" in upper_line or "CRITICAL" in upper_line:
            # Remove newline characters from the line and return it.
            return line.rstrip("\r\n")  # Remove redundant line endings
        else:
            return ""
