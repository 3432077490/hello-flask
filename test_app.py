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


class TestSnakeIdleGate(unittest.TestCase):
    """Issue #12: /game 待机开局闸门 + 底部冗余链接删除契约"""

    def setUp(self):
        self.client = app.test_client()
        self.client.testing = True

    def test_game_idle_gate_before_start(self):
        r = self.client.get("/game")
        html = r.data.decode("utf-8")
        self.assertIn("开始游戏", html)  # 待机 overlay 的开局入口文案
        js = self.client.get("/static/game/game.js")
        self.assertEqual(js.status_code, 200)
        js_text = js.data.decode("utf-8")
        self.assertIn('"idle"', js_text)      # idle 待机态进入状态机
        self.assertIn("prepareIdle", js_text)  # 加载只布景不开局
        self.assertIn("开始游戏", js_text)     # 待机 overlay 按钮文案

    def test_game_page_no_back_link(self):
        r = self.client.get("/game")
        html = r.data.decode("utf-8")
        self.assertNotIn("返回首页", html)
        self.assertNotIn('class="back"', html)
        css = self.client.get("/static/game/game.css")
        self.assertEqual(css.status_code, 200)
        self.assertNotIn(".back", css.data.decode("utf-8"))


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


class TestSiteNavigation(unittest.TestCase):
    """Issue #10: 三页面统一顶部导航栏契约（存在性/互链/当前页高亮/窄屏 wrap）"""

    NAV_PAGES = ("/", "/game", "/guess")

    def setUp(self):
        self.client = app.test_client()
        self.client.testing = True

    def test_nav_present_with_three_links_on_all_pages(self):
        for page in self.NAV_PAGES:
            r = self.client.get(page)
            self.assertEqual(r.status_code, 200, page)
            html = r.data.decode("utf-8")
            self.assertIn('class="site-nav"', html, page)
            for href in ("/", "/game", "/guess"):
                self.assertIn(f'href="{href}"', html, page)
            for label in ("心情记录", "贪吃蛇", "猜数字"):
                self.assertIn(label, html, page)

    def test_nav_active_marks_current_page(self):
        r = self.client.get("/")
        self.assertRegex(
            r.data.decode("utf-8"), r'class="nav-link nav-active"[^>]*href="/"'
        )
        r = self.client.get("/guess")
        self.assertRegex(
            r.data.decode("utf-8"), r'class="nav-link nav-active"[^>]*href="/guess"'
        )

    def test_nav_active_on_game_page_via_inline_script(self):
        r = self.client.get("/game")
        html = r.data.decode("utf-8")
        self.assertIn("location.pathname", html)
        self.assertIn("nav-active", html)

    def test_nav_wraps_for_narrow_viewports(self):
        for page in ("/", "/guess"):
            r = self.client.get(page)
            self.assertIn("flex-wrap:wrap", r.data.decode("utf-8"), page)
        css = self.client.get("/static/game/game.css")
        self.assertEqual(css.status_code, 200)
        css_text = css.data.decode("utf-8")
        self.assertIn(".site-nav", css_text)
        self.assertIn("flex-wrap:wrap", css_text)


if __name__ == "__main__":
    unittest.main()
