content = """

def close_window_by_title(target_title: str) -> bool:
    hwnd = win32gui.FindWindow(None, target_title)
    if hwnd:
        win32api.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
        return True
    return False
"""

with open('process_service.py', 'a', encoding='utf-8') as f:
    f.write(content)
print("done")
