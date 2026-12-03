const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;


async function handleResponse(response) {
    if (!response.ok) {
        let errorMessage = "API request failed";

        try {
            const errorData = await response.json();

            errorMessage =
                errorData.detail ||
                errorData.message ||
                errorMessage;
        } catch {
            // Keep default error message
        }

        throw new Error(errorMessage);
    }

    return response.json();
}


export async function uploadDataset(file) {
    const formData = new FormData();

    formData.append("file", file);

    const response = await fetch(
        `${API_BASE_URL}/upload/`,
        {
            method: "POST",
            body: formData
        }
    );

    return handleResponse(response);
}


export async function analyzeDataset(datasetId) {
    const response = await fetch(
        `${API_BASE_URL}/analysis/${datasetId}`,
        {
            method: "GET"
        }
    );

    return handleResponse(response);
}


export async function cleanDataset(
    datasetId,
    removeColumns = [],
    targetColumn = null
) {
    const response = await fetch(
        `${API_BASE_URL}/cleaning/${datasetId}`,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                remove_columns: removeColumns,
                target_column: targetColumn
            })
        }
    );

    return handleResponse(response);
}
export async function evaluateML(
    datasetId,
    targetColumn,
    useCleanedDataset = true
) {
    const response = await fetch(
        `${API_BASE_URL}/ml/${datasetId}`,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                target_column: targetColumn,
                use_cleaned_dataset: useCleanedDataset
            })
        }
    );

    return handleResponse(response);
}
export async function compareMLPerformance(
    datasetId,
    targetColumn
) {
    const response = await fetch(
        `${API_BASE_URL}/ml/compare/${datasetId}`,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                target_column: targetColumn
            })
        }
    );

    return handleResponse(response);
}

export { API_BASE_URL };