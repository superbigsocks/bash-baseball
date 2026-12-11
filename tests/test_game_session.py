import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from Baseball import Contact, Pitch
from GameSession import GameSession, ReturnToMenu


class GameSessionTests(unittest.TestCase):
    def session(self):
        session = GameSession(debug=True)
        session.wait = Mock()
        return session

    def test_three_inning_draw_alternates_roles(self):
        session = self.session()
        session.delivery = Mock(return_value=(Pitch(2, 2, 1.6), Contact("out")))
        session.play_game(Mock())
        roles = [call.args[1] for call in session.delivery.call_args_list]
        self.assertEqual(roles, [role for _ in range(3)
                                for role in [True] * 3 + [False] * 3])
        self.assertIn("Draw!", session.wait.call_args.args[2])

    def test_home_team_walkoff_ends_game(self):
        session = self.session()
        outs = [(Pitch(2, 2, 1.6), Contact("out"))] * 15
        session.delivery = Mock(side_effect=outs + [
            (Pitch(2, 2, 1.6), Contact("home run", 450, 1.0))])
        session.play_game(Mock())
        self.assertEqual(session.delivery.call_count, 16)
        self.assertIn("You 0 - CPU 1", session.wait.call_args.args[2])

    def test_home_team_ahead_skips_final_half(self):
        session = self.session()
        pitch = Pitch(2, 2, 1.6)
        session.delivery = Mock(side_effect=(
            [(pitch, Contact("out"))] * 3
            + [(pitch, Contact("home run", 450, 1.0))]
            + [(pitch, Contact("out"))] * 12))
        session.play_game(Mock())
        self.assertEqual(session.delivery.call_count, 16)
        self.assertTrue(session.delivery.call_args.args[1])
        self.assertIn("Computer wins!", session.wait.call_args.args[2])

    def test_both_practice_modes_reset_after_three_outs(self):
        for batting in (True, False):
            with self.subTest(batting=batting):
                session = self.session()
                session.delivery = Mock(side_effect=[
                    (Pitch(2, 2, 1.6), Contact("out")),
                    (Pitch(2, 2, 1.6), Contact("out")),
                    (Pitch(2, 2, 1.6), Contact("out")),
                    ReturnToMenu(),
                ])
                with self.assertRaises(ReturnToMenu):
                    session.practice(Mock(), batting)
                self.assertIn("O0 Runs:0", session.delivery.call_args.args[2])


if __name__ == "__main__":
    unittest.main()
