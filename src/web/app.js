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
      updateTask(task.id, { finished: !task.finished }).catch(console.error);
    });

    const deleteBtn = document.createElement("button");
    deleteBtn.type = "button";
    deleteBtn.textContent = "Delete";
    deleteBtn.addEventListener("click", () => {
      deleteTask(task.id).catch(console.error);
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

async function fetchTask(taskId) {
  const response = await fetch(`/api/tasks/${taskId}`);
  if (!response.ok) {
    throw new Error(`GET task ${taskId} failed: ${response.status}`);
  }
  return response.json();
}

async function updateTask(taskId, changes) {
  const response = await fetch(`/api/tasks/update/${taskId}`, {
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

document.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("#add-task-form");
  const nameInput = document.querySelector("#name");
  const descInput = document.querySelector("#description");
  const finishedInput = document.querySelector("#finished");

  if (form) {
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      try {
        await addTask(
          nameInput.value.trim(),
          descInput.value.trim(),
          finishedInput.checked,
        );
        form.reset();
      } catch (error) {
        console.error(error);
      }
    });
  }

  loadTasks().catch(console.error);
});
