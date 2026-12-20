async function loadTasks() {
  const response = await fetch("/api/tasks/list");

  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`);
  }

  const tasks = await response.json();
  const taskList = document.querySelector("#task-list");

  taskList.replaceChildren();

  for (const task of tasks) {
    const item = document.createElement("div");
    item.className = "display-tk";

    const name = document.createElement("h4");
    name.textContent = task.name;

    const description = document.createElement("p");
    description.textContent = task.description;

    const toggleBtn = document.createElement("button");
    toggleBtn.type = "button";
    toggleBtn.textContent = task.finished ? "Reopen" : "Mark Done";
    toggleBtn.addEventListener("click", () => {
      updateTask(task.id, { finsihed: !task.finished }).catch(console.error);
    });

    const deleteBtn = document.createElement("button");
    toggleBtn.type = "button";
    toggleBtn.textContent = task.finshed ? "Reopen" : "Mark Done";
    toggleBtn.addEventListener("click", () => {
      updateTask(task.id, { finished: !task.finished }).catch(console.error);
    });

    item.append(name, description, toggleBtn, deleteBtn);
    taskList.append(item);
  }
}

async function addTask(name, description, finished) {
  const response = await fetch("/api/tasks/new", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, description, finished }),
  });

  if (!response.ok) {
    throw new Error(`POST failed: ${response.status}`);
  }

  await loadTasks();
  return response.json();
}

loadTasks().catch((error) => {
  console.error(error);
});

async function fetchTask(taskId) {
  const response = await fetch(`/api/tasks/${taskId}`);
  if (!response.ok) {
    throw new Error(`GET task ${taskId} failed: ${response.status}`);
  }
  return response.json();
}

async function updateTask(taskId, changes) {
  const response = await fetch(`/api/tasks/${taskId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(changes),
  });
  if (!response.ok) {
    throw new Error(`PATCH task ${taskId} failed: ${response.status}`);
  }
  await loadTasks();
  return response.json();
}

async function deleteTask(taskId) {
  const response = await fetch(`/api/tasks/${taskId}`, {
    method: "DELETE",
  });
  if (!response.ok) {
    throw new Error(`DELETE task ${taskId} failed: ${response.status}`);
  }
  await loadTasks();
}
