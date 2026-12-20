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

    item.append(name, description);
    taskList.append(item);
  }
}

async function addTask(name, descriptiion, finished) {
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
