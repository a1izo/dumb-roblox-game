"""Small things a death scene turns on, held in a hand (set "Meeting", with the other furniture of rooms nobody walks in).

- CarKey: a car's key fob on its ring (the death "Blackwall gateway": cinema/shots/death_gate.py). It stands on its ring's end,
  0.86 up in all, its buttons to the front; the fist goes round the lower half."""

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
