import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { uploadDataset, analyzeDataset } from "../api/api";

function UploadPage() {
    const navigate = useNavigate();

    const [selectedFile, setSelectedFile] = useState(null);
    const [isProcessing, setIsProcessing] = useState(false);
    const [uploadResult, setUploadResult] = useState(null);
    const [error, setError] = useState("");
    const [statusMessage, setStatusMessage] = useState("");

    const handleFileChange = (event) => {
        const file = event.target.files[0];

        setError("");
        setUploadResult(null);
        setStatusMessage("");

        if (!file) {
            setSelectedFile(null);
            return;
        }

        const fileName = file.name.toLowerCase();

        const isValidType =
            fileName.endsWith(".csv") ||
            fileName.endsWith(".xlsx");

        if (!isValidType) {
            setSelectedFile(null);
            setError("Please select a CSV or XLSX file.");
            return;
        }

        if (file.size > 50 * 1024 * 1024) {
            setSelectedFile(null);
            setError("File size must be less than 50 MB.");
            return;
        }

        setSelectedFile(file);
    };

    const handleAnalyze = async () => {
        if (!selectedFile) {
            setError("Please select a dataset first.");
            return;
        }

        setIsProcessing(true);
        setError("");
        setUploadResult(null);
        setStatusMessage("");

        try {
            setStatusMessage("Uploading dataset...");

            const uploadResponse = await uploadDataset(selectedFile);

            setUploadResult(uploadResponse);

            setStatusMessage("Analyzing dataset...");

            const analysisResponse = await analyzeDataset(
                uploadResponse.dataset_id
            );

            setStatusMessage("Analysis completed. Opening dashboard...");

            /*
             * Pass the real backend results to the dashboard.
             * No quality values are hardcoded here.
             */
            navigate(`/dashboard/${uploadResponse.dataset_id}`, {
                state: {
                    analysis: analysisResponse,
                    upload: uploadResponse
                }
            });

        } catch (err) {
            setError(
                err.message ||
                "Unable to upload or analyze the dataset."
            );

            setStatusMessage("");
        } finally {
            setIsProcessing(false);
        }
    };

    return (
        <div className="upload-page">

            <header className="topbar">

                <div className="brand">

                    <div className="brand-icon">
                        DQ
                    </div>

                    <div>
                        <h2>AI Data Quality Doctor</h2>

                        <span>
                            Intelligent Data Quality Platform
                        </span>
                    </div>

                </div>

                <div className="status-badge">
                    System Ready
                </div>

            </header>

            <main className="upload-container">

                <section className="hero-section">

                    <div className="hero-badge">
                        AI-POWERED DATA QUALITY
                    </div>

                    <h1>
                        Understand your data.
                        <br />
                        <span>Improve its quality.</span>
                    </h1>

                    <p>
                        Upload your dataset to automatically identify
                        missing values, duplicates, potential outliers,
                        consistency issues and invalid data.
                    </p>

                </section>

                <section className="upload-card">

                    <div className="upload-card-header">

                        <div>
                            <h2>Upload Dataset</h2>

                            <p>
                                Start your data quality diagnosis
                            </p>
                        </div>

                        <div className="file-limit">
                            CSV / XLSX
                            <br />
                            <small>Maximum 50 MB</small>
                        </div>

                    </div>

                    <label className="drop-zone">

                        <div className="upload-icon">
                            +
                        </div>

                        <h3>
                            Drop your dataset here
                        </h3>

                        <p>
                            or click to browse files
                        </p>

                        <span>
                            Supported formats: CSV and XLSX
                        </span>

                        <input
                            type="file"
                            accept=".csv,.xlsx"
                            onChange={handleFileChange}
                        />

                    </label>

                    {selectedFile && (
                        <div className="selected-file">

                            <div className="file-icon">
                                {selectedFile.name
                                    .toLowerCase()
                                    .endsWith(".csv")
                                    ? "CSV"
                                    : "XLSX"}
                            </div>

                            <div className="file-details">

                                <strong>
                                    {selectedFile.name}
                                </strong>

                                <span>
                                    {(selectedFile.size / 1024).toFixed(1)} KB
                                </span>

                            </div>

                            <div className="file-status">
                                Ready
                            </div>

                        </div>
                    )}

                    {error && (
                        <div className="error-message">
                            {error}
                        </div>
                    )}

                    {statusMessage && (
                        <div className="status-message">
                            {statusMessage}
                        </div>
                    )}

                    <button
                        className="analyze-button"
                        onClick={handleAnalyze}
                        disabled={!selectedFile || isProcessing}
                    >
                        {isProcessing
                            ? "Analyzing Dataset..."
                            : "Analyze Dataset"}
                    </button>

                    {uploadResult && !isProcessing && (
                        <div className="success-message">

                            <strong>
                                Dataset uploaded successfully
                            </strong>

                            <div className="dataset-info">

                                <span>
                                    Dataset ID:
                                    <b>{uploadResult.dataset_id}</b>
                                </span>

                                <span>
                                    Rows:
                                    <b>{uploadResult.rows}</b>
                                </span>

                                <span>
                                    Columns:
                                    <b>{uploadResult.columns}</b>
                                </span>

                            </div>

                        </div>
                    )}

                </section>

                <section className="feature-section">

                    <div className="feature">
                        <div className="feature-icon">
                            C
                        </div>

                        <h3>
                            Completeness
                        </h3>

                        <p>
                            Detect missing values
                        </p>
                    </div>

                    <div className="feature">
                        <div className="feature-icon">
                            U
                        </div>

                        <h3>
                            Uniqueness
                        </h3>

                        <p>
                            Find duplicate records
                        </p>
                    </div>

                    <div className="feature">
                        <div className="feature-icon">
                            O
                        </div>

                        <h3>
                            Statistical Quality
                        </h3>

                        <p>
                            Identify potential outliers
                        </p>
                    </div>

                    <div className="feature">
                        <div className="feature-icon">
                            V
                        </div>

                        <h3>
                            Validity
                        </h3>

                        <p>
                            Detect invalid values
                        </p>
                    </div>

                </section>

            </main>

            <footer>
                AI Data Quality Doctor | Intelligent Dataset Analysis
            </footer>

        </div>
    );
}

export default UploadPage;