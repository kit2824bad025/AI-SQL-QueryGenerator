const API_URL = "http://127.0.0.1:8000";


// =====================================================
// 1. Get HTML Elements
// =====================================================

const tableNameInput = document.getElementById("tableName");

const columnsContainer =
    document.getElementById("columnsContainer");

const rowsContainer =
    document.getElementById("rowsContainer");

const addColumnButton =
    document.getElementById("addColumnButton");

const addRowButton =
    document.getElementById("addRowButton");

const createTableButton =
    document.getElementById("createTableButton");

const clearButton =
    document.getElementById("clearButton");

const resultMessage =
    document.getElementById("resultMessage");

const tablesContainer =
    document.getElementById("tablesContainer");


// =====================================================
// 2. Display Message
// =====================================================

function showMessage(message, success = false) {

    if (!resultMessage) {
        return;
    }

    resultMessage.textContent = message;

    resultMessage.style.color =
        success ? "green" : "red";
}


// =====================================================
// 3. API Helper
// =====================================================

async function apiRequest(url, options = {}) {

    const response = await fetch(url, {
        ...options,
        headers: {
            ...(options.body
                ? { "Content-Type": "application/json" }
                : {}),
            ...(options.headers || {})
        }
    });

    let result;

    try {
        result = await response.json();
    } catch {
        result = {};
    }

    if (!response.ok) {

        throw new Error(
            result.detail ||
            result.message ||
            `Request failed: ${response.status}`
        );

    }

    return result;
}


// =====================================================
// 4. Add New Column
// =====================================================

if (addColumnButton) {

    addColumnButton.addEventListener("click", () => {

        createColumn();

    });

}


// =====================================================
// 5. Create Column Element
// =====================================================

function createColumn(
    existingName = "",
    existingType = "TEXT"
) {

    const columnRow =
        document.createElement("div");

    columnRow.className = "column-row";

    columnRow.innerHTML = `

        <input
            type="text"
            class="column-name"
            placeholder="Column name"
            value="${escapeHTML(existingName)}"
            required
        >

        <select class="column-type">

            <option value="TEXT"
                ${existingType === "TEXT" ? "selected" : ""}>
                TEXT
            </option>

            <option value="INTEGER"
                ${existingType === "INTEGER" ? "selected" : ""}>
                INTEGER
            </option>

            <option value="REAL"
                ${existingType === "REAL" ? "selected" : ""}>
                REAL
            </option>

        </select>

        <button
            type="button"
            class="remove-column-button"
        >
            Remove
        </button>

    `;

    columnsContainer.appendChild(columnRow);

}


// =====================================================
// 6. Escape HTML
// =====================================================

function escapeHTML(value) {

    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");

}


// =====================================================
// 7. Remove Column
// =====================================================

if (columnsContainer) {

    columnsContainer.addEventListener(
        "click",
        (event) => {

            if (
                !event.target.classList.contains(
                    "remove-column-button"
                )
            ) {
                return;
            }

            const allColumns =
                columnsContainer.querySelectorAll(
                    ".column-row"
                );

            if (allColumns.length <= 1) {

                showMessage(
                    "At least one column is required."
                );

                return;

            }

            event.target
                .closest(".column-row")
                .remove();

            rebuildRows();

        }
    );

}


// =====================================================
// 8. Get Column Definitions
// =====================================================

function getColumnDefinitions() {

    const columnRows =
        columnsContainer.querySelectorAll(
            ".column-row"
        );

    const columns = [];

    const usedNames = new Set();

    const identifierPattern =
        /^[A-Za-z_][A-Za-z0-9_]*$/;


    columnRows.forEach((columnRow) => {

        const nameInput =
            columnRow.querySelector(".column-name");

        const typeInput =
            columnRow.querySelector(".column-type");

        const name =
            nameInput.value.trim();

        const dataType =
            typeInput.value;


        if (name === "") {

            throw new Error(
                "Every column must have a name."
            );

        }


        if (!identifierPattern.test(name)) {

            throw new Error(
                `Invalid column name: ${name}`
            );

        }


        const lowerName =
            name.toLowerCase();


        if (usedNames.has(lowerName)) {

            throw new Error(
                `Duplicate column name: ${name}`
            );

        }


        usedNames.add(lowerName);


        columns.push({
            name: name,
            data_type: dataType
        });

    });


    if (columns.length === 0) {

        throw new Error(
            "At least one column is required."
        );

    }


    return columns;

}


// =====================================================
// 9. Add New Row
// =====================================================

if (addRowButton) {

    addRowButton.addEventListener("click", () => {

        try {

            const columns =
                getColumnDefinitions();

            createRow(columns);

        } catch (error) {

            showMessage(error.message);

        }

    });

}


// =====================================================
// 10. Create Row
// =====================================================

