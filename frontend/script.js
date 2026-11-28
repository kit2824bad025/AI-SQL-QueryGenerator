const API_URL = "http://127.0.0.1:8000/ask";

// =====================================================
// Get HTML Elements
// =====================================================

const questionInput = document.getElementById("question");
const generateBtn = document.getElementById("generateBtn");
const clearBtn = document.getElementById("clearBtn");
const copyBtn = document.getElementById("copyBtn");

const statusMessage = document.getElementById("status");
const sqlOutput = document.getElementById("sqlOutput");
const resultsContainer = document.getElementById("results");

// IMPORTANT:
// index.html uses id="recordCount"
const resultCount = document.getElementById("recordCount");


// =====================================================
// Show Status Message
// =====================================================

function showStatus(message, type) {

    if (!statusMessage) {
        return;
    }

    statusMessage.textContent = message;
    statusMessage.className = "status " + type;
}


// =====================================================
// Display Generated SQL
// =====================================================

function displaySQL(sql) {

    if (!sqlOutput) {
        return;
    }

    sqlOutput.textContent =
        sql || "No SQL query generated.";
}


// =====================================================
// Display Query Results
// =====================================================

function displayResults(data) {

    if (!resultsContainer) {
        return;
    }

    resultsContainer.innerHTML = "";


    // No results
    if (!data || data.length === 0) {

        resultsContainer.innerHTML = `
            <p class="no-results">
                No results found.
            </p>
        `;

        if (resultCount) {
            resultCount.textContent = "0 rows";
        }

        return;
    }


    // Display row count
    if (resultCount) {
        resultCount.textContent = `${data.length} rows`;
    }


    // Create table
    const table = document.createElement("table");

    table.className = "results-table";


    // =================================================
    // Table Header
    // =================================================

    const thead = document.createElement("thead");

    const headerRow = document.createElement("tr");


    Object.keys(data[0]).forEach(function (column) {

        const th = document.createElement("th");

        th.textContent = column;

        headerRow.appendChild(th);

    });


    thead.appendChild(headerRow);

    table.appendChild(thead);


    // =================================================
    // Table Body
    // =================================================

    const tbody = document.createElement("tbody");


    data.forEach(function (row) {

        const tableRow = document.createElement("tr");


        Object.keys(data[0]).forEach(function (column) {

            const td = document.createElement("td");

            const value = row[column];


            if (
                value === null ||
                value === undefined
            ) {

                td.textContent = "";

            } else {

                td.textContent = String(value);

            }


            tableRow.appendChild(td);

        });


        tbody.appendChild(tableRow);

    });


    table.appendChild(tbody);

    resultsContainer.appendChild(table);
}


// =====================================================
// Generate SQL
// =====================================================

async function generateSQL() {

    // Get user question
    const question = questionInput.value.trim();


    // =================================================
    // Check Empty Question
    // =================================================

    if (!question) {

        showStatus(
            "Please enter a question first.",
            "error"
        );

        return;
    }


    // =================================================
    // Disable Generate Button
    // =================================================

    generateBtn.disabled = true;

    generateBtn.textContent = "Generating...";


    // =================================================
    // Show Loading Status
    // =================================================

    showStatus(
        "Generating SQL and fetching results...",
        "loading"
    );


    displaySQL("Generating SQL...");


    resultsContainer.innerHTML = `
        <p class="empty-message">
            Processing your question...
        </p>
    `;


    if (resultCount) {
        resultCount.textContent = "Loading...";
    }


    // =================================================
    // Send Request to FastAPI
    // =================================================

    try {

        const response = await fetch(API_URL, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                question: question
            })

        });


        // =================================================
        // Check Server Response
        // =================================================

        if (!response.ok) {

            let errorMessage =
                `Server error: ${response.status}`;

            try {

                const errorData =
                    await response.json();

                if (errorData.detail) {
                    errorMessage =
                        errorData.detail;
                }

            } catch (error) {

                // Ignore JSON parsing error

            }


            throw new Error(errorMessage);
        }


        // =================================================
        // Convert Response to JSON
        // =================================================

        const result =
            await response.json();


        console.log("Backend response:", result);


        // =================================================
        // Display Generated SQL
        // =================================================

        displaySQL(
            result.generated_sql
        );


        // =================================================
        // Check Query Result
        // =================================================

        if (!result.success) {

            showStatus(
                result.message ||
                "Query execution failed.",
                "error"
            );


            resultsContainer.innerHTML = `
                <p class="no-results">
                    ${
                        result.message ||
                        "No results available."
                    }
                </p>
            `;


            if (resultCount) {
                resultCount.textContent = "0 rows";
            }


            return;
        }


        // =================================================
        // Display Successful Results
        // =================================================

        displayResults(
            result.data
        );


        // =================================================
        // Success Message
        // =================================================

        showStatus(
            "SQL generated and executed successfully.",
            "success"
        );

    }


    // =================================================
    // Error Handling
    // =================================================

    catch (error) {

        console.error(
            "Frontend error:",
            error
        );


        showStatus(
            "Unable to connect to the backend or process the request.",
            "error"
        );


        displaySQL(
            "No SQL query available."
        );


        resultsContainer.innerHTML = `
            <p class="no-results">
                ${error.message}
            </p>
        `;


        if (resultCount) {
            resultCount.textContent = "0 rows";
        }

    }


    // =================================================
    // Enable Button Again
    // =================================================

    finally {

        generateBtn.disabled = false;

        generateBtn.textContent =
            "Generate SQL";

    }
}


// =====================================================
// Clear Form
// =====================================================

function clearForm() {

    questionInput.value = "";


    statusMessage.textContent = "";

    statusMessage.className = "status";


    sqlOutput.textContent =
        "SQL query will appear here.";


    resultsContainer.innerHTML = `
        <p class="empty-message">
            Your query results will appear here.
        </p>
    `;


    if (resultCount) {
        resultCount.textContent = "0 rows";
    }
}


// =====================================================
// Copy SQL
// =====================================================

async function copySQL() {

    const sql =
        sqlOutput.textContent.trim();


    // No SQL available
    if (
        !sql ||
        sql === "SQL query will appear here." ||
        sql === "Generating SQL..." ||
        sql === "No SQL query available."
    ) {

        showStatus(
            "There is no SQL query to copy.",
            "error"
        );

        return;
    }


    try {

        await navigator.clipboard.writeText(sql);


        showStatus(
            "SQL query copied to clipboard.",
            "success"
        );

    }


    catch (error) {

        console.error(
            "Copy error:",
            error
        );


        showStatus(
            "Unable to copy SQL query.",
            "error"
        );

    }
}


// =====================================================
// Button Events
// =====================================================

if (generateBtn) {

    generateBtn.addEventListener(
        "click",
        generateSQL
    );

}


if (clearBtn) {

    clearBtn.addEventListener(
        "click",
        clearForm
    );

}


if (copyBtn) {

    copyBtn.addEventListener(
        "click",
        copySQL
    );

}