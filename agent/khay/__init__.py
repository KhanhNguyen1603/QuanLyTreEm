"""Khay và các cửa sổ trên máy bé."""

import os
import sys
from pathlib import Path

if sys.platform != "win32":  # chạy thử trên Linux: phải đặt trước khi pystray hay Tk khởi động phần font
    os.environ["FONTCONFIG_FILE"] = str(Path(__file__).resolve().parent / "font" / "fonts.conf")
