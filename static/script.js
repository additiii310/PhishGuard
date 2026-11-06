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

    } catch (error) {
        result.textContent = error.message;
        result.classList.add("error");
    }
});