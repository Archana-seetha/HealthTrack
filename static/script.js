
const form = document.getElementById("symptomForm");
const descriptionInput = document.getElementById("description");
const severityInput = document.getElementById("severity");
const severityValue = document.getElementById("severityValue");
const message = document.getElementById("message");
const submitButton = document.getElementById("submitButton");

let severityChart = null;

// Display selected severity
severityInput.addEventListener("input", () => {
    severityValue.textContent = severityInput.value + " / 10";
});


// Show messages
function showMessage(text, success = true) {
    message.textContent = text;
    message.style.color = success ? "#16834a" : "#dc3545";
}


// Format timestamp
function formatDate(timestamp) {
    const date = new Date(timestamp);

    return isNaN(date.getTime())
        ? "Invalid date"
        : date.toLocaleString();
}


// Load patient symptoms
async function loadSymptoms() {
    const table = document.getElementById("symptomTable");

    try {
        // Patient is identified through Flask session
        const response = await fetch("/api/symptoms");

        if (!response.ok) {
            throw new Error("Unable to retrieve symptom records.");
        }

        const data = await response.json();
        const symptoms = data.symptoms;

        table.replaceChildren();

        if (symptoms.length === 0) {
            const row = document.createElement("tr");
            const cell = document.createElement("td");

            cell.colSpan = 4;
            cell.className = "empty";
            cell.textContent = "No symptoms recorded yet.";

            row.appendChild(cell);
            table.appendChild(row);
        }

        
symptoms.forEach(symptom => {
    const row = document.createElement("tr");

    const descriptionCell = document.createElement("td");
    descriptionCell.textContent = symptom.description;

    const severityCell = document.createElement("td");
    severityCell.textContent = symptom.severity + " / 10";

    const dateCell = document.createElement("td");
    dateCell.textContent = formatDate(symptom.timestamp);

    // Create Delete button
    const actionCell = document.createElement("td");

    const deleteButton = document.createElement("button");
    deleteButton.textContent = "Delete";
    deleteButton.className = "delete-button";

    deleteButton.addEventListener("click", () => {
        deleteSymptom(symptom.id);
    });

    actionCell.appendChild(deleteButton);

    row.append(
        descriptionCell,
        severityCell,
        dateCell,
        actionCell
    );

    table.appendChild(row);
});

           

        // Update statistics
        document.getElementById("totalLogs").textContent =
            symptoms.length;

        if (symptoms.length > 0) {
            const average = symptoms.reduce(
                (sum, item) => sum + item.severity, 0
            ) / symptoms.length;

            document.getElementById("averageSeverity").textContent =
                average.toFixed(1);

            document.getElementById("latestSeverity").textContent =
                symptoms[symptoms.length - 1].severity + " / 10";
        } else {
            document.getElementById("averageSeverity").textContent = "0.0";
            document.getElementById("latestSeverity").textContent = "--";
        }

    } catch (error) {
        table.replaceChildren();

        const row = document.createElement("tr");
        const cell = document.createElement("td");

        cell.colSpan = 3;
        cell.className = "empty";
        cell.textContent = "Could not load records. Please refresh.";

        row.appendChild(cell);
        table.appendChild(row);

        showMessage(error.message, false);
    }
}


// Submit new symptom
form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const description = descriptionInput.value.trim();
    const severity = Number(severityInput.value);

    if (!description) {
        showMessage("Please enter a symptom description.", false);
        return;
    }

    submitButton.disabled = true;
    submitButton.textContent = "Submitting...";

    try {
        const response = await fetch("/api/symptoms", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            // Do not send patient_id.
            // Flask gets it from the logged-in session.
            body: JSON.stringify({
                description: description,
                severity: severity
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Submission failed.");
        }

        showMessage("Symptom added successfully!");

        form.reset();
        severityValue.textContent = "5 / 10";

        await loadSymptoms();
        await loadTrends();

    } catch (error) {
        showMessage(
            error.message || "Network error. Please try again.",
            false
        );

    } finally {
        submitButton.disabled = false;
        submitButton.textContent = "+ Submit Symptom";
    }
});


// Load 30-day symptom trends
async function loadTrends() {
    try {
        // Patient is identified through Flask session
        const response = await fetch("/api/symptoms/trends");

        if (!response.ok) {
            throw new Error("Unable to load symptom trends.");
        }

        const data = await response.json();

        const labels = data.trends.map(item => item.date);
        const values = data.trends.map(item => item.average_severity);

        const ctx = document.getElementById("severityChart");

        if (severityChart) {
            severityChart.destroy();
        }

        severityChart = new Chart(ctx, {
            type: "line",

            data: {
                labels: labels,

                datasets: [{
                    label: "Average Severity",
                    data: values,
                    borderColor: "#176084",
                    backgroundColor: "rgba(23, 96, 132, 0.12)",
                    fill: true,
                    tension: 0.35,
                    pointRadius: 5
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                scales: {
                    y: {
                        min: 0,
                        max: 10,
                        title: {
                            display: true,
                            text: "Severity (1-10)"
                        }
                    },

                    x: {
                        title: {
                            display: true,
                            text: "Date"
                        }
                    }
                }
            }
        });

    } catch (error) {
    console.error("Trend loading error:", error);

    document.getElementById("trendMessage").textContent =
        "Unable to load symptom trends. Please try again later.";
}
}


async function deleteSymptom(symptomId) {
    const confirmed = confirm(
        "Are you sure you want to delete this symptom record?"
    );

    if (!confirmed) {
        return;
    }

    try {
        const response = await fetch(`/api/symptoms/${symptomId}`, {
            method: "DELETE"
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to delete symptom.");
        }

        showMessage("Symptom deleted successfully!");

        await loadSymptoms();
        await loadTrends();

    } catch (error) {
        showMessage(error.message, false);
    }
}


// Initialize dashboard
loadSymptoms();
loadTrends();