function createRow(
    columns,
    existingValues = {}
) {

    const rowDiv =
        document.createElement("div");

    rowDiv.className = "data-row";


    columns.forEach((column) => {

        const input =
            document.createElement("input");

        input.type = "text";

        input.className = "row-value";

        input.dataset.column =
            column.name;

        input.dataset.dataType =
            column.data_type;

        input.placeholder =
            column.name;

        input.value =
            existingValues[column.name] ?? "";


        rowDiv.appendChild(input);

    });


    const removeButton =
        document.createElement("button");

    removeButton.type = "button";

    removeButton.textContent =
        "Remove Row";

    removeButton.className =
        "remove-row-button";


    removeButton.addEventListener(
        "click",
        () => {

            rowDiv.remove();

        }
    );


    rowDiv.appendChild(removeButton);

    rowsContainer.appendChild(rowDiv);

}


// =====================================================
// 11. Rebuild Rows When Columns Change
// =====================================================

function rebuildRows() {

    const existingRows =
        Array.from(
            rowsContainer.querySelectorAll(
                ".data-row"
            )
        );


    const previousData =
        existingRows.map((rowElement) => {

            const row = {};

            const inputs =
                rowElement.querySelectorAll(
                    ".row-value"
                );


            inputs.forEach((input) => {

                row[input.dataset.column] =
                    input.value;

            });


            return row;

        });


    rowsContainer.innerHTML = "";


    let columns;

    try {

        columns =
            getColumnDefinitions();

    } catch (error) {

        showMessage(error.message);

        return;

    }


    previousData.forEach((row) => {

        createRow(
            columns,
            row
        );

    });

}


// =====================================================
// 12. Convert Input Value
// =====================================================

function convertValue(value, dataType) {

    const trimmedValue =
        value.trim();


    // Empty value becomes null
    if (trimmedValue === "") {

        return null;

    }


    if (dataType === "INTEGER") {

        const number =
            Number(trimmedValue);


        if (!Number.isInteger(number)) {

            throw new Error(
                `Invalid INTEGER value: ${trimmedValue}`
            );

        }


        return number;

    }


    if (dataType === "REAL") {

        const number =
            Number(trimmedValue);


        if (!Number.isFinite(number)) {

            throw new Error(
                `Invalid REAL value: ${trimmedValue}`
            );

        }


        return number;

    }


    return trimmedValue;

}


// =====================================================
// 13. Collect All Rows
// =====================================================

function collectRows() {

    const rowElements =
        rowsContainer.querySelectorAll(
            ".data-row"
        );


    const rows = [];


    rowElements.forEach((rowElement) => {

        const inputs =
            rowElement.querySelectorAll(
                ".row-value"
            );


        const row = {};


        inputs.forEach((input) => {

            const columnName =
                input.dataset.column;

            const dataType =
                input.dataset.dataType;


            row[columnName] =
                convertValue(
                    input.value,
                    dataType
                );

        });


        rows.push(row);

    });


    return rows;

}


// =====================================================
// 14. Create Table
// POST /tables
// =====================================================

if (createTableButton) {

    createTableButton.addEventListener(
        "click",
        async () => {

            try {

                const tableName =
                    tableNameInput.value.trim();


                if (tableName === "") {

                    showMessage(
                        "Please enter a table name."
                    );

                    return;

                }


                const identifierPattern =
                    /^[A-Za-z_][A-Za-z0-9_]*$/;


                if (
                    !identifierPattern.test(tableName)
                ) {

                    showMessage(
                        "Invalid table name. Use letters, numbers and underscores."
                    );

                    return;

                }


                const columns =
                    getColumnDefinitions();


                const rows =
                    collectRows();


                const requestData = {

                    table_name: tableName,

                    columns: columns,

                    rows: rows

                };


                showMessage(
                    "Creating table...",
                    true
                );


                createTableButton.disabled =
                    true;


                const result =
                    await apiRequest(
                        `${API_URL}/tables`,
                        {
                            method: "POST",
                            body: JSON.stringify(
                                requestData
                            )
                        }
                    );


                showMessage(
                    result.message ||
                    "Table created successfully!",
                    true
                );


                // Refresh created tables
                await loadCreatedTables();


            } catch (error) {

                showMessage(
                    error.message ||
                    "An unexpected error occurred."
                );

            } finally {

                createTableButton.disabled =
                    false;

            }

        }
    );

}


// =====================================================
// 15. Clear Form
// =====================================================

if (clearButton) {

    clearButton.addEventListener(
        "click",
        () => {

            tableNameInput.value = "";

            columnsContainer.innerHTML = "";

            rowsContainer.innerHTML = "";

            resultMessage.textContent = "";


            // Add default column
            createColumn();

        }
    );

}


// =====================================================
// 16. Load Created Tables
// GET /tables
// =====================================================

async function loadCreatedTables() {

    if (!tablesContainer) {

        return;

    }


    try {

        tablesContainer.innerHTML =
            "<p>Loading tables...</p>";


        const result =
            await apiRequest(
                `${API_URL}/tables`
            );


        tablesContainer.innerHTML = "";


        if (
            !result.tables ||
            result.tables.length === 0
        ) {

            tablesContainer.innerHTML =
                "<p>No tables found.</p>";

            return;

        }


        result.tables.forEach((table) => {

            const tableSection =
                createTablePreview(table);

            tablesContainer.appendChild(
                tableSection
            );

        });


    } catch (error) {

        tablesContainer.innerHTML =
            `<p style="color:red;">
                Error: ${escapeHTML(error.message)}
            </p>`;

    }

}


