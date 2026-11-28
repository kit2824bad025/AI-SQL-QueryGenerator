const HISTORY_API_URL = "http://127.0.0.1:8000/history";

const historyContainer =
    document.getElementById("historyContainer");

const historyCount =
    document.getElementById("historyCount");

const refreshBtn =
    document.getElementById("refreshBtn");


async function loadHistory() {
     
    historyContainer.innerHTML = `
        <p class="loading-message">
            Loading query history...
        </p>
    `;

    try {
        const response = await fetch(HISTORY_API_URL);

        if (!response.ok) {

            throw new Error(
                `Server error: ${response.status}`
            );

        }
 
        const result = await response.json();

        const history = result.history || [];

        historyContainer.innerHTML = "";

        historyCount.textContent = 
            `${history.length} queries`;
             
        if (history.length === 0) {

            historyContainer.innerHTML = `
                <p class="empty-message">
                    No query history found.
                </p>
            `;

            return;
        }


        // Display history records
        history.forEach(function (item) {

            const card =
                document.createElement("article");

            card.className = "history-card";
            const header =
                document.createElement("div");
            
            header.className = "history-header";
            // User question
            const question =
                document.createElement("div");

            question.className = "history-question";

            question.textContent =
                item.user_question;


            // Status
            const status =
                document.createElement("span");

            status.className =
                "history-status " +
                (item.success
                    ? "success-badge"
                    : "error-badge");

            status.textContent =
                item.success ? "Success" : "Failed";


            header.appendChild(question);
            header.appendChild(status);


            // SQL label
            const sqlLabel =
                document.createElement("div");

            sqlLabel.className = "history-label";

            sqlLabel.textContent =
                "Generated SQL";


            // SQL output
            const sql =
                document.createElement("pre");

            sql.className = "history-sql";

            sql.textContent =
                item.generated_sql ||
                "No SQL query generated.";


            // Message
            const message =
                document.createElement("p");

            message.className = "history-message";

            message.textContent =
                item.message || "No message";


            // Date
            const date =
                document.createElement("small");

            date.className = "history-date";

            date.textContent =
                "Created: " +
                (item.created_at || "Unknown");


            // Add elements to card
            card.appendChild(header);

            card.appendChild(sqlLabel);

            card.appendChild(sql);

            card.appendChild(message);

            card.appendChild(date);


            // Add card to page
            historyContainer.appendChild(card);

        });

    } catch (error) {

        console.error("History error:", error);

        historyContainer.innerHTML = "";

        const errorMessage =
            document.createElement("p");

        errorMessage.className = "error-message";

        errorMessage.textContent =
            "Unable to load history. " +
            "Check whether FastAPI is running.";

        historyContainer.appendChild(errorMessage);

        historyCount.textContent = "0 queries";

    }

}


// Refresh history
refreshBtn.addEventListener(
    "click",
    loadHistory
);


// Load history when page opens
loadHistory();