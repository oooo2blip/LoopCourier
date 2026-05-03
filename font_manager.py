
import pygame
import os
import sys
from config import (
    FONT_NAME, FONT_FALLBACK_NAME,
    UI_FONT_SIZE, UI_TITLE_FONT_SIZE, UI_BIG_FONT_SIZE
)


class FontManager:
    _instance = None
    _fonts = {}
    _initialized = False
    
    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def __init__(self):
        if FontManager._initialized:
            return
        FontManager._initialized = True
        self._load_system_fonts()
    
    def _load_system_fonts(self):
        self._font_paths = []
        
        if sys.platform == "win32":
            font_dirs = [
                os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts"),
                os.path.join(os.environ.get("SystemRoot", "C:\\Windows"), "Fonts"),
            ]
        elif sys.platform == "darwin":
            font_dirs = [
                "/Library/Fonts",
                "/System/Library/Fonts",
                os.path.expanduser("~/Library/Fonts"),
            ]
        else:
            font_dirs = [
                "/usr/share/fonts",
                "/usr/local/share/fonts",
                os.path.expanduser("~/.fonts"),
            ]
        
        font_candidates = []
        
        if FONT_NAME:
            font_candidates.append(FONT_NAME)
        
        if sys.platform == "win32":
            font_candidates.extend(["msyh.ttc", "simhei.ttf", "simsun.ttc", "simkai.ttf"])
        elif sys.platform == "darwin":
            font_candidates.extend(["PingFang.ttc", "STHeiti Light.ttc", "华文细黑.ttf"])
        else:
            font_candidates.extend(["NotoSansCJK-Regular.ttc", "wqy-zenhei.ttc", "ukai.ttc"])
        
        if FONT_FALLBACK_NAME:
            font_candidates.append(FONT_FALLBACK_NAME)
        
        for font_dir in font_dirs:
            if not os.path.exists(font_dir):
                continue
            for font_name in font_candidates:
                font_path = os.path.join(font_dir, font_name)
                if os.path.exists(font_path):
                    self._font_paths.append(font_path)
        
        if not self._font_paths:
            print("警告: 未找到中文字体，中文可能无法正常显示")
            print("建议安装微软雅黑字体或其他支持中文的字体")
    
    def get_font(self, size):
        if size in self._fonts:
            return self._fonts[size]
        
        for font_path in self._font_paths:
            try:
                font = pygame.font.Font(font_path, size)
                self._fonts[size] = font
                return font
            except Exception:
                continue
        
        font = pygame.font.Font(None, size)
        self._fonts[size] = font
        return font
    
    def get_default_font(self):
        return self.get_font(UI_FONT_SIZE)
    
    def get_title_font(self):
        return self.get_font(UI_TITLE_FONT_SIZE)
    
    def get_big_font(self):
        return self.get_font(UI_BIG_FONT_SIZE)


def get_font(size):
    return FontManager.instance().get_font(size)


def get_default_font():
    return FontManager.instance().get_default_font()


def get_title_font():
    return FontManager.instance().get_title_font()


def get_big_font():
    return FontManager.instance().get_big_font()
