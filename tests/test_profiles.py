import importlib
import json
import tempfile
import unittest
from contextlib import ExitStack, nullcontext
from pathlib import Path
from unittest.mock import patch


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.core = importlib.import_module("game.core")
        self.stats = importlib.import_module("game.stats")
        self.menu = importlib.import_module("game.menu")
        self.main = importlib.import_module("main")
        self.core.SAVE.clear()
        self.core.SAVE.update(
            {
                "global": {"best_score": 0, "best_streak": 0, "games": 0},
                "players": {},
                "current_profile": None,
                "session": {"active": False},
            }
        )
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.save_path = Path(self.temp.name) / "save.json"
        self.hints_path = Path(self.temp.name) / "hints.json"
        self.hints_path.write_text('{"apple":"a fruit"}', encoding="utf-8")
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(
            patch.object(self.core, "SAVE_PATH", str(self.save_path))
        )
        self.stack.enter_context(
            patch.object(self.core, "HINTS_PATH", str(self.hints_path))
        )

    def ui_keys(self, keys):
        self.stack.enter_context(patch.object(self.stats, "Live"))
        self.stack.enter_context(patch.object(self.stats, "keyboard_mode", nullcontext))
        self.stack.enter_context(
            patch.object(self.stats, "key_available", return_value=True)
        )
        self.stack.enter_context(patch.object(self.stats, "read_key", side_effect=keys))

    def seed_player(self):
        self.core.SAVE["players"]["Ada"] = {
            "best_score": 41,
            "preferred_difficulty": "hard",
        }
        self.core.SAVE["current_profile"] = "Ada"
        self.core.SAVE["session"] = {"active": True, "profile": "Ada"}

    def game_keys(self, keys):
        self.core.WORDS[:] = ["apple", "pear"]
        self.core.HINTS.clear()
        self.core.HINTS.update({"apple": "a fruit", "pear": "another fruit"})
        self.stack.enter_context(patch.object(self.core, "Live"))
        self.stack.enter_context(patch.object(self.core, "keyboard_mode", nullcontext))
        self.stack.enter_context(
            patch.object(self.core, "key_available", return_value=True)
        )
        self.stack.enter_context(patch.object(self.core, "read_char", side_effect=keys))
        self.stack.enter_context(patch.object(self.core.time, "sleep"))
        return self.stack.enter_context(patch.object(self.core, "build_ui"))

    def run_main(self, choices):
        self.stack.enter_context(patch.object(self.main, "initialize_game"))
        self.stack.enter_context(
            patch.object(self.main, "show_menu", side_effect=choices)
        )
        self.stack.enter_context(patch.object(self.main, "Console"))
        self.stack.enter_context(patch.object(self.main.time, "sleep"))
        self.main.main()

    def test_setup_creates_profile_and_saves_shared_state(self):
        self.ui_keys(["A", "d", "a", "ENTER"])
        self.assertEqual(self.stats.setup_profile(), "Ada")
        self.assertIs(self.main.SAVE, self.core.SAVE)
        self.assertIs(self.menu.SAVE, self.core.SAVE)
        self.assertIs(self.stats.SAVE, self.core.SAVE)
        self.assertEqual(
            json.loads(self.save_path.read_text())["current_profile"], "Ada"
        )

    def test_existing_profile_name_keeps_earned_stats(self):
        self.seed_player()
        self.ui_keys(["A", "d", "a", "ENTER"])
        self.assertEqual(self.stats.setup_profile(), "Ada")
        self.assertEqual(self.core.SAVE["players"]["Ada"]["best_score"], 41)

    def test_profile_manager_adds_trimmed_name_and_returns(self):
        self.ui_keys(["DOWN", "ENTER", " ", "A", "d", "a", " ", "ENTER", "CTRL_Q"])
        self.stats.profile_menu()
        self.assertEqual(self.core.SAVE["current_profile"], "Ada")
        self.assertIn("Ada", self.core.SAVE["players"])

    def test_setup_can_cancel(self):
        self.ui_keys(["CTRL_Q"])
        self.assertIsNone(self.stats.setup_profile())
        self.assertEqual(self.core.SAVE["players"], {})

    def test_initialize_updates_existing_save_object(self):
        shared = self.core.SAVE
        self.save_path.write_text(json.dumps({"global": {}, "players": {"Ada": {}}}))
        self.core.initialize_game()
        self.assertIs(self.core.SAVE, shared)
        self.assertIs(self.menu.SAVE, shared)
        self.assertEqual(shared["global"]["games"], 0)
        self.assertEqual(shared["players"]["Ada"]["games"], 0)
        self.assertEqual(self.core.WORDS, ["apple"])

    def test_fresh_save_has_profile_and_session_fields(self):
        data = self.core.load_save()
        self.assertIsNone(data["current_profile"])
        self.assertFalse(data["session"]["active"])

    def test_delete_current_profile_clears_resume_state(self):
        self.seed_player()
        self.stack.enter_context(
            patch.object(self.main, "show_reset_menu", return_value=3)
        )
        self.stack.enter_context(
            patch.object(self.main, "select_player_with_preview", return_value="Ada")
        )
        self.stack.enter_context(
            patch.object(self.main, "confirm_action", return_value=True)
        )
        play = self.stack.enter_context(patch.object(self.main, "start_game"))
        self.run_main(["5", "1", "6"])
        self.assertIsNone(self.core.SAVE["current_profile"])
        self.assertFalse(self.core.SAVE["session"]["active"])
        play.assert_called_once_with("medium", None)

    def test_reset_all_clears_profile_and_resume_state(self):
        self.seed_player()
        self.stack.enter_context(
            patch.object(self.main, "show_reset_menu", return_value=0)
        )
        self.stack.enter_context(
            patch.object(self.main, "confirm_action", return_value=True)
        )
        self.run_main(["5", "6"])
        self.assertIsNone(self.core.SAVE["current_profile"])
        self.assertFalse(self.core.SAVE["session"]["active"])

    def test_profile_switch_keeps_shared_state_and_preferred_difficulty(self):
        self.seed_player()
        self.core.SAVE["players"]["Bo"] = {"preferred_difficulty": "easy"}

        def switch():
            self.stats.SAVE["current_profile"] = "Bo"

        self.stack.enter_context(
            patch.object(self.stats, "profile_menu", side_effect=switch)
        )
        difficulty = self.stack.enter_context(
            patch.object(self.main, "show_difficulty_menu", return_value="easy")
        )
        play = self.stack.enter_context(patch.object(self.main, "start_game"))
        self.run_main(["4", "2", "1", "6"])
        self.assertIs(self.main.SAVE, self.core.SAVE)
        difficulty.assert_called_once_with("easy")
        play.assert_called_once_with("easy", "Bo")

    def test_nontext_keys_do_not_enter_the_guess(self):
        render = self.game_keys(["UP", "DOWN", "", "CTRL_Q"])
        self.assertEqual(self.core.start_game("medium", None), "menu")
        self.assertTrue(all(call.args[11] == "" for call in render.call_args_list))

    def test_game_saves_correct_answer_stats_to_the_selected_profile(self):
        self.core.create_profile("Ada")
        self.game_keys(["a", "p", "p", "l", "e", "ENTER", "CTRL_Q"])
        self.core.WORDS[:] = ["apple"]
        self.assertEqual(self.core.start_game("medium", "Ada"), "menu")
        player = json.loads(self.save_path.read_text())["players"]["Ada"]
        self.assertEqual(player["best_score"], 2)
        self.assertEqual(player["correct"], 1)
        self.assertEqual(player["attempts"], 1)

    def test_skipping_a_resumed_word_advances_to_another_word(self):
        self.game_keys(["SKIP", "CTRL_Q"])
        self.core.SAVE["session"] = {
            "active": True,
            "profile": None,
            "word": "apple",
            "scrambled": "paelp",
            "revealed": [False] * 5,
            "score": 0,
            "streak": 0,
            "skips": 3,
            "attempts": 0,
            "difficulty": "medium",
        }
        self.stack.enter_context(patch("builtins.input", return_value="1"))
        self.stack.enter_context(patch("builtins.print"))
        self.assertEqual(self.core.start_game("medium", None), "menu")
        self.assertEqual(self.core.SAVE["session"]["word"], "pear")
        self.assertEqual(self.core.SAVE["session"]["skips"], 2)

    def test_missing_word_pool_returns_to_menu(self):
        self.core.WORDS.clear()
        self.stack.enter_context(patch("builtins.print"))
        self.assertEqual(self.core.start_game("medium", None), "menu")

    def test_resuming_does_not_count_another_game_and_keeps_hint_progress(self):
        self.core.create_profile("Ada")
        self.core.SAVE["players"]["Ada"]["preferred_difficulty"] = "easy"
        self.game_keys(["x", "ENTER", "CTRL_Q", "x", "ENTER", "CTRL_Q"])
        self.core.WORDS[:] = ["apple"]
        self.core.start_game("easy", "Ada")
        with patch("builtins.input", return_value="1"), patch("builtins.print"):
            self.core.start_game("easy", "Ada")
        self.assertEqual(self.core.SAVE["players"]["Ada"]["games"], 1)
        self.assertEqual(self.core.SAVE["players"]["Ada"]["attempts"], 2)
        self.assertEqual(sum(self.core.SAVE["session"]["revealed"]), 1)

    def test_casual_play_records_global_statistics(self):
        self.game_keys(["a", "p", "p", "l", "e", "ENTER", "CTRL_Q"])
        self.core.WORDS[:] = ["apple"]
        self.core.start_game("medium", None)
        self.assertEqual(self.core.SAVE["global"]["best_score"], 2)
        self.assertEqual(self.core.SAVE["global"]["games"], 1)
        self.assertEqual(self.core.SAVE["global"]["correct"], 1)

    def test_resume_keeps_saved_difficulty_when_profile_preference_changes(self):
        self.core.create_profile("Ada")
        render = self.game_keys(["CTRL_Q"])
        self.core.SAVE["session"] = {
            "active": True,
            "profile": "Ada",
            "word": "apple",
            "scrambled": "aplpe",
            "revealed": [False] * 5,
            "score": 0,
            "streak": 0,
            "skips": 7,
            "attempts": 0,
            "difficulty": "easy",
        }
        with patch("builtins.input", return_value="1"), patch("builtins.print"):
            self.core.start_game("medium", "Ada")
        self.assertEqual(render.call_args.args[0], "easy")


if __name__ == "__main__":
    unittest.main()
