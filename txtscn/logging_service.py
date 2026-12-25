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


class LoggingService:
    """A service for logging messages to a file."""

    @staticmethod
    def one_shot_dump(message: str):
        """Logs a message to a log file in the 'logs' directory.

        Args:
            message (str): The message to log.
        """

        import os
        import datetime

        # Get the current date and time for the log file name
        now = datetime.datetime.now()
        log_file_name = f"log_{now.strftime('%Y%m%d_%H%M%S')}.txt"

        # Determine the log directory path
        log_dir = os.path.join(os.getcwd(), "logs")
        os.makedirs(log_dir, exist_ok=True)  # Create the directory if it doesn't exist

        # Full path to the log file
        log_file_path = os.path.join(log_dir, log_file_name)

        # Write the message to the log file
        with open(log_file_path, "a", encoding="utf-8") as log_file:
            log_file.write(f"{now.strftime('%Y-%m-%d %H:%M:%S')} - {message}\n")

    @staticmethod
    def one_shot_dump_with_exception(message: str, exception: Exception):
        """Logs a message and an exception to a log file in the 'logs' directory.

        Args:
            message (str): The message to log.
            exception (Exception): The exception to log.
        """

        import os
        import datetime
        import traceback

        # Get the current date and time for the log file name
        now = datetime.datetime.now()
        log_file_name = f"log_{now.strftime('%Y%m%d_%H%M%S')}.txt"

        # Determine the log directory path
        log_dir = os.path.join(os.getcwd(), "logs")
        os.makedirs(log_dir, exist_ok=True)  # Create the directory if it doesn't exist

        # Full path to the log file
        log_file_path = os.path.join(log_dir, log_file_name)

        # Write the message and exception details to the log file
        with open(log_file_path, "a", encoding="utf-8") as log_file:
            log_file.write(f"{now.strftime('%Y-%m-%d %H:%M:%S')} - {message}\n")
            log_file.write(f"Exception: {str(exception)}\n")
            log_file.write("Traceback:\n")
            traceback.print_exc(file=log_file)
