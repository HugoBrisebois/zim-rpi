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

loadTasks().catch((error) => {
    console.error(error);
});