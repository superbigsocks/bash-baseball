import curses
import sys
import time

from Baseball import Baseball, Contact, HalfInning, Pitch
from config import constants


class ReturnToMenu(Exception):
    pass


class GameSession:
    MIN_ROWS = 24
    MIN_COLS = 64
    FRAME_MS = 16

    def __init__(self, debug=False):
        if not debug:
            self.start_intro_screen()

    def start_intro_screen(self):
        print(f"Welcome to bash-baseball {constants.VERSION}!")
        print("Play a short game or practice batting and pitching.")

    def run(self) -> None:
        if not sys.stdin.isatty() or not sys.stdout.isatty():
            raise SystemExit("Run bash-baseball in an interactive terminal.")
        curses.wrapper(self.menu)

    def menu(self, screen: curses.window) -> None:
        screen.keypad(True)
        while True:
            try:
                self.draw(screen, "BASH BASEBALL", [
                    "1  Three-inning game vs computer",
                    "2  Batting practice",
                    "3  Pitching practice",
                    "Q  Quit",
                    "",
                    "WASD: aim    Space: swing / release    Q: menu",
                    "The middle 3x3 cells are strikes; outer cells are balls.",
                    "Batting: swing when the flight meter reaches |.",
                    "Pitching: release when the moving marker reaches |.",
                ])
            except ReturnToMenu:
                return
            screen.timeout(-1)
            key = screen.getch()
            if key in (ord("q"), ord("Q")):
                return
            try:
                if key == ord("1"):
                    self.play_game(screen)
                elif key == ord("2"):
                    self.practice(screen, batting=True)
                elif key == ord("3"):
                    self.practice(screen, batting=False)
            except ReturnToMenu:
                continue

    def draw(self, screen: curses.window, title: str, lines: list[str]) -> float:
        # Pause real-time play during a resize rather than consuming swing time.
        paused = 0.0
        while True:
            rows, cols = screen.getmaxyx()
            if rows >= self.MIN_ROWS and cols >= self.MIN_COLS:
                break
            started = time.monotonic()
            screen.erase()
            warning = f"Resize to at least {self.MIN_COLS}x{self.MIN_ROWS}; Q: menu"
            screen.addnstr(0, 0, warning, max(0, cols - 1))
            screen.refresh()
            screen.timeout(100)
            if screen.getch() in (ord("q"), ord("Q")):
                raise ReturnToMenu
            paused += time.monotonic() - started
        screen.erase()
        screen.addnstr(0, 2, title, cols - 3, curses.A_BOLD)
        for row, line in enumerate(lines, start=2):
            if row >= rows - 1:
                break
            screen.addnstr(row, 2, line, cols - 3)
        screen.refresh()
        return paused

    @staticmethod
    def move_aim(aim: tuple[int, int], key: int) -> tuple[int, int]:
        row, col = aim
        if key in (ord("w"), ord("W"), curses.KEY_UP):
            row -= 1
        elif key in (ord("s"), ord("S"), curses.KEY_DOWN):
            row += 1
        elif key in (ord("a"), ord("A"), curses.KEY_LEFT):
            col -= 1
        elif key in (ord("d"), ord("D"), curses.KEY_RIGHT):
            col += 1
        return max(0, min(4, row)), max(0, min(4, col))

    @staticmethod
    def grid(aim: tuple[int, int], pitch: Pitch | None = None) -> list[str]:
        lines = ["       1   2   3   4   5"]
        for row in range(5):
            if row == 1:
                lines.append("         +-----------+")
            cells = []
            for col in range(5):
                ball = pitch is not None and (row, col) == (pitch.row, pitch.col)
                selected = (row, col) == aim
                cells.append("*" if ball and selected else
                             "O" if ball else "X" if selected else ".")
            border = "|" if 1 <= row <= 3 else " "
            lines.append(f"  {row + 1}    {cells[0]} {border} "
                         f"{'   '.join(cells[1:4])} {border} {cells[4]}")
            if row == 3:
                lines.append("         +-----------+")
        return lines

    @staticmethod
    def meter(progress: float, target: float) -> str:
        width = 40
        cells = ["-"] * (width + 1)
        cells[round(target * width)] = "|"
        cells[round(max(0.0, min(1.0, progress)) * width)] = "O"
        return "[" + "".join(cells) + "]"

    def wait(self, screen: curses.window, title: str, lines: list[str]) -> None:
        self.draw(screen, title, lines + ["", "Enter: continue    Q: menu"])
        screen.timeout(-1)
        while True:
            key = screen.getch()
            if key in (ord("q"), ord("Q")):
                raise ReturnToMenu
            if key in (10, 13, curses.KEY_ENTER):
                return
            if key == curses.KEY_RESIZE:
                self.draw(screen, title, lines + ["", "Enter: continue    Q: menu"])

    def delivery(self, screen: curses.window, batting: bool,
                 status: str) -> tuple[Pitch, Contact]:
        aim = (2, 2)
        pitch = Baseball.computer_pitch() if batting else None
        self.wait(screen, status, [
            "You are BATTING" if batting else "You are PITCHING",
            *self.grid(aim),
            "X: your aim   O: ball location   *: aligned",
            "WASD / arrows to aim. Space to swing." if batting else
            "WASD / arrows to aim. Space to release at the meter's |.",
            "A pitch can be taken by not swinging." if batting else
            "Good release = accurate pitch. Bad release = scatter.",
        ])
        curses.flushinp()
        screen.timeout(self.FRAME_MS)
        started = time.monotonic()
        while True:
            elapsed = time.monotonic() - started
            if pitch is not None:
                duration = pitch.travel_time + Baseball.TIMING_WINDOW
                target = pitch.travel_time / duration
                progress = elapsed / duration
            else:
                # Triangular meter: one complete out-and-back cycle per 2s.
                progress = 1 - abs((elapsed % 2) - 1)
                target = 0.5
            paused = self.draw(screen, status, [
                "BATTING - swing at |" if batting else "PITCHING - release at |",
                *self.grid(aim, pitch),
                "X: aim   O: ball   *: aligned",
                self.meter(progress, target),
                "WASD / arrows: aim    Space: swing / release    Q: menu",
            ])
            # draw() can block until the terminal is large enough again.
            started += paused
            screen.timeout(self.FRAME_MS)
            key = screen.getch()
            elapsed = time.monotonic() - started
            if key in (ord("q"), ord("Q")):
                raise ReturnToMenu
            aim = self.move_aim(aim, key)
            if pitch is not None:
                if key == ord(" "):
                    return pitch, Baseball.calculate_hit(pitch, aim, elapsed)
                if elapsed >= duration:
                    return pitch, Baseball.calculate_hit(pitch, aim, None)
            elif key == ord(" "):
                release_progress = 1 - abs((elapsed % 2) - 1)
                thrown = Baseball.release_pitch(aim, release_progress - 0.5)
                return thrown, Baseball.computer_swing(thrown)

    @staticmethod
    def result_lines(pitch: Pitch, contact: Contact, result: str) -> list[str]:
        lines = [
            f"{result}!",
            f"Pitch: row {pitch.row + 1}, column {pitch.col + 1} "
            f"({'strike zone' if pitch.is_strike else 'outside'})",
        ]
        if contact.outcome in ("single", "double", "triple", "home run", "out", "foul"):
            lines.append(
                f"Contact: {contact.quality:.0%}    Distance: {contact.distance} ft")
        return lines

    @staticmethod
    def scoreboard(inning: int, batting: bool, scores: list[int],
                   half: HalfInning) -> str:
        bases = " ".join(
            f"{index + 1}:{'X' if occupied else '-'}"
            for index, occupied in enumerate(half.bases))
        return (f"{'Top' if batting else 'Bot'} {inning}/3  "
                f"You {scores[0]} - CPU {scores[1]}  "
                f"B{half.balls} S{half.strikes} O{half.outs}  {bases}")

    def play_game(self, screen: curses.window) -> None:
        scores = [0, 0]
        for inning in range(1, 4):
            for batting in (True, False):
                # The computer is home; skip its final turn if already ahead.
                if inning == 3 and not batting and scores[1] > scores[0]:
                    break
                half = HalfInning()
                side = 0 if batting else 1
                while half.outs < 3:
                    status = self.scoreboard(inning, batting, scores, half)
                    pitch, contact = self.delivery(screen, batting, status)
                    previous_runs = half.runs
                    result = half.apply(contact)
                    scores[side] += half.runs - previous_runs
                    self.wait(
                        screen, self.scoreboard(inning, batting, scores, half),
                        self.result_lines(pitch, contact, result))
                    if inning == 3 and not batting and scores[1] > scores[0]:
                        break
        outcome = ("You win!" if scores[0] > scores[1] else
                   "Computer wins!" if scores[1] > scores[0] else "Draw!")
        self.wait(screen, "FINAL", [
            f"You {scores[0]} - CPU {scores[1]}", outcome,
            "Three innings complete. Tied games end in a draw.",
        ])

    def practice(self, screen: curses.window, batting: bool) -> None:
        half = HalfInning()
        title = "BATTING PRACTICE" if batting else "PITCHING PRACTICE"
        while True:
            status = (f"{title}  B{half.balls} S{half.strikes} "
                      f"O{half.outs} Runs:{half.runs}")
            pitch, contact = self.delivery(screen, batting, status)
            result = half.apply(contact)
            self.wait(screen, title, self.result_lines(pitch, contact, result))
            if half.outs == 3:
                half = HalfInning()

    def batting_practice(self) -> None:
        curses.wrapper(self.practice_session, True)

    def pitching_practice(self) -> None:
        curses.wrapper(self.practice_session, False)

    def practice_session(self, screen: curses.window, batting: bool) -> None:
        screen.keypad(True)
        try:
            self.practice(screen, batting)
        except ReturnToMenu:
            return
