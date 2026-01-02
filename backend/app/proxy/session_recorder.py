"""
Session recorder for capturing SSH/RDP sessions.
Supports multiple formats: asciicast, plain text, raw.
"""

import json
import time
from pathlib import Path
from datetime import datetime
from typing import Optional, BinaryIO, TextIO
import asyncio
from app.config import settings


class SessionRecorder:
    """Base session recorder"""

    def __init__(self, session_id: str, protocol: str):
        self.session_id = session_id
        self.protocol = protocol
        self.recording_path = self._get_recording_path()
        self.start_time = time.time()
        self.file_handle: Optional[BinaryIO | TextIO] = None

    def _get_recording_path(self) -> Path:
        """Generate recording file path"""
        base_path = Path(settings.RECORDING_STORAGE_PATH)
        base_path.mkdir(parents=True, exist_ok=True)

        # Organize by date
        date_str = datetime.now().strftime("%Y-%m-%d")
        date_path = base_path / date_str
        date_path.mkdir(exist_ok=True)

        # Create filename
        timestamp = datetime.now().strftime("%H-%M-%S")
        filename = f"{self.session_id}_{timestamp}.{self._get_extension()}"

        return date_path / filename

    def _get_extension(self) -> str:
        """Get file extension based on format"""
        return "cast"  # asciicast format

    def start(self):
        """Start recording"""
        raise NotImplementedError

    def record(self, data: bytes):
        """Record data"""
        raise NotImplementedError

    def stop(self):
        """Stop recording and close file"""
        raise NotImplementedError


class AsciiCastRecorder(SessionRecorder):
    """
    Recorder for SSH sessions in asciicast v2 format.
    Compatible with asciinema player.
    """

    def start(self):
        """Start asciicast recording"""
        self.file_handle = open(self.recording_path, 'w', encoding='utf-8')

        # Write asciicast header
        header = {
            "version": 2,
            "width": 80,
            "height": 24,
            "timestamp": int(self.start_time),
            "env": {
                "SHELL": "/bin/bash",
                "TERM": "xterm-256color"
            }
        }
        self.file_handle.write(json.dumps(header) + '\n')
        self.file_handle.flush()

    def record(self, data: bytes, event_type: str = 'o'):
        """
        Record terminal output.

        Args:
            data: Terminal data to record
            event_type: 'o' for output, 'i' for input
        """
        if self.file_handle is None:
            return

        elapsed = time.time() - self.start_time

        # Write event: [time, type, data]
        event = [
            round(elapsed, 6),
            event_type,
            data.decode('utf-8', errors='replace')
        ]

        self.file_handle.write(json.dumps(event) + '\n')
        self.file_handle.flush()

    def stop(self):
        """Stop recording"""
        if self.file_handle:
            self.file_handle.close()
            self.file_handle = None


class RawRecorder(SessionRecorder):
    """
    Raw binary recorder for RDP sessions.
    Stores raw session data for later processing.
    """

    def _get_extension(self) -> str:
        return "raw"

    def start(self):
        """Start raw recording"""
        self.file_handle = open(self.recording_path, 'wb')

        # Write metadata header
        metadata = {
            "version": 1,
            "protocol": self.protocol,
            "session_id": self.session_id,
            "start_time": self.start_time
        }

        # Write metadata as JSON followed by newline separator
        header = json.dumps(metadata).encode('utf-8') + b'\n---\n'
        self.file_handle.write(header)
        self.file_handle.flush()

    def record(self, data: bytes):
        """Record raw binary data"""
        if self.file_handle is None:
            return

        # Write timestamp + data length + data
        timestamp = time.time() - self.start_time
        header = f"{timestamp:.6f}:{len(data)}\n".encode('utf-8')

        self.file_handle.write(header)
        self.file_handle.write(data)
        self.file_handle.flush()

    def stop(self):
        """Stop recording"""
        if self.file_handle:
            # Write end marker
            self.file_handle.write(b'\n---END---\n')
            self.file_handle.close()
            self.file_handle = None


def create_recorder(session_id: str, protocol: str) -> SessionRecorder:
    """
    Factory function to create appropriate recorder.

    Args:
        session_id: Session identifier
        protocol: Protocol type (SSH, RDP)

    Returns:
        Appropriate SessionRecorder instance
    """
    if protocol.upper() == "SSH":
        return AsciiCastRecorder(session_id, protocol)
    elif protocol.upper() == "RDP":
        return RawRecorder(session_id, protocol)
    else:
        raise ValueError(f"Unsupported protocol: {protocol}")
