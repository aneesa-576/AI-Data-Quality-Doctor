import { useState } from "react";

import {
    evaluateML,
    compareMLPerformance
} from "../api/api";


function MetricCard({ title, value, suffix = "%" }) {

    return (
        <div className="ml-metric-card">

            <div className="ml-metric-title">
                {title}
            </div>

            <div className="ml-metric-value">
                {value}{suffix}
            </div>

        </div>
    );
}


export default function MLResults({

    datasetId,

    columns = [],

    cleaningResult

}) {


    const [targetColumn, setTargetColumn] = useState("");


    const [result, setResult] = useState(null);


    const [loading, setLoading] = useState(false);


    const [error, setError] = useState("");


    const [comparison, setComparison] = useState(null);


    const [comparisonLoading, setComparisonLoading] =
        useState(false);


    const [comparisonError, setComparisonError] =
        useState("");



    const handleEvaluate = async () => {


        if (!cleaningReady) {

            setError(
                "Please run Dataset Cleaning successfully before evaluating the ML model."
            );

            return;
        }


        if (!targetColumn) {

            setError(
                "Please select a target column"
            );

            return;
        }


        try {

            setLoading(true);

            setError("");

            setResult(null);


            const data = await evaluateML(

                datasetId,

                targetColumn,

                true

            );


            setResult(data);


        } catch (err) {
    		console.error("ML evaluation error:", err);

    		const message =
        	typeof err === "string"
            		? err
            		: err?.message ||
              		err?.detail ||
              		err?.response?.detail ||
              		JSON.stringify(err);

    		setError(message);


        } finally {

            setLoading(false);
        }
    };


    const handleComparison = async () => {


        if (!cleaningReady) {

            setComparisonError(
                "Please run Dataset Cleaning successfully before comparing ML performance."
            );

            return;
        }


        if (!targetColumn) {

            setComparisonError(
                "Please select a target column"
            );

            return;
        }


        try {

            setComparisonLoading(true);

            setComparisonError("");

            setComparison(null);


            const data =
                await compareMLPerformance(

                    datasetId,

                    targetColumn

                );


            setComparison(data);


        } catch (err) {
    		console.error("ML comparison error:", err);

    		const message =
       			 typeof err === "string"
            		? err
            		: err?.message ||
              		err?.detail ||
              		err?.response?.detail ||
              		JSON.stringify(err);

    			setComparisonError(message);

        } finally {

            setComparisonLoading(false);
        }
    };


    const evaluation =
        result?.evaluation;

    const cleaningReady =
        Boolean(cleaningResult?.cleaned_file);


    return (

        <section className="ml-section">

            <div className="ml-header">

                <div>

                    <span className="ml-eyebrow">
                        MACHINE LEARNING
                    </span>

                    <h2>
                        Model Evaluation
                    </h2>

                    <p>
                        Evaluate the cleaned dataset
                        using a Random Forest model
                        (auto-detects classification or
                        regression) and measure its
                        predictive performance.
                    </p>

                </div>

            </div>


            <div className="ml-control-card">

                <div className="ml-control-content">

                    <label htmlFor="target-column">
                        Target Column
                    </label>

                    <select
                        id="target-column"
                        value={targetColumn}
                        onChange={(event) => {

                            setTargetColumn(
                                event.target.value
                            );

                            setComparison(null);

                            setComparisonError("");
                        }}
                    >

                        <option value="">
                            Select target column
                        </option>

                        {columns.map((column) => (

                            <option
                                key={column}
                                value={column}
                            >
                                {column}
                            </option>

                        ))}

                    </select>

                    <small>
                        The target column is excluded
                        from the input features to
                        prevent target leakage.
                    </small>

                </div>


                <div
                    style={{
                        display: "flex",
                        gap: "12px",
                        flexWrap: "wrap"
                    }}
                >

                    <button
                        className="ml-evaluate-button"
                        onClick={handleEvaluate}
                        disabled={
                            loading ||
                            !targetColumn ||
                            !cleaningReady
                        }
                    >

                        {loading
                            ? "Evaluating..."
                            : "Evaluate Model"
                        }

                    </button>


                    <button
                        className="ml-evaluate-button"
                        onClick={handleComparison}
                        disabled={
                            comparisonLoading ||
                            !targetColumn ||
                            !cleaningReady
                        }
                    >

                        {comparisonLoading
                            ? "Comparing..."
                            : "Compare Before vs After"
                        }

                    </button>

                </div>

            </div>


            {error && (

                <div className="ml-error">
                    {error}
                </div>

            )}


            {comparisonError && (

                <div className="ml-error">
                    {comparisonError}
                </div>

            )}


            {evaluation && (

                <div className="ml-results">

                    <div className="ml-result-header">

                        <div>

                            <span className="ml-eyebrow">
                                EVALUATION COMPLETE
                            </span>

                            <h3>
                                {evaluation.task_type === "regression"
                                    ? "Regression Performance"
                                    : "Classification Performance"}
                            </h3>

                        </div>

                        <span className="ml-success-badge">
                            Evaluation Successful
                        </span>

                    </div>


                    <div className="ml-metrics-grid">

                        {evaluation.task_type === "regression" ? (
                            <>
                                <MetricCard
                                    title="R² Score"
                                    value={(evaluation.r2_score * 100).toFixed(2)}
                                    suffix="%"
                                />
                                <MetricCard
                                    title="RMSE"
                                    value={Number(evaluation.rmse).toFixed(4)}
                                    suffix=""
                                />
                                <MetricCard
                                    title="MAE"
                                    value={Number(evaluation.mae).toFixed(4)}
                                    suffix=""
                                />
                            </>
                        ) : (
                            <>
                                <MetricCard
                                    title="Accuracy"
                                    value={(evaluation.accuracy * 100).toFixed(2)}
                                />
                                <MetricCard
                                    title="Precision"
                                    value={(evaluation.precision * 100).toFixed(2)}
                                />
                                <MetricCard
                                    title="Recall"
                                    value={(evaluation.recall * 100).toFixed(2)}
                                />
                                <MetricCard
                                    title="F1 Score"
                                    value={(evaluation.f1_score * 100).toFixed(2)}
                                />
                            </>
                        )}

                    </div>


                    <div className="ml-dataset-info">

                        <div>

                            <span>
                                Dataset Rows
                            </span>

                            <strong>
                                {result.dataset.rows}
                            </strong>

                        </div>


                        <div>

                            <span>
                                Dataset Columns
                            </span>

                            <strong>
                                {result.dataset.columns}
                            </strong>

                        </div>


                        <div>

                            <span>
                                Target
                            </span>

                            <strong>
                                {
                                    result.dataset
                                        .target_column
                                }
                            </strong>

                        </div>


                        <div>

                            <span>
                                Features
                            </span>

                            <strong>
                                {
                                    result.dataset
                                        .feature_columns
                                        .length
                                }
                            </strong>

                        </div>

                    </div>

                </div>

            )}
                        {comparison && (

                <div className="ml-results">

                    <div className="ml-result-header">

                        <div>

                            <span className="ml-eyebrow">
                                BEFORE VS AFTER
                            </span>

                            <h3>
                                ML Performance Comparison
                            </h3>

                            <p>
                                {comparison.evaluation_method?.model || "Random Forest"} and{" "}
                                {comparison.evaluation_method?.cross_validation || "5-Fold Cross-Validation"} were
                                used for both datasets.
                            </p>

                        </div>

                        <span className="ml-success-badge">
                            Comparison Complete
                        </span>

                    </div>


                    <div className="ml-dataset-info">

                        <div>

                            <span>
                                Original Rows
                            </span>

                            <strong>
                                {comparison.before.rows}
                            </strong>

                        </div>


                        <div>

                            <span>
                                Cleaned Rows
                            </span>

                            <strong>
                                {comparison.after.rows}
                            </strong>

                        </div>


                        <div>

                            <span>
                                Original Features
                            </span>

                            <strong>
                                {comparison.before.features}
                            </strong>

                        </div>


                        <div>

                            <span>
                                Cleaned Features
                            </span>

                            <strong>
                                {comparison.after.features}
                            </strong>

                        </div>

                    </div>


                    <h4>
                        Cross-Validation Performance
                    </h4>


                    <div className="ml-metrics-grid">

                        {comparison.task_type === "regression" ? (
                            <>
                                <MetricCard
                                    title="Before R²"
                                    value={(comparison.before.cross_validation_metrics.r2_score * 100).toFixed(2)}
                                />
                                <MetricCard
                                    title="After R²"
                                    value={(comparison.after.cross_validation_metrics.r2_score * 100).toFixed(2)}
                                />
                                <MetricCard
                                    title="Before RMSE"
                                    value={Number(comparison.before.cross_validation_metrics.rmse).toFixed(4)}
                                    suffix=""
                                />
                                <MetricCard
                                    title="After RMSE"
                                    value={Number(comparison.after.cross_validation_metrics.rmse).toFixed(4)}
                                    suffix=""
                                />
                            </>
                        ) : (
                            <>
                                <MetricCard
                                    title="Before Accuracy"
                                    value={(comparison.before.cross_validation_metrics.accuracy * 100).toFixed(2)}
                                />
                                <MetricCard
                                    title="After Accuracy"
                                    value={(comparison.after.cross_validation_metrics.accuracy * 100).toFixed(2)}
                                />
                                <MetricCard
                                    title="Before F1"
                                    value={(comparison.before.cross_validation_metrics.f1_score * 100).toFixed(2)}
                                />
                                <MetricCard
                                    title="After F1"
                                    value={(comparison.after.cross_validation_metrics.f1_score * 100).toFixed(2)}
                                />
                            </>
                        )}

                    </div>


                    <h4>
                        Performance Change
                    </h4>


                    <div className="ml-dataset-info">

                        {comparison.task_type === "regression" ? (
                            <>
                                <div>
                                    <span>R² Change</span>
                                    <strong>
                                        {(comparison.improvement.cross_validation.r2_score * 100).toFixed(2)} pp
                                    </strong>
                                </div>
                                <div>
                                    <span>RMSE Change</span>
                                    <strong>
                                        {Number(comparison.improvement.cross_validation.rmse).toFixed(4)}
                                    </strong>
                                </div>
                                <div>
                                    <span>MAE Change</span>
                                    <strong>
                                        {Number(comparison.improvement.cross_validation.mae).toFixed(4)}
                                    </strong>
                                </div>
                            </>
                        ) : (
                            <>
                                <div>
                                    <span>Accuracy Change</span>
                                    <strong>
                                        {(comparison.improvement.cross_validation.accuracy * 100).toFixed(2)} pp
                                    </strong>
                                </div>
                                <div>
                                    <span>Precision Change</span>
                                    <strong>
                                        {(comparison.improvement.cross_validation.precision * 100).toFixed(2)} pp
                                    </strong>
                                </div>
                                <div>
                                    <span>Recall Change</span>
                                    <strong>
                                        {(comparison.improvement.cross_validation.recall * 100).toFixed(2)} pp
                                    </strong>
                                </div>
                                <div>
                                    <span>F1 Change</span>
                                    <strong>
                                        {(comparison.improvement.cross_validation.f1_score * 100).toFixed(2)} pp
                                    </strong>
                                </div>
                            </>
                        )}

                    </div>

                </div>

            )}


        </section>

    );

}