import { useMemo, useState } from "react";
import {
    cleanDataset,
    API_BASE_URL
} from "../api/api";

function CleaningPanel({
    datasetId,
    report,
    onCleaningComplete
}) {

    const [selectedColumns, setSelectedColumns] = useState([]);
    const [targetColumn, setTargetColumn] = useState("");
    const [cleaning, setCleaning] = useState(false);
    const [error, setError] = useState("");
    const [cleaningResult, setCleaningResult] = useState(null);

    const dataset = report?.dataset || {};
    const issues = report?.issues || {};
    const quality = report?.quality || {};

    const columns = dataset.column_names || [];

    const missingCount = useMemo(() => {
        return Object.values(
            issues.missing || {}
        ).reduce(
            (total, item) =>
                total + Number(item?.missing_count || 0),
            0
        );
    }, [issues.missing]);

    const invalidCount = useMemo(() => {
        return Object.values(
            issues.validity || {}
        ).reduce(
            (total, item) =>
                total + Number(item?.invalid_count || 0),
            0
        );
    }, [issues.validity]);

    const outlierCount = useMemo(() => {
        return Object.values(
            issues.outliers || {}
        ).reduce(
            (total, item) =>
                total + Number(item?.outlier_count || 0),
            0
        );
    }, [issues.outliers]);

    const consistencyCount = useMemo(() => {
        return Object.values(
            issues.consistency || {}
        ).filter(
            item => item?.inconsistent
        ).length;
    }, [issues.consistency]);

    const duplicateCount =
        Number(dataset.duplicate_rows || 0);

    const toggleColumn = (column) => {

        if (column === targetColumn) {
            return;
        }

        setSelectedColumns(previous => {

            if (previous.includes(column)) {

                return previous.filter(
                    item => item !== column
                );

            }

            return [
                ...previous,
                column
            ];
        });
    };

    const handleTargetChange = (event) => {

        const value = event.target.value;

        setTargetColumn(value);

        setSelectedColumns(previous =>
            previous.filter(
                column => column !== value
            )
        );
    };

    const handleClean = async () => {

        if (!datasetId) {
            setError("Dataset ID is missing.");
            return;
        }

        setCleaning(true);
        setError("");
        setCleaningResult(null);

        try {

            const result = await cleanDataset(
            datasetId,
            selectedColumns,
            targetColumn || null
        );

        setCleaningResult(result);

if (onCleaningComplete) {
    onCleaningComplete(result);
}
        } catch (err) {

            setError(
                err.message ||
                "Unable to clean the dataset."
            );

        } finally {

            setCleaning(false);
        }
    };

    const downloadUrl =
        cleaningResult?.cleaned_file?.download_url
            ? `${API_BASE_URL}${cleaningResult.cleaned_file.download_url}`
            : null;

    const beforeScore =
        cleaningResult?.validation?.quality?.before;

    const afterScore =
        cleaningResult?.validation?.quality?.after;

    const improvement =
        cleaningResult?.validation?.quality?.improvement;

    const validationStatus =
        cleaningResult?.validation?.status;

    const defectData =
        cleaningResult?.validation?.defects || {};

    const operations =
        cleaningResult?.cleaning_operations || [];

    return (

        <section className="cleaning-section">

            {/* =====================================================
                HEADER
            ===================================================== */}

            <div className="cleaning-header">

                <div>

                    <span className="section-eyebrow">
                        INTELLIGENT CLEANING
                    </span>

                    <h2>
                        Improve Dataset Quality
                    </h2>

                    <p>
                        Review detected issues and apply
                        safe cleaning operations to your dataset.
                    </p>

                </div>

                <div className="cleaning-current-score">

                    <span>
                        Current Quality
                    </span>

                    <strong>
                        {Number(
                            quality.overall_score || 0
                        ).toFixed(2)}
                    </strong>

                    <small>
                        / 100
                    </small>

                </div>

            </div>


            {/* =====================================================
                ISSUE SUMMARY
            ===================================================== */}

            <div className="cleaning-card">

                <div className="cleaning-card-heading">

                    <div>

                        <span className="cleaning-label">
                            DATA QUALITY
                        </span>

                        <h3>
                            Detected Issues
                        </h3>

                    </div>

                    <span className="cleaning-count">
                        {missingCount +
                            duplicateCount +
                            invalidCount +
                            outlierCount +
                            consistencyCount}
                        {" "}issues
                    </span>

                </div>


                <div className="cleaning-issue-grid">

                    <div className="cleaning-issue-card missing">

                        <div className="issue-symbol">
                            M
                        </div>

                        <div>
                            <span>
                                Missing Values
                            </span>

                            <strong>
                                {missingCount}
                            </strong>
                        </div>

                    </div>


                    <div className="cleaning-issue-card duplicate">

                        <div className="issue-symbol">
                            D
                        </div>

                        <div>
                            <span>
                                Duplicate Rows
                            </span>

                            <strong>
                                {duplicateCount}
                            </strong>
                        </div>

                    </div>


                    <div className="cleaning-issue-card invalid">

                        <div className="issue-symbol">
                            V
                        </div>

                        <div>
                            <span>
                                Invalid Values
                            </span>

                            <strong>
                                {invalidCount}
                            </strong>
                        </div>

                    </div>


                    <div className="cleaning-issue-card outlier">

                        <div className="issue-symbol">
                            O
                        </div>

                        <div>
                            <span>
                                Potential Outliers
                            </span>

                            <strong>
                                {outlierCount}
                            </strong>
                        </div>

                    </div>


                    <div className="cleaning-issue-card consistency">

                        <div className="issue-symbol">
                            C
                        </div>

                        <div>
                            <span>
                                Consistency Issues
                            </span>

                            <strong>
                                {consistencyCount}
                            </strong>
                        </div>

                    </div>

                </div>

            </div>


            {/* =====================================================
                RECOMMENDED ACTIONS
            ===================================================== */}

            <div className="cleaning-card">

                <div className="cleaning-card-heading">

                    <div>

                        <span className="cleaning-label">
                            RECOMMENDED ACTIONS
                        </span>

                        <h3>
                            Automatic Cleaning Plan
                        </h3>

                    </div>

                </div>


                <p className="cleaning-description">
                    Based on the current diagnosis, these safe cleaning
                    strategies apply to your dataset:
                </p>


                <div className="recommendation-list">

                    {missingCount > 0 && (
                        <div className="recommendation-item">
                            <div className="recommendation-icon">✓</div>
                            <div>
                                <strong>Missing Values ({missingCount})</strong>
                                <p>
                                    Affected columns:{" "}
                                    {Object.entries(issues.missing || {})
                                        .filter(([, item]) => item?.missing_count > 0)
                                        .map(([col, item]) => `${col} (${item.missing_count})`)
                                        .join(", ")}. Numerical columns use median imputation; categorical columns use mode imputation.
                                </p>
                            </div>
                            <span className="safe-badge">Safe</span>
                        </div>
                    )}

                    {duplicateCount > 0 && (
                        <div className="recommendation-item">
                            <div className="recommendation-icon">✓</div>
                            <div>
                                <strong>Duplicate Records ({duplicateCount})</strong>
                                <p>
                                    {duplicateCount} exact duplicate row{duplicateCount > 1 ? "s" : ""} will be removed automatically.
                                </p>
                            </div>
                            <span className="safe-badge">Safe</span>
                        </div>
                    )}

                    {invalidCount > 0 && (
                        <div className="recommendation-item">
                            <div className="recommendation-icon">✓</div>
                            <div>
                                <strong>Invalid Values ({invalidCount})</strong>
                                <p>
                                    Affected columns:{" "}
                                    {Object.entries(issues.validity || {})
                                        .filter(([, item]) => item?.invalid_count > 0)
                                        .map(([col, item]) => `${col} (${item.invalid_count}: ${item.rule})`)
                                        .join("; ")}.
                                </p>
                            </div>
                            <span className="safe-badge">Safe</span>
                        </div>
                    )}

                    {consistencyCount > 0 && (
                        <div className="recommendation-item">
                            <div className="recommendation-icon">✓</div>
                            <div>
                                <strong>Consistency Issues ({consistencyCount} column{consistencyCount > 1 ? "s" : ""})</strong>
                                <p>
                                    Trim surrounding whitespace in:{" "}
                                    {Object.entries(issues.consistency || {})
                                        .filter(([, item]) => item?.inconsistent)
                                        .map(([col]) => col)
                                        .join(", ")}.
                                </p>
                            </div>
                            <span className="safe-badge">Safe</span>
                        </div>
                    )}

                    {outlierCount > 0 && (
                        <div className="recommendation-item">
                            <div className="recommendation-icon review">!</div>
                            <div>
                                <strong>Potential Outliers ({outlierCount})</strong>
                                <p>
                                    Flagged via IQR in:{" "}
                                    {Object.entries(issues.outliers || {})
                                        .filter(([, item]) => item?.outlier_count > 0)
                                        .map(([col, item]) => `${col} (${item.outlier_count}, bounds ${item.lower_bound}..${item.upper_bound})`)
                                        .join("; ")}. Outliers are preserved for manual review.
                                </p>
                            </div>
                            <span className="review-badge">Review</span>
                        </div>
                    )}

                    {missingCount + duplicateCount + invalidCount + consistencyCount + outlierCount === 0 && (
                        <div className="recommendation-item">
                            <div className="recommendation-icon">✓</div>
                            <div>
                                <strong>Dataset Looks Clean</strong>
                                <p>
                                    No quality defects were detected. You can still remove unwanted columns below if needed.
                                </p>
                            </div>
                            <span className="safe-badge">Ready</span>
                        </div>
                    )}

                </div>

            </div>


            {/* =====================================================
                COLUMN MANAGEMENT
            ===================================================== */}

            <div className="cleaning-card">

                <div className="cleaning-card-heading">

                    <div>

                        <span className="cleaning-label">
                            COLUMN MANAGEMENT
                        </span>

                        <h3>
                            Control Your Dataset
                        </h3>

                    </div>

                </div>


                <div className="column-management-grid">

                    {/* REMOVE COLUMNS */}

                    <div className="management-box">

                        <h4>
                            Remove Unwanted Columns
                        </h4>

                        <p>
                            Select columns you no longer need.
                            Columns are never removed automatically.
                        </p>

                        <div className="column-checkbox-grid">

                            {columns.map(column => (

                                <label
                                    key={column}
                                    className={
                                        `column-checkbox ${
                                            column === targetColumn
                                                ? "protected"
                                                : ""
                                        }`
                                    }
                                >

                                    <input
                                        type="checkbox"
                                        checked={
                                            selectedColumns.includes(
                                                column
                                            )
                                        }
                                        disabled={
                                            column === targetColumn
                                        }
                                        onChange={() =>
                                            toggleColumn(column)
                                        }
                                    />

                                    <span>
                                        {column}
                                    </span>

                                    {column === targetColumn && (
                                        <small>
                                            Protected
                                        </small>
                                    )}

                                </label>

                            ))}

                        </div>

                        <div className="selected-column-info">

                            {selectedColumns.length === 0
                                ? "No columns selected for removal."
                                : `${selectedColumns.length} column${
                                    selectedColumns.length > 1
                                        ? "s"
                                        : ""
                                  } selected for removal.`
                            }

                        </div>

                    </div>


                    {/* TARGET COLUMN */}

                    <div className="management-box">

                        <h4>
                            ML Target Column
                        </h4>

                        <p>
                            Select the target column to protect
                            it from accidental removal.
                        </p>

                        <select
                            value={targetColumn}
                            onChange={handleTargetChange}
                            className="target-select"
                        >

                            <option value="">
                                No target selected
                            </option>

                            {columns.map(column => (

                                <option
                                    key={column}
                                    value={column}
                                >
                                    {column}
                                </option>

                            ))}

                        </select>


                        {targetColumn && (

                            <div className="target-protection">

                                <span>
                                    ✓
                                </span>

                                <div>

                                    <strong>
                                        {targetColumn}
                                    </strong>

                                    <p>
                                        Protected from removal
                                    </p>

                                </div>

                            </div>

                        )}

                    </div>

                </div>


                {/* CLEAN BUTTON */}

                <div className="clean-action-area">

                    <div>

                        <strong>
                            Ready to improve your dataset?
                        </strong>

                        <p>
                            The original uploaded dataset will
                            remain unchanged.
                        </p>

                    </div>

                    <button
                        className="clean-dataset-button"
                        onClick={handleClean}
                        disabled={cleaning}
                    >

                        {cleaning
                            ? "Cleaning Dataset..."
                            : "✨ Clean Dataset"
                        }

                    </button>

                </div>

            </div>


            {/* =====================================================
                ERROR
            ===================================================== */}

            {error && (

                <div className="cleaning-error">

                    <strong>
                        Cleaning failed
                    </strong>

                    <span>
                        {error}
                    </span>

                </div>

            )}


            {/* =====================================================
                CLEANING RESULT
            ===================================================== */}

            {cleaningResult && (

                <div className="cleaning-result-card">

                    <div className="result-header">

                        <div>

                            <span className="section-eyebrow">
                                CLEANING COMPLETE
                            </span>

                            <h2>
                                Dataset Successfully Improved
                            </h2>

                        </div>

                        <span
                            className={
                                `validation-badge ${
                                    validationStatus === "PASS"
                                        ? "pass"
                                        : "review"
                                }`
                            }
                        >
                            {validationStatus}
                        </span>

                    </div>


                    {/* BEFORE / IMPROVEMENT / AFTER */}

                    <div className="before-after-grid">

                        <div className="score-result before">

                            <span>
                                BEFORE
                            </span>

                            <strong>
                                {Number(
                                    beforeScore || 0
                                ).toFixed(2)}
                            </strong>

                            <small>
                                / 100
                            </small>

                        </div>


                        <div className="improvement-result">

                            <span>
                                IMPROVEMENT
                            </span>

                            <strong>
                                +
                                {Number(
                                    improvement || 0
                                ).toFixed(2)}
                            </strong>

                            <small>
                                quality points
                            </small>

                        </div>


                        <div className="score-result after">

                            <span>
                                AFTER
                            </span>

                            <strong>
                                {Number(
                                    afterScore || 0
                                ).toFixed(2)}
                            </strong>

                            <small>
                                / 100
                            </small>

                        </div>

                    </div>


                    {/* DEFECT REDUCTION */}

                    <div className="result-section">

                        <div className="result-section-heading">

                            <div>

                                <span className="cleaning-label">
                                    VALIDATION
                                </span>

                                <h3>
                                    Defect Reduction
                                </h3>

                            </div>

                        </div>


                        <div className="defect-grid">

                            <div className="defect-item">

                                <span>
                                    Missing Values
                                </span>

                                <strong>
                                    {
                                        defectData.missing_values?.before ??
                                        0
                                    }
                                    {" → "}
                                    {
                                        defectData.missing_values?.after ??
                                        0
                                    }
                                </strong>

                            </div>


                            <div className="defect-item">

                                <span>
                                    Duplicates
                                </span>

                                <strong>
                                    {
                                        defectData.duplicates?.before ??
                                        0
                                    }
                                    {" → "}
                                    {
                                        defectData.duplicates?.after ??
                                        0
                                    }
                                </strong>

                            </div>


                            <div className="defect-item">

                                <span>
                                    Invalid Values
                                </span>

                                <strong>
                                    {
                                        defectData.invalid_values?.before ??
                                        0
                                    }
                                    {" → "}
                                    {
                                        defectData.invalid_values?.after ??
                                        0
                                    }
                                </strong>

                            </div>


                            <div className="defect-item">

                                <span>
                                    Consistency Issues
                                </span>

                                <strong>
                                    {
                                        defectData.consistency_issues?.before ??
                                        0
                                    }
                                    {" → "}
                                    {
                                        defectData.consistency_issues?.after ??
                                        0
                                    }
                                </strong>

                            </div>

                        </div>

                    </div>


                    {/* CLEANING OPERATIONS */}

                    <div className="result-section">

                        <div className="result-section-heading">

                            <div>

                                <span className="cleaning-label">
                                    CLEANING LOG
                                </span>

                                <h3>
                                    Cleaning Operations
                                </h3>

                            </div>

                            <span className="operation-count">
                                {operations.length} operations
                            </span>

                        </div>


                        <div className="operations-table-wrapper">

                            <table className="operations-table">

                                <thead>

                                    <tr>
                                        <th>
                                            Operation
                                        </th>

                                        <th>
                                            Column
                                        </th>

                                        <th>
                                            Affected
                                        </th>

                                        <th>
                                            Status
                                        </th>
                                    </tr>

                                </thead>

                                <tbody>

                                    {operations.map(
                                        (operation, index) => {

                                            const affected =
                                                operation.affected_values ??
                                                operation.affected_rows ??
                                                operation.count ??
                                                0;

                                            const columnLabel =
                                                operation.column ||
                                                (Array.isArray(operation.columns) &&
                                                operation.columns.length > 0
                                                    ? operation.columns.join(", ")
                                                    : "Dataset");

                                            const isReview =
                                                operation.operation ===
                                                "outlier_review_only";

                                            return (

                                                <tr
                                                    key={`${operation.operation}-${index}`}
                                                >

                                                    <td>
                                                        {operation.operation
                                                            ?.replaceAll(
                                                                "_",
                                                                " "
                                                            )
                                                            ?.replace(
                                                                /\b\w/g,
                                                                letter =>
                                                                    letter.toUpperCase()
                                                            )}
                                                    </td>

                                                    <td>
                                                        {columnLabel}
                                                    </td>

                                                    <td>
                                                        {affected}
                                                    </td>

                                                    <td>

                                                        <span
                                                            className={
                                                                isReview
                                                                    ? "operation-review"
                                                                    : "operation-success"
                                                            }
                                                        >
                                                            {isReview
                                                                ? "Review only"
                                                                : "Applied"
                                                            }
                                                        </span>

                                                    </td>

                                                </tr>

                                            );
                                        }
                                    )}

                                </tbody>

                            </table>

                        </div>

                    </div>


                    {/* DOWNLOAD BOX */}

                    {downloadUrl && (

                        <div className="download-box">

                            <div className="download-file-icon">
                                {cleaningResult.cleaned_file.file_type?.toUpperCase() || "CSV"}
                            </div>

                            <div className="download-file-info">

                                <span>
                                    CLEANED DATASET
                                </span>

                                <strong>
                                    {cleaningResult.cleaned_file.filename}
                                </strong>

                                <small>
                                    {cleaningResult.cleaned_file.file_type?.toUpperCase()}
                                    {" • "}
                                    Ready for download
                                </small>

                            </div>

                            <a
                                href={downloadUrl}
                                className="download-button"
                                download
                            >
                                Download Dataset
                                <span>
                                    ↓
                                </span>
                            </a>

                        </div>

                    )}

                </div>

            )}

        </section>
    );
}

export default CleaningPanel;