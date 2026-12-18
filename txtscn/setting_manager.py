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

import json


class SettingManager:
    """Represents the setting manager responsible for handling application settings."""

    def __init__(self, setting_file_path: str):
        """Initializes the setting manager with the specified setting file path.

        Args:
            setting_file_path (str): The path to the setting file.

        """
        self._setting_file_path = setting_file_path
        self._tool_factory_type = ""
        self._editor_path = ""
        self.load_settings()

    def load_settings(self):
        """Loads the settings from the setting file."""

        try:
            with open(self._setting_file_path, "r") as f:
                settings = json.load(f)
            self._tool_factory_type = settings.get("ToolFactoryType", "")
            self._editor_path = settings.get("EditorPath", "notepad")
        except Exception as e:
            print(f"Unexpected error occurred while reading settings: {e}")
            self._tool_factory_type = ""
            self._editor_path = "notepad"

    @property
    def tool_factory_type(self) -> str:
        """Gets the tool factory type from the setting manager.

        Returns:
            str: The tool factory type.
        """

        return self._tool_factory_type

    @property
    def editor_path(self) -> str:
        """Gets the editor path from the setting manager.

        Returns:
            str: The editor path.
        """

        return self._editor_path
