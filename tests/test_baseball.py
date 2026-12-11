import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from Baseball import Baseball, Contact, HalfInning, Pitch


class ContactTests(unittest.TestCase):
    def setUp(self):
        self.pitch = Pitch(2, 2, 1.6)

    def test_perfect_contact_and_accuracy_penalties(self):
        perfect = Baseball.calculate_hit(self.pitch, (2, 2), 1.6)
        off_center = Baseball.calculate_hit(self.pitch, (2, 3), 1.6)
        late = Baseball.calculate_hit(self.pitch, (2, 2), 1.7)
        both = Baseball.calculate_hit(self.pitch, (2, 3), 1.7)
        self.assertEqual((perfect.outcome, perfect.distance), ("home run", 450))
        self.assertLess(off_center.distance, perfect.distance)
        self.assertLess(late.distance, perfect.distance)
        self.assertLess(both.distance, min(off_center.distance, late.distance))

    def test_early_and_late_errors_are_symmetric(self):
        self.assertEqual(
            Baseball.calculate_hit(self.pitch, (2, 2), 1.5).distance,
            Baseball.calculate_hit(self.pitch, (2, 2), 1.7).distance)

    def test_distance_outcome_thresholds(self):
        pitch = Pitch(2, 2, 0)
        for distance, expected in [
            (89, "out"), (90, "single"), (199, "single"), (200, "double"),
            (299, "double"), (300, "triple"), (379, "triple"), (380, "home run"),
        ]:
            # Spatial error keeps weak contact out of the foul timing window.
            with self.subTest(distance=distance):
                position_quality = 1 - 1 / Baseball.POSITION_WINDOW
                aim = (2, 3) if distance < 190 else (2, 2)
                position = position_quality if distance < 190 else 1
                swing_time = Baseball.TIMING_WINDOW * (1 - distance / (450 * position))
                hit = Baseball.calculate_hit(pitch, aim, swing_time)
                self.assertEqual((hit.distance, hit.outcome), (distance, expected))

    def test_misses_and_foul(self):
        for aim, time in [((0, 0), 1.6), ((2, 2), 1.29), ((2, 2), 1.91)]:
            with self.subTest(aim=aim, time=time):
                self.assertEqual(
                    Baseball.calculate_hit(self.pitch, aim, time).outcome, "strike")
        self.assertEqual(
            Baseball.calculate_hit(self.pitch, (2, 2), 1.85).outcome, "foul")

    def test_all_taken_pitch_locations(self):
        for row in range(5):
            for col in range(5):
                with self.subTest(row=row, col=col):
                    expected = "strike" if 1 <= row <= 3 and 1 <= col <= 3 else "ball"
                    self.assertEqual(Baseball.calculate_hit(
                        Pitch(row, col, 1.6), (2, 2), None).outcome, expected)

    def test_precise_release_and_scatter_clamping(self):
        self.assertEqual(Baseball.release_pitch((1, 3), 0).row, 1)
        self.assertEqual(Baseball.release_pitch((1, 3), 0).col, 3)
        with patch("Baseball.random.randint", return_value=-3):
            pitch = Baseball.release_pitch((0, 0), 0.5)
            self.assertEqual((pitch.row, pitch.col), (0, 0))
        with patch("Baseball.random.randint", return_value=3):
            pitch = Baseball.release_pitch((4, 4), 0.5)
            self.assertEqual((pitch.row, pitch.col), (4, 4))


class HalfInningTests(unittest.TestCase):
    def test_foul_with_two_strikes_then_strikeout_resets_count(self):
        half = HalfInning(balls=2, strikes=2)
        self.assertEqual(half.apply(Contact("foul")), "Foul")
        self.assertEqual((half.strikes, half.outs), (2, 0))
        self.assertEqual(half.apply(Contact("strike")), "Strikeout")
        self.assertEqual((half.balls, half.strikes, half.outs), (0, 0, 1))

    def test_walk_only_advances_forced_runners(self):
        for initial, expected, runs in [
            ([False, False, True], [True, False, True], 0),
            ([True, False, True], [True, True, True], 0),
            ([True, True, False], [True, True, True], 0),
            ([True, True, True], [True, True, True], 1),
        ]:
            with self.subTest(initial=initial):
                half = HalfInning(balls=3, strikes=2, bases=initial)
                self.assertEqual(half.apply(Contact("ball")), "Walk")
                self.assertEqual(half.bases, expected)
                self.assertEqual(half.runs, runs)
                self.assertEqual((half.balls, half.strikes), (0, 0))

    def test_hit_advancement_and_scoring(self):
        for outcome, expected, runs in [
            ("single", [True, True, True], 1),
            ("double", [False, True, True], 2),
            ("triple", [False, False, True], 3),
            ("home run", [False, False, False], 4),
        ]:
            with self.subTest(outcome=outcome):
                half = HalfInning(balls=2, strikes=1, bases=[True, True, True])
                half.apply(Contact(outcome))
                self.assertEqual((half.bases, half.runs), (expected, runs))
                self.assertEqual((half.balls, half.strikes), (0, 0))

    def test_three_outs_end_half_and_reject_more_pitches(self):
        half = HalfInning()
        for _ in range(3):
            half.apply(Contact("out"))
        with self.assertRaises(ValueError):
            half.apply(Contact("single"))


if __name__ == "__main__":
    unittest.main()
