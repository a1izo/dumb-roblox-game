"""Small things a death scene turns on, held in a hand (set "Meeting", with the other furniture of rooms nobody walks in).

- CarKey: a car's key fob on its ring (the death "Blackwall gateway": cinema/shots/death_gate.py). It stands on its ring's end,
  0.86 up in all, its buttons to the front; the fist goes round the lower half.
- Camcorder: a small black video camera, its side screen open and lit green (the death "Walrider": cinema/shots/death_film.py).
  The lens to the front (-Y), 1.75 long; it sits on the fist."""

import modelkit as mk
import propkit as pk
from common import srgb
from props import prop


@prop("CarKey", pivot="centre", material="SmoothPlastic", collide=False, texture=256, set="Meeting")
def car_key():
    shell = mk.noisy("Ck_Shell", srgb(20, 21, 24), srgb(34, 35, 40), scale=20, roughness=0.42)
    rubber = mk.noisy("Ck_Rubber", srgb(52, 54, 60), srgb(68, 70, 78), scale=26, roughness=0.8)
    white = mk.flat("Ck_Mark", srgb(226, 228, 230), 0.6)
    red = mk.flat("Ck_Red", srgb(196, 30, 34), 0.5)
    chrome = pk.chrome("Ck_Chrome")
    y = -0.085
    parts = [pk.rounded("Shell", (0.36, 0.15, 0.58), (0, 0, 0.52), shell, r=0.07),
             pk.rounded("Band", (0.375, 0.05, 0.595), (0, 0, 0.52), chrome, r=0.024),
             pk.rounded("Lock", (0.24, 0.05, 0.15), (0, y + 0.022, 0.68), rubber, r=0.022),
             pk.rounded("Open", (0.24, 0.05, 0.15), (0, y + 0.022, 0.5), rubber, r=0.022),
             pk.rounded("Alarm", (0.1, 0.05, 0.08), (0, y + 0.022, 0.355), red, r=0.02),
             # a padlock shut and one open, as they print them
             mk.box("P1", (0.07, 0.01, 0.05), (0, y - 0.004, 0.67), mat=white, bevel=0.004),
             mk.torus("P1b", 0.024, 0.007, (0, y - 0.004, 0.7), (90, 0, 0), white, 14, 6),
             mk.box("P2", (0.07, 0.01, 0.05), (0, y - 0.004, 0.49), mat=white, bevel=0.004),
             mk.torus("P2b", 0.024, 0.007, (0.03, y - 0.004, 0.52), (90, 0, 0), white, 14, 6),
             mk.torus("Ring", 0.13, 0.014, (0, 0, 0.13), (90, 0, 20), chrome, 30, 8),
             mk.torus("Lug", 0.04, 0.014, (0, 0, 0.235), (0, 0, 0), chrome, 16, 6)]
    return parts, []


@prop("Camcorder", pivot="centre", material="SmoothPlastic", collide=False, texture=256, set="Meeting")
def camcorder():
    shell = mk.noisy("Cc_Shell", srgb(24, 25, 28), srgb(40, 42, 46), scale=18, roughness=0.5)
    grey = mk.noisy("Cc_Grey", srgb(86, 90, 96), srgb(110, 114, 120), scale=18, roughness=0.45)
    rubber = mk.noisy("Cc_Rubber", srgb(14, 14, 16), srgb(24, 24, 27), scale=30, roughness=0.85)
    strap = mk.noisy("Cc_Strap", srgb(30, 30, 34), srgb(48, 48, 54), scale=40, roughness=0.95)
    white = mk.flat("Cc_Mark", srgb(214, 216, 220), 0.6)
    glass = mk.flat("Cc_Lens", srgb(26, 34, 58), 0.08)
    chrome = pk.chrome("Cc_Chrome")
    ahead = (90, 0, 0)  # (a cylinder lying along the lens' line)
    parts = [pk.rounded("Body", (0.46, 0.98, 0.56), (0, 0.06, 0), shell, r=0.09),
             pk.rounded("Side", (0.05, 0.8, 0.36), (0.225, 0.06, 0), grey, r=0.02),
             pk.rounded("Top", (0.3, 0.7, 0.1), (0, 0.02, 0.29), grey, r=0.04),
             mk.cylinder("Barrel", 0.225, 0.3, (0, -0.55, 0.01), ahead, shell, 28, bevel=0.02),
             mk.cylinder("Focus", 0.24, 0.1, (0, -0.56, 0.01), ahead, rubber, 28, bevel=0.012),
             mk.cylinder("Hood", 0.262, 0.12, (0, -0.74, 0.01), ahead, rubber, 28, bevel=0.015),
             mk.torus("Rim", 0.19, 0.022, (0, -0.79, 0.01), ahead, chrome, 30, 8),
             mk.cylinder("Glass", 0.185, 0.03, (0, -0.795, 0.01), ahead, glass, 28),
             pk.rounded("Mic", (0.16, 0.2, 0.1), (0, -0.42, 0.33), rubber, r=0.035),
             pk.rounded("Battery", (0.32, 0.2, 0.42), (0.02, 0.62, -0.02), rubber, r=0.04),
             pk.rounded("Finder", (0.16, 0.22, 0.14), (-0.1, 0.62, 0.27), rubber, r=0.04),
             pk.rounded("Strap", (0.05, 0.66, 0.2), (0.29, 0.02, -0.03), strap, r=0.02),
             pk.rounded("StrapA", (0.08, 0.06, 0.16), (0.26, -0.33, -0.03), chrome, r=0.015),
             pk.rounded("StrapB", (0.08, 0.06, 0.16), (0.26, 0.37, -0.03), chrome, r=0.015),
             mk.cylinder("Hinge", 0.045, 0.44, (-0.25, -0.12, 0), (0, 0, 0), chrome, 14),
             pk.rounded("ScreenBack", (0.62, 0.05, 0.44), (-0.57, -0.12, 0), shell, r=0.02),
             mk.box("Name", (0.24, 0.006, 0.05), (-0.57, -0.148, 0.02), mat=white, bevel=0.002)]
    glows = [mk.box("Screen", (0.52, 0.01, 0.35), (-0.57, -0.09, 0), mat=pk.glow("Cc_Screen", (96, 214, 128), 1.4)),
             mk.sphere("Tally", 0.026, (0.15, -0.44, 0.215), mat=pk.glow("Cc_Tally", (255, 40, 36), 3), segments=10, rings=6)]
    return parts, glows
