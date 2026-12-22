# Sword duels: pose with duel.py, draw the arc from the arm

- `art/scripts/cinema/duel.py` (2026-12-22) poses two sword fighters in world space (feet, lean, hands, blade tip). It
  solves the arms directly: `kit.body_reach` is a slow search and took about a minute a shot for the same thing.
- The light a blade leaves behind: small flat beams between where the blade was and where it is, up to ten steps a
  frame (`SceneDeaths/Sam.luau`, `afterimage`). One beam a frame gives hard triangles on a slow machine. Set the beam's
  `Texture` to `""`: every picture fades at its ends and cuts the arc in pieces. Never a `Trail`.
- `Fresh.Slash` lies flat and is made for the ground or a body's size. Close to the camera it fills the frame and its
  specks hang over heads. For a cut seen from the side use one `Beams.line` from top to bottom.
