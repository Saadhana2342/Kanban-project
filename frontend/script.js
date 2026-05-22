/* ── Boards Page ──────────────────────────────────── */

async function loadBoards() {
  const container = document.getElementById("boardsList");
  try {
    const res = await fetch("/boards");
    const boards = await res.json();
    if (!boards.length) {
      container.innerHTML = '<p class="loading-text">No boards yet. Create one above!</p>';
      return;
    }
    container.innerHTML = "";
    boards.forEach(board => container.appendChild(buildBoardCard(board)));
  } catch (err) {
    container.innerHTML = '<p class="error-msg">Failed to load boards.</p>';
  }
}

function buildBoardCard(board) {
  const card = document.createElement("div");
  card.className = "board-card";
  card.innerHTML = `
    <h3>${escHtml(board.name)}</h3>
    <p class="board-meta">Created ${formatDate(board.created_at)}</p>
    <div class="board-actions">
      <button class="btn btn-primary btn-sm" onclick="openBoard(${board.id})">Open</button>
      <button class="btn btn-danger btn-sm"  onclick="deleteBoard(${board.id})">Delete</button>
    </div>
  `;
  return card;
}

async function createBoard() {
  const input = document.getElementById("boardNameInput");
  const errEl = document.getElementById("boardError");
  errEl.textContent = "";
  const name = input.value.trim();
  if (!name) { errEl.textContent = "Board name is required."; return; }
  try {
    const res = await fetch("/boards", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name })
    });
    if (!res.ok) throw new Error("Failed to create board");
    input.value = "";
    loadBoards();
  } catch (err) {
    errEl.textContent = err.message;
  }
}

async function deleteBoard(id) {
  if (!confirm("Delete this board and all its tasks?")) return;
  await fetch(`/boards/${id}`, { method: "DELETE" });
  loadBoards();
}

function openBoard(id) {
  window.location.href = `/board?id=${id}`;
}

/* ── Board (Tasks) Page ───────────────────────────── */

async function loadBoard(boardId) {
  const title = document.getElementById("boardTitle");
  try {
    const res = await fetch("/boards");
    const boards = await res.json();
    const board = boards.find(b => b.id === parseInt(boardId));
    title.textContent = board ? board.name : "Board";
  } catch {
    title.textContent = "Board";
  }
}

async function loadTasks(boardId) {
  clearColumns();
  try {
    const res = await fetch(`/tasks?board_id=${boardId}`);
    const tasks = await res.json();
    const counts = { todo: 0, doing: 0, done: 0 };

    if (!tasks.length) {
      ["todo","doing","done"].forEach(s => {
        document.getElementById(`list-${s}`).innerHTML = '<p class="empty-col">No tasks yet.</p>';
      });
    } else {
      tasks.forEach(task => {
        const col = document.getElementById(`list-${task.status}`);
        if (col) {
          const placeholder = col.querySelector(".empty-col");
          if (placeholder) placeholder.remove();
          col.appendChild(buildTaskCard(task, boardId));
          counts[task.status]++;
        }
      });
      ["todo","doing","done"].forEach(s => {
        if (!counts[s]) document.getElementById(`list-${s}`).innerHTML = '<p class="empty-col">No tasks yet.</p>';
      });
    }

    document.getElementById("count-todo").textContent  = counts.todo;
    document.getElementById("count-doing").textContent = counts.doing;
    document.getElementById("count-done").textContent  = counts.done;
  } catch (err) { console.error(err); }
}

function clearColumns() {
  ["todo","doing","done"].forEach(s => {
    document.getElementById(`list-${s}`).innerHTML = '<p class="empty-col">No tasks yet.</p>';
    document.getElementById(`count-${s}`).textContent = "0";
  });
}

function buildTaskCard(task, boardId) {
  const card = document.createElement("div");
  card.className = "task-card";
  const moveButtons = ["todo","doing","done"]
    .filter(s => s !== task.status)
    .map(s => `<button class="btn btn-move btn-sm" onclick="moveTask(${task.id},'${s}',${boardId})">→ ${s.toUpperCase()}</button>`)
    .join("");
  card.innerHTML = `
    <h4>${escHtml(task.title)}</h4>
    ${task.description ? `<p class="task-desc">${escHtml(task.description)}</p>` : ""}
    <p class="task-date">${formatDate(task.created_at)}</p>
    <div class="task-actions">
      ${moveButtons}
      <button class="btn btn-danger btn-sm" onclick="deleteTask(${task.id},${boardId})">🗑 Delete</button>
    </div>
  `;
  return card;
}

async function createTask() {
  const params  = new URLSearchParams(window.location.search);
  const boardId = parseInt(params.get("id"));
  const errEl   = document.getElementById("taskError");
  errEl.textContent = "";
  const title       = document.getElementById("taskTitle").value.trim();
  const description = document.getElementById("taskDescription").value.trim();
  const status      = document.getElementById("taskStatus").value;
  if (!title) { errEl.textContent = "Task title is required."; return; }
  try {
    const res = await fetch("/tasks", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, description, status, board_id: boardId })
    });
    if (!res.ok) throw new Error("Failed to create task");
    document.getElementById("taskTitle").value = "";
    document.getElementById("taskDescription").value = "";
    loadTasks(boardId);
  } catch (err) { errEl.textContent = err.message; }
}

async function deleteTask(taskId, boardId) {
  if (!confirm("Delete this task?")) return;
  await fetch(`/tasks/${taskId}`, { method: "DELETE" });
  loadTasks(boardId);
}

async function moveTask(taskId, newStatus, boardId) {
  try {
    const res = await fetch(`/tasks/${taskId}/move`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: newStatus })
    });
    if (!res.ok) throw new Error("Move failed");
    loadTasks(boardId);
  } catch (err) { alert(err.message); }
}

/* ── Helpers ──────────────────────────────────────── */
function escHtml(str) {
  return String(str).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}
function formatDate(iso) {
  return new Date(iso).toLocaleDateString("en-IN", { day:"numeric", month:"short", year:"numeric" });
}