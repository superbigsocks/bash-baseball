import math
import random
from dataclasses import dataclass, field

from config import constants


@dataclass(frozen=True)
class Pitch:
    row: int
    col: int
    travel_time: float

    @property
    def is_strike(self) -> bool:
        return 1 <= self.row <= 3 and 1 <= self.col <= 3


@dataclass(frozen=True)
class Contact:
    outcome: str
    distance: int = 0
    quality: float = 0.0


class Baseball:
    TIMING_WINDOW = 0.30
    POSITION_WINDOW = 1.75

    def __init__(self):
        self.batters_box = [row[:] for row in constants.BATTERS_BOX]
        self.init_batters_box()

    def init_batters_box(self):
        for row in self.batters_box:
            row[:] = [constants.INIT_BOX_CHAR] * len(row)

    def print_batters_box(self):
        constants.display_batters_box(self.batters_box, debug=False)

    @staticmethod
    def calculate_hit(pitch: Pitch, aim: tuple[int, int],
                      swing_time: float | None) -> Contact:
        if swing_time is None:
            return Contact("strike" if pitch.is_strike else "ball")
        timing_error = abs(swing_time - pitch.travel_time)
        position_error = math.hypot(aim[0] - pitch.row, aim[1] - pitch.col)
        if (timing_error >= Baseball.TIMING_WINDOW
                or position_error >= Baseball.POSITION_WINDOW):
            return Contact("strike")
        timing = 1 - timing_error / Baseball.TIMING_WINDOW
        position = 1 - position_error / Baseball.POSITION_WINDOW
        quality = timing * position
        if timing < 0.22:
            return Contact("foul", quality=quality)
        distance = round(450 * quality)
        if distance >= 380:
            outcome = "home run"
        elif distance >= 300:
            outcome = "triple"
        elif distance >= 200:
            outcome = "double"
        elif distance >= 90:
            outcome = "single"
        else:
            outcome = "out"
        return Contact(outcome, distance, quality)

    @staticmethod
    def computer_pitch() -> Pitch:
        return Pitch(random.randrange(5), random.randrange(5),
                     random.uniform(1.3, 2.1))

    @staticmethod
    def release_pitch(aim: tuple[int, int], release_error: float) -> Pitch:
        # A mistimed release scatters the pitch away from the selected target.
        scatter = min(3, int(abs(release_error) / 0.12))
        row = max(0, min(4, aim[0] + random.randint(-scatter, scatter)))
        col = max(0, min(4, aim[1] + random.randint(-scatter, scatter)))
        return Pitch(row, col, 1.6)

    @staticmethod
    def computer_swing(pitch: Pitch) -> Contact:
        swing_chance = 0.9 if pitch.is_strike else 0.3
        if random.random() > swing_chance:
            return Baseball.calculate_hit(pitch, (2, 2), None)
        aim = (max(0, min(4, pitch.row + random.randint(-1, 1))),
               max(0, min(4, pitch.col + random.randint(-1, 1))))
        return Baseball.calculate_hit(
            pitch, aim, pitch.travel_time + random.uniform(-0.3, 0.3))


@dataclass
class HalfInning:
    balls: int = 0
    strikes: int = 0
    outs: int = 0
    runs: int = 0
    bases: list[bool] = field(default_factory=lambda: [False, False, False])

    def apply(self, contact: Contact) -> str:
        if self.outs >= 3:
            raise ValueError("The half-inning is already over.")
        outcome = contact.outcome
        if outcome not in {
            "ball", "strike", "foul", "out", "single", "double", "triple", "home run"
        }:
            raise ValueError(f"Unknown outcome: {outcome}")
        if outcome == "ball":
            self.balls += 1
            if self.balls < 4:
                return "Ball"
            self.walk()
            message = "Walk"
        elif outcome in ("strike", "foul"):
            if outcome == "foul":
                self.strikes = min(2, self.strikes + 1)
                return "Foul"
            self.strikes += 1
            if self.strikes < 3:
                return "Strike"
            self.outs += 1
            message = "Strikeout"
        elif outcome == "out":
            self.outs += 1
            message = "Caught! Out"
        else:
            self.advance({"single": 1, "double": 2, "triple": 3, "home run": 4}[outcome])
            message = outcome.title()
        self.balls = self.strikes = 0
        return message

    def walk(self) -> None:
        if self.bases[0]:
            if self.bases[1]:
                if self.bases[2]:
                    self.runs += 1
                self.bases[2] = True
            self.bases[1] = True
        self.bases[0] = True

    def advance(self, bases: int) -> None:
        advanced = [False, False, False]
        for index, occupied in enumerate(self.bases):
            if occupied:
                destination = index + bases
                if destination >= 3:
                    self.runs += 1
                else:
                    advanced[destination] = True
        if bases == 4:
            self.runs += 1
        else:
            advanced[bases - 1] = True
        self.bases = advanced
