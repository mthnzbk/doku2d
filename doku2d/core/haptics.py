"""Native vibration on Android and supporting desktop controllers."""

from ctypes import CDLL, POINTER, Structure, byref, c_int, c_uint16, c_uint32, c_void_p
from ctypes.util import find_library
from functools import cache
import sys


@cache
def _xinput():
    from ctypes import WinDLL

    for name in ('xinput1_4.dll', 'xinput9_1_0.dll'):
        try:
            call = WinDLL(name).XInputSetState
        except OSError:
            continue
        call.argtypes = c_uint32, POINTER(_Vibration)
        call.restype = c_uint32
        return call
    return None


class _Vibration(Structure):
    _fields_ = [('low', c_uint16), ('high', c_uint16)]


@cache
def _sdl():
    name = find_library('SDL2-2.0') or find_library('SDL2')
    if name is None:
        return None
    try:
        library = CDLL(name)
        library.SDL_InitSubSystem.argtypes = (c_uint32,)
        library.SDL_GameControllerOpen.argtypes = (c_int,)
        library.SDL_GameControllerOpen.restype = c_void_p
        library.SDL_GameControllerClose.argtypes = (c_void_p,)
        library.SDL_GameControllerClose.restype = None
        library.SDL_GameControllerRumble.argtypes = (c_void_p, c_uint16, c_uint16, c_uint32)
        if library.SDL_InitSubSystem(0x2000):
            return None
        return library
    except (OSError, AttributeError):
        return None


def _start(duration, strength, device):
    """Return a stop callback when a device accepts the effect."""
    if sys.platform == 'android':
        try:
            import _android_bridge
        except ImportError:
            return None
        vibrate = getattr(_android_bridge, 'vibrate', None)
        if vibrate and vibrate(max(1, round(duration*1000)), max(1, round(strength*255))):
            return lambda: vibrate(0,0)
    elif sys.platform == 'win32':
        call = _xinput()
        motor = round(strength*65535)
        if call is not None and call(device, byref(_Vibration(motor,motor))) == 0:
            return lambda: call(device, byref(_Vibration(0,0)))
    else:
        library = _sdl()
        if library is not None:
            controller = library.SDL_GameControllerOpen(device)
            if controller:
                motor = round(strength*65535)
                if library.SDL_GameControllerRumble(controller, motor, motor, max(1,round(duration*1000))) == 0:
                    def stop():
                        library.SDL_GameControllerRumble(controller, 0, 0, 0)
                        library.SDL_GameControllerClose(controller)
                    return stop
                library.SDL_GameControllerClose(controller)
    return None
