
const form = document.getElementById("matrixForm");
const filter = document.getElementById("filter");
const sort = document.getElementById("sort");
const table = document.getElementById("history");
const result = document.getElementById("result");

// Преобразование матрицы в текст
function matrixText(matrix) {
    return matrix.map(row => row.join(" ")).join("\n");
}

// Загрузка истории операций
async function loadHistory() {
    const response = await fetch("/api/operations");
    let operations = await response.json();

    if (sort.value === "new") {
        operations.reverse();
    }

    table.innerHTML = "";

    for (let op of operations) {
        if (filter.value && op.deleted_column != filter.value) {
            continue;
        }

        const row = table.insertRow();

        row.insertCell().textContent = op.id;
        row.insertCell().textContent = matrixText(op.source_matrix);
        row.insertCell().textContent = op.deleted_column;
        row.insertCell().textContent = matrixText(op.result_matrix);
        row.insertCell().textContent =
            new Date(op.created_at).toLocaleString("ru-RU");
    }
}

// Обработка матрицы
form.onsubmit = async function (event) {
    event.preventDefault();

    const text = document.getElementById("matrix").value;
    const column = Number(document.getElementById("column").value);

    const matrix = text.trim().split("\n").map(
        row => row.trim().split(/\s+/).map(Number)
    );

    const response = await fetch("/api/operations", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({matrix, column})
    });

    const data = await response.json();

    if (response.ok) {
        result.textContent = matrixText(data.result_matrix);
        loadHistory();
    } else {
        result.textContent = data.error;
    }
};

// Сохранение настроек
function saveSettings() {
    localStorage.setItem("filter", filter.value);
    localStorage.setItem("sort", sort.value);
    loadHistory();
}

// Восстановление настроек
filter.value = localStorage.getItem("filter") || "";
sort.value = localStorage.getItem("sort") || "new";

filter.oninput = saveSettings;
sort.onchange = saveSettings;

loadHistory();
