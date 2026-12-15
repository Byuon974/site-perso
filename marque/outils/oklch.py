# -*- coding: utf-8 -*-
"""Conversions sRGB ↔ OKLCH, pour recolorer sans casser les valeurs."""
import numpy as np

def _lin(u):
    u = u/255.0
    return np.where(u <= 0.04045, u/12.92, ((u+0.055)/1.055)**2.4)

def _srgb(u):
    v = np.where(u <= 0.0031308, u*12.92, 1.055*np.maximum(u, 0)**(1/2.4) - 0.055)
    return np.clip(np.round(v*255), 0, 255).astype(int)

def rgb_oklch(c):
    r, g, b = [_lin(np.array(v, float)) for v in c]
    l = np.cbrt(0.4122214708*r + 0.5363325363*g + 0.0514459929*b)
    m = np.cbrt(0.2119034982*r + 0.6806995451*g + 0.1073969566*b)
    s = np.cbrt(0.0883024619*r + 0.2817188376*g + 0.6299787005*b)
    L = 0.2104542553*l + 0.7936177850*m - 0.0040720468*s
    A = 1.9779984951*l - 2.4285922050*m + 0.4505937099*s
    B = 0.0259040371*l + 0.7827717662*m - 0.8086757660*s
    return L, float(np.hypot(A, B)), float(np.degrees(np.arctan2(B, A)) % 360)

def oklch_rgb(L, C, H):
    a, b = C*np.cos(np.radians(H)), C*np.sin(np.radians(H))
    l = (L + 0.3963377774*a + 0.2158037573*b)**3
    m = (L - 0.1055613458*a - 0.0638541728*b)**3
    s = (L - 0.0894841775*a - 1.2914855480*b)**3
    return tuple(int(v) for v in _srgb(np.array([
        +4.0767416621*l - 3.3077115913*m + 0.2309699292*s,
        -1.2684380046*l + 2.6097574011*m - 0.3413193965*s,
        -0.0041960863*l - 0.7034186147*m + 1.7076147010*s])))