// =====================================================
// 17. Create Table Preview
// =====================================================

function createTablePreview(table) {

    const tableSection =
        document.createElement("div");

    tableSection.className =
        "created-table";


    // Table heading
    const heading =
        document.createElement("h3");

    heading.textContent =
        `Table: ${table.table_name}`;


    tableSection.appendChild(heading);


    // Action buttons
    const actions =
        createTableActions(
            table.table_name
        );


    tableSection.appendChild(actions);


    // Table element
    const tableElement =
        document.createElement("table");

    tableElement.className =
        "preview-table";


    // Header
    const thead =
        document.createElement("thead");

    const headerRow =
        document.createElement("tr");


    table.columns.forEach((column) => {

        const th =
            document.createElement("th");

        th.textContent =
            column.name;

        headerRow.appendChild(th);

    });


    thead.appendChild(headerRow);

    tableElement.appendChild(thead);


    // Body
    const tbody =
        document.createElement("tbody");


    if (
        !table.rows ||
        table.rows.length === 0
    ) {

        const emptyRow =
            document.createElement("tr");

        const emptyCell =
            document.createElement("td");

        emptyCell.colSpan =
            Math.max(table.columns.length, 1);

        emptyCell.textContent =
            "No data available.";

        emptyRow.appendChild(emptyCell);

        tbody.appendChild(emptyRow);

    } else {

        table.rows.forEach((row) => {

            const tr =
                document.createElement("tr");


            table.columns.forEach((column) => {

                const td =
                    document.createElement("td");


                const value =
                    row[column.name];


                td.textContent =
                    value === null ||
                    value === undefined
                        ? ""
                        : String(value);


                tr.appendChild(td);

            });


            tbody.appendChild(tr);

        });

    }


    tableElement.appendChild(tbody);

    tableSection.appendChild(tableElement);


    return tableSection;

}


// =====================================================
// 18. Create Rename and Drop Buttons
// =====================================================

function createTableActions(tableName) {

    const actionsDiv =
        document.createElement("div");

    actionsDiv.className =
        "table-actions";


    // Rename button
    const renameButton =
        document.createElement("button");

    renameButton.type = "button";

    renameButton.textContent =
        "Rename";

    renameButton.className =
        "rename-table-button";


    renameButton.addEventListener(
        "click",
        async () => {

            const newName =
                prompt(
                    `Enter a new name for '${tableName}':`
                );


            if (
                newName === null ||
                newName.trim() === ""
            ) {

                return;

            }


            const trimmedName =
                newName.trim();


            const identifierPattern =
                /^[A-Za-z_][A-Za-z0-9_]*$/;


            if (
                !identifierPattern.test(trimmedName)
            ) {

                alert(
                    "Invalid table name. Use letters, numbers and underscores."
                );

                return;

            }


            if (
                trimmedName.toLowerCase() ===
                tableName.toLowerCase()
            ) {

                alert(
                    "The new name must be different."
                );

                return;

            }


            try {

                renameButton.disabled =
                    true;


                const result =
                    await apiRequest(
                        `${API_URL}/tables/${encodeURIComponent(tableName)}`,
                        {
                            method: "PATCH",
                            body: JSON.stringify({
                                new_name: trimmedName
                            })
                        }
                    );


                alert(
                    result.message ||
                    "Table renamed successfully."
                );


                await loadCreatedTables();


            } catch (error) {

                alert(
                    `Rename failed: ${error.message}`
                );

            } finally {

                renameButton.disabled =
                    false;

            }

        }
    );


    // Drop button
    const dropButton =
        document.createElement("button");

    dropButton.type = "button";

    dropButton.textContent =
        "Drop Table";

    dropButton.className =
        "drop-table-button";


    dropButton.addEventListener(
        "click",
        async () => {

            const confirmed =
                confirm(
                    `WARNING: This permanently deletes '${tableName}' and all its data.\n\nContinue?`
                );


            if (!confirmed) {

                return;

            }


            try {

                dropButton.disabled =
                    true;


                const result =
                    await apiRequest(
                        `${API_URL}/tables/${encodeURIComponent(tableName)}`,
                        {
                            method: "DELETE"
                        }
                    );


                alert(
                    result.message ||
                    "Table dropped successfully."
                );


                await loadCreatedTables();


            } catch (error) {

                alert(
                    `Drop failed: ${error.message}`
                );

            } finally {

                dropButton.disabled =
                    false;

            }

        }
    );


    actionsDiv.appendChild(renameButton);

    actionsDiv.appendChild(dropButton);


    return actionsDiv;

}


// =====================================================
// 19. Initial Page Load
// =====================================================

// Load the existing tables when the page opens
loadCreatedTables();