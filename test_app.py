"""心情追踪器单元测试"""
import unittest
from app import app


class TestMoodTracker(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()
        self.client.testing = True

    def test_health(self):
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["status"], "ok")

    def test_index(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)

    def test_record_and_get_moods(self):
        r = self.client.post("/api/moods", json={"score": 5, "note": "great day"})
        self.assertEqual(r.status_code, 201)
        data = r.get_json()
        self.assertEqual(data["score"], 5)
        self.assertEqual(data["note"], "great day")

        r = self.client.get("/api/moods")
        self.assertEqual(r.status_code, 200)
        moods = r.get_json()
        self.assertTrue(len(moods) >= 1)

    def test_invalid_score(self):
        r = self.client.post("/api/moods", json={"score": 99})
        self.assertEqual(r.status_code, 400)

    def test_stats(self):
        self.client.post("/api/moods", json={"score": 3})
        r = self.client.get("/api/stats")
        self.assertEqual(r.status_code, 200)
        data = r.get_json()
        self.assertIn("total", data)
        self.assertIn("avg", data)
        self.assertIn("distribution", data)


class TestSnakeGame(unittest.TestCase):
    """Issue #4: /game 贪吃蛇游戏页路由与静态资源契约"""

    def setUp(self):
        self.client = app.test_client()
        self.client.testing = True

    def test_game_page_served(self):
        r = self.client.get("/game")
        self.assertEqual(r.status_code, 200)
        self.assertIn("text/html", r.headers["Content-Type"])
        self.assertIn(b"<canvas", r.data)
        self.assertIn(b"static/game/game.css", r.data)
        self.assertIn(b"static/game/game.js", r.data)

    def test_game_static_assets_served(self):
        css = self.client.get("/static/game/game.css")
        self.assertEqual(css.status_code, 200)
        self.assertIn("text/css", css.headers["Content-Type"])

        js = self.client.get("/static/game/game.js")
        self.assertEqual(js.status_code, 200)
        self.assertIn("javascript", js.headers["Content-Type"])
        self.assertIn(b"requestAnimationFrame", js.data)
        self.assertIn(b"ArrowUp", js.data)


class TestGuessGame(unittest.TestCase):
    """Issue #8: /guess 猜数字游戏路由契约（session 维护目标数与次数）"""

    def setUp(self):
        self.client = app.test_client()
        self.client.testing = True

    def _set_round(self, target, count=0, won=False):
        """预置一局状态，实现确定性反馈断言"""
        with self.client.session_transaction() as sess:
            sess["guess_target"] = target
            sess["guess_count"] = count
            sess["guess_won"] = won

    def _get_round(self):
        with self.client.session_transaction() as sess:
            return sess.get("guess_target"), sess.get("guess_count"), sess.get("guess_won")

    def test_guess_page_served(self):
        r = self.client.get("/guess")
        self.assertEqual(r.status_code, 200)
        self.assertIn("text/html", r.headers["Content-Type"])
        self.assertIn("猜数字".encode("utf-8"), r.data)
        self.assertIn(b"<form", r.data)
        self.assertIn(b'name="guess"', r.data)

    def test_guess_new_round_target_in_range(self):
        r = self.client.get("/guess")
        self.assertEqual(r.status_code, 200)
        target, count, won = self._get_round()
        self.assertTrue(1 <= target <= 100)
        self.assertEqual(count, 0)

    def test_guess_restart_resets_round(self):
        self._set_round(50, count=7, won=True)
        r = self.client.get("/guess?new=1")
        self.assertEqual(r.status_code, 200)
        target, count, won = self._get_round()
        self.assertTrue(1 <= target <= 100)
        self.assertEqual(count, 0)
        self.assertFalse(won)

    def test_guess_feedback_high_low_win_with_count(self):
        self._set_round(50)
        r = self.client.get("/guess?guess=60")
        self.assertIn("大了".encode("utf-8"), r.data)
        r = self.client.get("/guess?guess=40")
        self.assertIn("小了".encode("utf-8"), r.data)
        r = self.client.get("/guess?guess=50")
        self.assertIn("猜中了".encode("utf-8"), r.data)
        self.assertIn("3 次".encode("utf-8"), r.data)
        _, count, won = self._get_round()
        self.assertEqual(count, 3)
        self.assertTrue(won)

    def test_guess_invalid_input_not_counted(self):
        self._set_round(50)
        r = self.client.get("/guess?guess=abc")
        self.assertIn("1-100".encode("utf-8"), r.data)
        r = self.client.get("/guess?guess=101")
        self.assertIn("1-100".encode("utf-8"), r.data)
        _, count, _ = self._get_round()
        self.assertEqual(count, 0)

    def test_guess_after_win_round_over(self):
        self._set_round(50, count=2, won=True)
        r = self.client.get("/guess?guess=50")
        self.assertIn("本局已结束".encode("utf-8"), r.data)
        _, count, won = self._get_round()
        self.assertEqual(count, 2)
        self.assertTrue(won)


if __name__ == "__main__":
    unittest.main()
