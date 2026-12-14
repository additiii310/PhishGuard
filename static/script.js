const scanForm = document.getElementById("scanForm");

scanForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const url = document.getElementById("urlInput").value.trim();
    const result = document.getElementById("result");

    result.textContent = "🔍 Analyzing URL...";
    result.className = "result";

    try {
        const response = await fetch("/api/scan", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ url: url })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to analyze URL.");
        }

        const probability = data.phishing_probability;
        const resultText = data.result;
        const riskLevel = data.risk_level;

        result.textContent =
            `Result: ${resultText} | ` +
            `Phishing Probability: ${probability}% | ` +
            `Risk Level: ${riskLevel}`;

        if (resultText === "Potential Phishing") {
            result.classList.add("danger");
        } else {
            result.classList.add("safe");
        }

        console.log("PhishGuard ML Results:", data);
        await loadHistory();

    } catch (error) {
        result.textContent = error.message;
        result.classList.add("error");
    }
});
async function loadHistory() {
    const historyList = document.getElementById("historyList");

    historyList.textContent = "Loading scan history...";

    try {
        const response = await fetch("/api/history");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to load history.");
        }

        if (data.history.length === 0) {
            historyList.textContent = "No scan history available.";
            return;
        }

        historyList.innerHTML = "";

        data.history.forEach(scan => {
            const item = document.createElement("div");
            item.className = "history-item";

            const url = document.createElement("p");
            url.textContent = scan.url;

            const details = document.createElement("p");
            details.textContent =
                `${scan.result} | ${scan.phishing_probability}% | ${scan.risk_level}`;

            const date = document.createElement("small");
            date.textContent = scan.scanned_at;

            item.append(url, details, date);
            historyList.appendChild(item);
        });

    } catch (error) {
        historyList.textContent = error.message;
    }
}

document.getElementById("refreshHistory")
    .addEventListener("click", loadHistory);

loadHistory();