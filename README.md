# bash-baseball

A real-time terminal baseball game against the computer.

## Run

Use Python 3.10+ in an interactive macOS or Linux terminal:

```sh
python3 src/sandbox.py
```

No third-party packages are required. The UI uses Python's standard-library
`curses` module and needs at least 64 columns by 24 rows.

## Play

Choose a three-inning game, batting practice, or pitching practice from the menu.
You bat in the top of each inning and pitch in the bottom. The computer is the
home team; tied games end in a draw after three innings.

- **WASD / arrow keys** move your aim (`X`) around the 5x5 grid.
- **Batting:** the ball (`O`) shows its plate location; `*` means your aim is
  aligned. Press **Space** when the flight meter reaches `|`. You can take a
  pitch by not swinging. Watch both location and the meter!
- **Pitching:** aim your pitch, then press **Space** when the moving meter
  reaches `|`. A mistimed release scatters the pitch. The computer then bats.
- **Enter** starts the next pitch or dismisses a result.
- **Q** returns to the menu; **Q** at the menu exits.

The central 3x3 cells are the strike zone. Three strikes make an out; four balls
force a walk. Fouls cannot produce a third strike. Three outs switch sides.
Practice resets after three outs and continues until you press Q.

Position error and absolute timing error jointly determine contact quality and
distance (up to 450 feet). Swings at least 0.30 seconds early/late or at least
1.75 grid cells off miss. Glancing early/late contact is foul. Fair balls under
90 feet are outs; 90+ are singles, 200+ doubles, 300+ triples, and 380+ home runs.
These are simplified arcade rules: runners advance by the hit's base count;
there are no steals, double plays, or fielding controls.

## Tests

```sh
python3 -m unittest discover -s tests -v
```
