/* Issue #4 贪吃蛇：Canvas + 原生 JS，rAF + 固定节拍（150ms）游戏循环 */
(function () {
  "use strict";

  var COLS = 20, ROWS = 20, CELL = 20;
  var TICK_MS = 150;
  var COLORS = {
    board: "#101828",
    grid: "#182238",
    snakeBody: "#58d68d",
    snakeHead: "#9ef0b6",
    food: "#ff5d5d"
  };
  var KEY_DIRS = {
    ArrowUp: { x: 0, y: -1 },
    ArrowDown: { x: 0, y: 1 },
    ArrowLeft: { x: -1, y: 0 },
    ArrowRight: { x: 1, y: 0 }
  };

  var canvas = document.getElementById("board");
  var ctx = canvas.getContext("2d");
  var scoreEl = document.getElementById("score");
  var lengthEl = document.getElementById("length");
  var overlayEl = document.getElementById("overlay");
  var overlayTitleEl = document.getElementById("overlayTitle");
  var overlayTextEl = document.getElementById("overlayText");
  var restartBtn = document.getElementById("restartBtn");

  var snake, direction, directionQueue, food, score, state; // state: "idle" | "running" | "over" | "won"

  function reset() {
    snake = [
      { x: 9, y: 10 },
      { x: 8, y: 10 },
      { x: 7, y: 10 }
    ];
    direction = { x: 1, y: 0 };
    directionQueue = [];
    score = 0;
    state = "running";
    placeFood();
    updateHud();
    overlayEl.hidden = true;
  }

  // Issue #12: 进入页面先待机（画面静止不开局），点「开始游戏」/空格/回车才 reset 开局
  function prepareIdle() {
    snake = [
      { x: 9, y: 10 },
      { x: 8, y: 10 },
      { x: 7, y: 10 }
    ];
    direction = { x: 1, y: 0 };
    directionQueue = [];
    score = 0;
    state = "idle";
    placeFood();
    updateHud();
    showOverlay("准备开始", "点「开始游戏」或按 空格 / 回车 开局", "开始游戏");
  }

  function updateHud() {
    scoreEl.textContent = score;
    lengthEl.textContent = snake.length;
  }

  function occupied(x, y) {
    return snake.some(function (seg) { return seg.x === x && seg.y === y; });
  }

  function placeFood() {
    var free = [];
    for (var y = 0; y < ROWS; y++) {
      for (var x = 0; x < COLS; x++) {
        if (!occupied(x, y)) free.push({ x: x, y: y });
      }
    }
    if (!free.length) {           // 棋盘被蛇填满：通关
      food = null;
      state = "won";
      showOverlay("通关！", "得分 " + score + " · 长度 " + snake.length, "再来一局（空格）");
      return;
    }
    food = free[Math.floor(Math.random() * free.length)];
  }

  function step() {
    if (directionQueue.length) direction = directionQueue.shift();
    var head = { x: snake[0].x + direction.x, y: snake[0].y + direction.y };

    // 撞墙判负
    if (head.x < 0 || head.x >= COLS || head.y < 0 || head.y >= ROWS) {
      return gameOver();
    }
    // 撞自身判负（不吃时尾部本拍会腾出，尾格不算碰撞）
    var eating = food && head.x === food.x && head.y === food.y;
    var body = eating ? snake : snake.slice(0, -1);
    if (body.some(function (seg) { return seg.x === head.x && seg.y === head.y; })) {
      return gameOver();
    }

    snake.unshift(head);
    if (eating) {
      score++;
      updateHud();
      placeFood();
    } else {
      snake.pop();
    }
  }

  function gameOver() {
    state = "over";
    showOverlay("游戏结束", "得分 " + score + " · 长度 " + snake.length, "重新开始（空格）");
  }

  function showOverlay(title, text, btn) {
    overlayTitleEl.textContent = title;
    overlayTextEl.textContent = text;
    restartBtn.textContent = btn;
    overlayEl.hidden = false;
  }

  function queueDirection(dir) {
    if (state !== "running") return;
    var last = directionQueue.length ? directionQueue[directionQueue.length - 1] : direction;
    if (dir.x === -last.x && dir.y === -last.y) return; // 禁 180° 掉头
    if (dir.x === last.x && dir.y === last.y) return;   // 重复方向
    if (directionQueue.length < 2) directionQueue.push(dir);
  }

  function draw() {
    ctx.fillStyle = COLORS.board;
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    ctx.strokeStyle = COLORS.grid;
    ctx.lineWidth = 1;
    for (var g = 1; g < COLS; g++) {
      ctx.beginPath(); ctx.moveTo(g * CELL + 0.5, 0); ctx.lineTo(g * CELL + 0.5, canvas.height); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, g * CELL + 0.5); ctx.lineTo(canvas.width, g * CELL + 0.5); ctx.stroke();
    }

    if (food) {
      ctx.fillStyle = COLORS.food;
      ctx.beginPath();
      ctx.arc(food.x * CELL + CELL / 2, food.y * CELL + CELL / 2, CELL / 2 - 3, 0, Math.PI * 2);
      ctx.fill();
    }

    snake.forEach(function (seg, i) {
      ctx.fillStyle = i === 0 ? COLORS.snakeHead : COLORS.snakeBody;
      ctx.fillRect(seg.x * CELL + 1, seg.y * CELL + 1, CELL - 2, CELL - 2);
    });
  }

  document.addEventListener("keydown", function (e) {
    var dir = KEY_DIRS[e.key];
    if (dir) {
      e.preventDefault(); // 游戏进行中阻止方向键滚动页面
      if (state === "running") {
        queueDirection(dir);
      } else if (state !== "idle") {
        reset(); // 结束后按方向键也可重开（idle 待机态方向键不开局，防误触）
      }
    } else if ((e.key === " " || e.key === "Enter") && state !== "running") {
      e.preventDefault();
      reset(); // idle 开局 / 结束后重开
    }
  });

  restartBtn.addEventListener("click", function () {
    if (state !== "running") reset(); // idle 开局 / 结束后重开
  });

  prepareIdle();
  var prev = performance.now();
  var acc = 0;
  requestAnimationFrame(function frame(now) {
    if (state === "running") {
      acc += now - prev;
      if (acc > TICK_MS * 3) acc = TICK_MS * 3; // 标签页失焦恢复后限制追帧，避免连跑致死
      while (acc >= TICK_MS && state === "running") {
        step();
        acc -= TICK_MS;
      }
    }
    prev = now;
    draw();
    requestAnimationFrame(frame);
  });
})();
