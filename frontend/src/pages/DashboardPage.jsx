import { useEffect, useState } from "react";
import { useLocation, useNavigate, useParams } from "react-router-dom";

import { analyzeDataset } from "../api/api";
import QualityCharts from "../components/QualityCharts";
import CleaningPanel from "../components/CleaningPanel";
import MLResults from "../components/MLResults";

function DashboardPage() {
    const location = useLocation();
    const navigate = useNavigate();
    const { datasetId: routeDatasetId } = useParams();

    const routeAnalysis = location.state?.analysis || null;
    const [cleaningResult, setCleaningResult] = useState(null);
    const [fetchedAnalysis, setFetchedAnalysis] = useState(null);
    const [loadError, setLoadError] = useState("");
    const [activeSection, setActiveSection] = useState("overview");

    const upload = location.state?.upload;
    const analysis = routeAnalysis || fetchedAnalysis;
    const loading = !analysis && !loadError && Boolean(routeDatasetId);
    const activeDatasetId = upload?.dataset_id || routeDatasetId || analysis?.dataset_id;

    useEffect(() => {
        if (routeAnalysis || !routeDatasetId) {
            return;
        }

        let cancelled = false;

        analyzeDataset(routeDatasetId)
            .then((data) => {
                if (!cancelled) {
                    setFetchedAnalysis(data);
                    setLoadError("");
                }
            })
            .catch((err) => {
                if (!cancelled) {
                    setLoadError(err.message || "Unable to load dataset analysis.");
                }
            });

        return () => {
            cancelled = true;
        };
    }, [routeDatasetId, routeAnalysis]);

    const scrollToSection = (sectionKey, elementId) => {
        setActiveSection(sectionKey);
        const target = document.getElementById(elementId);
        if (target) {
            target.scrollIntoView({ behavior: "smooth", block: "start" });
        }
    };

    if (loading) {
        return (
            <div className="dashboard-empty">
                <h2>Loading dataset analysis...</h2>
                <p>Fetching quality metrics from the backend.</p>
            </div>
        );
    }

    if (loadError) {
        return (
            <div className="dashboard-empty">
                <h2>Unable to load analysis</h2>
                <p>{loadError}</p>
                <button onClick={() => navigate("/")}>
                    Upload Dataset
                </button>
            </div>
        );
    }

    if (!analysis) {
        return (
            <div className="dashboard-empty">
                <h2>No analysis available</h2>

                <p>
                    Upload and analyze a dataset before opening the dashboard.
                </p>

                <button onClick={() => navigate("/")}>
                    Upload Dataset
                </button>
            </div>
        );
    }

    const report = analysis.report;
    const dataset = report.dataset;
    const quality = report.quality;
    const issues = report.issues;

    const getIssueCount = (section, field) => {
        if (!section) {
            return 0;
        }

        return Object.values(section).reduce(
            (total, item) => {
                return total + Number(
                    item?.[field] || 0
                );
            },
            0
        );
    };

    const missingCount = getIssueCount(
        issues.missing,
        "missing_count"
    );

    const invalidCount = getIssueCount(
        issues.validity,
        "invalid_count"
    );

    const outlierCount = getIssueCount(
        issues.outliers,
        "outlier_count"
    );

    const consistencyCount = Object.values(
        issues.consistency || {}
    ).filter(
        item => item?.inconsistent
    ).length;

    const getColumnQuality = (column) => {

        const missing =
            issues.missing?.[column]?.missing_percentage || 0;

        const invalid =
            issues.validity?.[column]?.invalid_percentage || 0;

        const outlier =
            issues.outliers?.[column]?.outlier_percentage || 0;

        const consistency =
            issues.consistency?.[column]?.inconsistent
                ? 100
                : 0;

        const issuePercentage =
            (
                Number(missing) +
                Number(invalid) +
                Number(outlier) +
                Number(consistency)
            ) / 4;

        return Math.max(
            0,
            Math.round(100 - issuePercentage)
        );
    };

    const getQualityClass = (score) => {

        if (score >= 90) {
            return "quality-excellent";
        }

        if (score >= 75) {
            return "quality-good";
        }

        if (score >= 60) {
            return "quality-fair";
        }

        return "quality-poor";
    };

    const overallScore = Number(
        quality.overall_score || 0
    );

    const scoreDegree =
        Math.min(overallScore, 100) * 3.6;

    return (
        <div className="app-shell">

            {/* =========================
                SIDEBAR
            ========================= */}

            <aside className="sidebar">

                <div className="sidebar-brand">

                    <div className="sidebar-logo">
                        DQ
                    </div>

                    <div>

                        <h2>
                            Data Quality
                        </h2>

                        <span>
                            Doctor
                        </span>

                    </div>

                </div>

                <div className="sidebar-section">

                    <p className="sidebar-label">
                        WORKSPACE
                    </p>

                    <button
                        className={`sidebar-item ${activeSection === "overview" ? "active" : ""}`}
                        onClick={() => scrollToSection("overview", "overview-section")}
                    >
                        <span className="sidebar-icon">
                            ▦
                        </span>

                        Dashboard
                    </button>

                    <button
                        className="sidebar-item"
                        onClick={() => navigate("/")}
                    >
                        <span className="sidebar-icon">
                            ↑
                        </span>

                        Upload Dataset
                    </button>

                    <button
                        className={`sidebar-item ${activeSection === "quality" ? "active" : ""}`}
                        onClick={() => scrollToSection("quality", "quality-section")}
                    >
                        <span className="sidebar-icon">
                            ◉
                        </span>

                        Data Quality
                    </button>

                    <button
                        className={`sidebar-item ${activeSection === "insights" ? "active" : ""}`}
                        onClick={() => scrollToSection("insights", "ml-section")}
                    >
                        <span className="sidebar-icon">
                            ✦
                        </span>

                        Insights
                    </button>

                </div>

                <div className="sidebar-bottom">

                    <div className="sidebar-status">

                        <span className="status-dot" />

                        <div>

                            <strong>
                                System Ready
                            </strong>

                            <span>
                                Analysis engine online
                            </span>

                        </div>

                    </div>

                </div>

            </aside>

            {/* =========================
                MAIN DASHBOARD
            ========================= */}

            <main className="dashboard-main">

                {/* HEADER */}

                <header id="overview-section" className="dashboard-header">

                    <div>

                        <p className="breadcrumb">
                            Workspace / Dashboard
                        </p>

                        <h1>
                            Dataset Overview
                        </h1>

                        <p className="dashboard-subtitle">
                            Monitor and understand the quality of your dataset.
                        </p>

                    </div>

                    <button
                        className="header-upload-button"
                        onClick={() => navigate("/")}
                    >
                        + New Dataset
                    </button>

                </header>

                {/* DATASET BANNER */}

                <section className="dataset-banner">

                    <div className="dataset-banner-left">

                        <div className="dataset-file-icon">

                            {upload?.file_type === "xlsx"
                                ? "XLSX"
                                : "CSV"}

                        </div>

                        <div>

                            <span className="dataset-label">
                                CURRENT DATASET
                            </span>

                            <h3>
                                {upload?.filename || "Dataset"}
                            </h3>

                            <p>

                                {dataset.rows} rows

                                <span>
                                    {" • "}
                                </span>

                                {dataset.columns} columns

                            </p>

                        </div>

                    </div>

                    <div className="dataset-id">

                        <span>
                            Dataset ID
                        </span>

                        <strong>
                            {activeDatasetId || "N/A"}
                        </strong>

                    </div>

                </section>

                {/* KPI CARDS */}

                <section className="kpi-grid">

                    {/* Overall Quality */}

                    <div className="kpi-card">

                        <div className="kpi-top">

                            <span>
                                Overall Quality
                            </span>

                            <div className="kpi-icon purple">
                                Q
                            </div>

                        </div>

                        <strong>
                            {overallScore.toFixed(2)}
                        </strong>

                        <div className="kpi-footer">

                            <span className="kpi-status good">
                                {quality.quality_level}
                            </span>

                            <span>
                                / 100
                            </span>

                        </div>

                    </div>

                    {/* Completeness */}

                    <div className="kpi-card">

                        <div className="kpi-top">

                            <span>
                                Completeness
                            </span>

                            <div className="kpi-icon green">
                                C
                            </div>

                        </div>

                        <strong>
                            {Number(
                                quality.completeness || 0
                            ).toFixed(2)}%
                        </strong>

                        <div className="mini-progress">

                            <span
                                style={{
                                    width: `${Math.min(
                                        Number(
                                            quality.completeness || 0
                                        ),
                                        100
                                    )}%`
                                }}
                            />

                        </div>

                    </div>

                    {/* Uniqueness */}

                    <div className="kpi-card">

                        <div className="kpi-top">

                            <span>
                                Uniqueness
                            </span>

                            <div className="kpi-icon blue">
                                U
                            </div>

                        </div>

                        <strong>
                            {Number(
                                quality.uniqueness || 0
                            ).toFixed(2)}%
                        </strong>

                        <div className="mini-progress">

                            <span
                                style={{
                                    width: `${Math.min(
                                        Number(
                                            quality.uniqueness || 0
                                        ),
                                        100
                                    )}%`
                                }}
                            />

                        </div>

                    </div>

                    {/* Validity */}

                    <div className="kpi-card">

                        <div className="kpi-top">

                            <span>
                                Validity
                            </span>

                            <div className="kpi-icon orange">
                                V
                            </div>

                        </div>

                        <strong>
                            {Number(
                                quality.validity || 0
                            ).toFixed(2)}%
                        </strong>

                        <div className="mini-progress">

                            <span
                                style={{
                                    width: `${Math.min(
                                        Number(
                                            quality.validity || 0
                                        ),
                                        100
                                    )}%`
                                }}
                            />

                        </div>

                    </div>

                </section>

                {/* QUALITY + ISSUES */}

                <section className="dashboard-grid">

                    {/* QUALITY OVERVIEW */}

                    <div className="quality-overview-card">

                        <div className="section-heading">

                            <div>

                                <span className="section-eyebrow">
                                    DATA HEALTH
                                </span>

                                <h2>
                                    Quality Overview
                                </h2>

                                <p>
                                    Composite assessment across key
                                    data-quality dimensions.
                                </p>

                            </div>

                            <span
                                className={`quality-badge ${getQualityClass(
                                    overallScore
                                )}`}
                            >
                                {quality.quality_level}
                            </span>

                        </div>

                        <div className="quality-content">

                            <div
                                className="quality-ring"
                                style={{
                                    "--score-degree":
                                        `${scoreDegree}deg`
                                }}
                            >

                                <div className="quality-ring-inner">

                                    <strong>
                                        {overallScore.toFixed(1)}
                                    </strong>

                                    <span>
                                        / 100
                                    </span>

                                </div>

                            </div>

                            <div className="quality-dimensions">

                                <div className="dimension-row">

                                    <span>
                                        Completeness
                                    </span>

                                    <strong>
                                        {Number(
                                            quality.completeness || 0
                                        ).toFixed(1)}%
                                    </strong>

                                    <div>

                                        <span
                                            style={{
                                                width:
                                                    `${Math.min(
                                                        Number(
                                                            quality.completeness || 0
                                                        ),
                                                        100
                                                    )}%`
                                            }}
                                        />

                                    </div>

                                </div>

                                <div className="dimension-row">

                                    <span>
                                        Uniqueness
                                    </span>

                                    <strong>
                                        {Number(
                                            quality.uniqueness || 0
                                        ).toFixed(1)}%
                                    </strong>

                                    <div>

                                        <span
                                            style={{
                                                width:
                                                    `${Math.min(
                                                        Number(
                                                            quality.uniqueness || 0
                                                        ),
                                                        100
                                                    )}%`
                                            }}
                                        />

                                    </div>

                                </div>

                                <div className="dimension-row">

                                    <span>
                                        Validity
                                    </span>

                                    <strong>
                                        {Number(
                                            quality.validity || 0
                                        ).toFixed(1)}%
                                    </strong>

                                    <div>

                                        <span
                                            style={{
                                                width:
                                                    `${Math.min(
                                                        Number(
                                                            quality.validity || 0
                                                        ),
                                                        100
                                                    )}%`
                                            }}
                                        />

                                    </div>

                                </div>

                                <div className="dimension-row">

                                    <span>
                                        Consistency
                                    </span>

                                    <strong>
                                        {Number(
                                            quality.consistency || 0
                                        ).toFixed(1)}%
                                    </strong>

                                    <div>

                                        <span
                                            style={{
                                                width:
                                                    `${Math.min(
                                                        Number(
                                                            quality.consistency || 0
                                                        ),
                                                        100
                                                    )}%`
                                            }}
                                        />

                                    </div>

                                </div>

                            </div>

                        </div>

                    </div>

                    {/* DETECTED ISSUES */}

                    <div className="issues-overview-card">

                        <div className="section-heading">

                            <div>

                                <span className="section-eyebrow">
                                    DATA HEALTH
                                </span>

                                <h2>
                                    Detected Issues
                                </h2>

                                <p>
                                    Potential quality problems found
                                    in the current dataset.
                                </p>

                            </div>

                        </div>

                        <div className="issue-grid">

                            <div className="issue-item">

                                <div className="issue-icon missing">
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

                            <div className="issue-item">

                                <div className="issue-icon duplicate">
                                    D
                                </div>

                                <div>

                                    <span>
                                        Duplicate Rows
                                    </span>

                                    <strong>
                                        {dataset.duplicate_rows || 0}
                                    </strong>

                                </div>

                            </div>

                            <div className="issue-item">

                                <div className="issue-icon outlier">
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

                            <div className="issue-item">

                                <div className="issue-icon invalid">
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

                            <div className="issue-item">

                                <div className="issue-icon consistency">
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

                </section>

                <div id="quality-section">
                    <QualityCharts
                        quality={quality}
                        issues={issues}
                        duplicateRows={dataset.duplicate_rows}
                    />
                </div>


                {/* =========================
                   INTELLIGENT CLEANING
                    ========================= */}
                <CleaningPanel
                    datasetId={activeDatasetId}
                    report={report}
                    onCleaningComplete={setCleaningResult}
                />


                {/* =========================
                MACHINE LEARNING
                  ========================= */}

                <div id="ml-section">
                    <MLResults
                        datasetId={activeDatasetId}
                        columns={cleaningResult?.cleaned_dataset?.column_names || dataset.column_names || []}
                        cleaningResult={cleaningResult}
                    />
                </div>

                {/* =========================
                    COLUMN QUALITY
                ========================= */}

                <section className="column-section">

                    <div className="section-heading">

                        <div>

                            <span className="section-eyebrow">
                                DATASET PROFILE
                            </span>

                            <h2>
                                Column Quality
                            </h2>

                            <p>
                                Quality assessment for each detected column.
                            </p>

                        </div>

                        <span className="column-count">
                            {dataset.columns} columns
                        </span>

                    </div>

                    <div className="column-table-wrapper">

                        <table className="column-table">

                            <thead>

                                <tr>

                                    <th>
                                        Column
                                    </th>

                                    <th>
                                        Detected Type
                                    </th>

                                    <th>
                                        Quality
                                    </th>

                                    <th>
                                        Missing
                                    </th>

                                    <th>
                                        Invalid
                                    </th>

                                    <th>
                                        Outliers
                                    </th>

                                </tr>

                            </thead>

                            <tbody>

                                {dataset.column_names.map(
                                    (column) => {

                                        const columnQuality =
                                            getColumnQuality(
                                                column
                                            );

                                        const missing =
                                            issues.missing?.[column]
                                                ?.missing_count || 0;

                                        const invalid =
                                            issues.validity?.[column]
                                                ?.invalid_count || 0;

                                        const outliers =
                                            issues.outliers?.[column]
                                                ?.outlier_count || 0;

                                        return (
                                            <tr
                                                key={column}
                                            >

                                                <td>

                                                    <strong>
                                                        {column}
                                                    </strong>

                                                </td>

                                                <td>

                                                    <span className="type-pill">

                                                        {issues.types?.[column] ||
                                                            dataset.data_types?.[column] ||
                                                            "unknown"}

                                                    </span>

                                                </td>

                                                <td>

                                                    <div className="table-quality">

                                                        <span>
                                                            {columnQuality}%
                                                        </span>

                                                        <div>

                                                            <span
                                                                style={{
                                                                    width:
                                                                        `${columnQuality}%`
                                                                }}
                                                            />

                                                        </div>

                                                    </div>

                                                </td>

                                                <td>
                                                    {missing}
                                                </td>

                                                <td>
                                                    {invalid}
                                                </td>

                                                <td>
                                                    {outliers}
                                                </td>

                                            </tr>
                                        );
                                    }
                                )}

                            </tbody>

                        </table>

                    </div>

                </section>

            </main>

        </div>
    );
}

export default DashboardPage;