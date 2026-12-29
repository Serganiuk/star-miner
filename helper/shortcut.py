"""Puts one 'SC Helper' shortcut with the program's icon on the desktop, through Windows' own shortcut service."""
import ctypes, os
from ctypes import wintypes


class GUID(ctypes.Structure):
    _fields_ = [("a", wintypes.DWORD), ("b", wintypes.WORD), ("c", wintypes.WORD), ("d", ctypes.c_ubyte * 8)]

    def __init__(self, text):
        super().__init__()
        ctypes.oledll.ole32.CLSIDFromString(ctypes.c_wchar_p(text), ctypes.byref(self))


def desktop():
    out = ctypes.c_wchar_p()
    f = ctypes.oledll.shell32.SHGetKnownFolderPath
    f(ctypes.byref(GUID("{B4BFCC3A-DB2C-424C-B029-7FE99A87C641}")), 0, None, ctypes.byref(out))
    return out.value


def call(obj, index, *args, types=()):
    table = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    return ctypes.WINFUNCTYPE(ctypes.HRESULT, ctypes.c_void_p, *types)(table[index])(obj, *args)


def write(path, target, args, folder, icon):
    text, ole = ctypes.c_wchar_p, ctypes.oledll.ole32
    ole.CoInitialize(None)
    link, file = ctypes.c_void_p(), ctypes.c_void_p()
    ole.CoCreateInstance(ctypes.byref(GUID("{00021401-0000-0000-C000-000000000046}")), None, 1, ctypes.byref(GUID("{000214F9-0000-0000-C000-000000000046}")), ctypes.byref(link))
    call(link, 20, target, types=(text,))
    call(link, 11, args, types=(text,))
    call(link, 9, folder, types=(text,))
    call(link, 7, "SC Helper", types=(text,))
    call(link, 17, icon, 0, types=(text, ctypes.c_int))
    call(link, 0, ctypes.byref(GUID("{0000010B-0000-0000-C000-000000000046}")), ctypes.byref(file), types=(ctypes.c_void_p, ctypes.c_void_p))
    call(file, 6, path, True, types=(text, wintypes.BOOL))
    for o in (file, link):
        ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)(ctypes.cast(o, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents[2])(o)


def place(here, done):
    """Returns the folder the shortcut points to. A shortcut the person deleted is not put back."""
    root = os.path.dirname(here)
    exe = os.path.join(root, "python", "pythonw.exe")
    if not os.path.isfile(exe):
        return done
    old = os.path.join(desktop(), "Star Miner.lnk")  # the name before version 36
    if done == root and not os.path.isfile(old):
        return done
    os.makedirs(desktop(), exist_ok=True)
    write(os.path.join(desktop(), "SC Helper.lnk"), exe, f'-s -E "{os.path.join(here, "helper.py")}"', root, os.path.join(here, "star-miner.ico"))
    if os.path.isfile(old):
        os.remove(old)
    return root
