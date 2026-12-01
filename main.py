"""LOL 自动录制工具 - GUI 入口"""

import ctypes
import sys
from ctypes import wintypes

_MUTEX = None
_WINDOW_TITLE = "LOL 自动录制工具"
_ERROR_ALREADY_EXISTS = 183


def _single_instance() -> bool:
    """Windows 命名互斥量，保证全局只运行一个实例"""
    global _MUTEX
    kernel32 = ctypes.windll.kernel32
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    kernel32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]

    kernel32.SetLastError(0)
    _MUTEX = kernel32.CreateMutexW(None, False, "LOLAutoRecorder_SingleInstance_v1")
    return kernel32.GetLastError() != _ERROR_ALREADY_EXISTS


def _activate_existing():
    """把已在运行的窗口提到最前"""
    user32 = ctypes.windll.user32
    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
    user32.EnumWindows.restype = wintypes.BOOL
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextLengthW.restype = ctypes.c_int
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextW.restype = ctypes.c_int
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]

    def _enum(hwnd, _lparam):
        n = user32.GetWindowTextLengthW(hwnd)
        if n:
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            if _WINDOW_TITLE in buf.value and user32.IsWindowVisible(hwnd):
                user32.ShowWindow(hwnd, 9)          # SW_RESTORE
                user32.SetForegroundWindow(hwnd)
        return True

    try:
        user32.EnumWindows(WNDENUMPROC(_enum), 0)
    except Exception:
        pass


def main():
    if not _single_instance():
        _activate_existing()
        sys.exit(0)

    from lol_auto_recorder.gui import App
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
