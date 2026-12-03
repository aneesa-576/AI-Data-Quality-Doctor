import React from "react";
import {
    ResponsiveContainer,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    PieChart,
    Pie,
    Cell
} from "recharts";

function QualityCharts({
    quality,
    issues,
    duplicateRows
}) {
    const qualityData = [
        {
            name: "Completeness",
            value: Number(quality?.completeness || 0)
        },
        {
            name: "Uniqueness",
            value: Number(quality?.uniqueness || 0)
        },
        {
            name: "Validity",
            value: Number(quality?.validity || 0)
        },
        {
            name: "Consistency",
            value: Number(quality?.consistency || 0)
        },
        {
            name: "Statistical",
            value: Number(
                quality?.statistical_integrity || 0
            )
        }
    ];

    const getIssueTotal = (section, field) => {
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

    const missing = getIssueTotal(
        issues?.missing,
        "missing_count"
    );

    const invalid = getIssueTotal(
        issues?.validity,
        "invalid_count"
    );

    const outliers = getIssueTotal(
        issues?.outliers,
        "outlier_count"
    );

    const consistency = Object.values(
        issues?.consistency || {}
    ).filter(
        item => item?.inconsistent
    ).length;

    const issueData = [
        {
            name: "Missing",
            value: missing
        },
        {
            name: "Duplicates",
            value: Number(duplicateRows || 0)
        },
        {
            name: "Outliers",
            value: outliers
        },
        {
            name: "Invalid",
            value: invalid
        },
        {
            name: "Consistency",
            value: consistency
        }
    ].filter(item => item.value > 0);

    const chartColors = [
        "#f59e0b",
        "#ef4444",
        "#8b5cf6",
        "#3b82f6",
        "#22c55e"
    ];

    return (
        <section className="charts-section">

            <div className="chart-card">

                <div className="chart-header">

                    <div>
                        <span className="section-eyebrow">
                            QUALITY ANALYTICS
                        </span>

                        <h2>
                            Quality Dimensions
                        </h2>

                        <p>
                            Comparison of the main data-quality dimensions.
                        </p>
                    </div>

                </div>

                <div className="chart-container">

                    <ResponsiveContainer
                        width="100%"
                        height={280}
                    >

                        <BarChart
                            data={qualityData}
                            margin={{
                                top: 10,
                                right: 10,
                                left: -20,
                                bottom: 10
                            }}
                        >

                            <CartesianGrid
                                strokeDasharray="3 3"
                                vertical={false}
                            />

                            <XAxis
                                dataKey="name"
                                tick={{
                                    fontSize: 10
                                }}
                            />

                            <YAxis
                                domain={[0, 100]}
                                tick={{
                                    fontSize: 10
                                }}
                            />

                            <Tooltip
                                formatter={(value) => [
                                    `${Number(value).toFixed(2)}%`,
                                    "Score"
                                ]}
                            />

                            <Bar
                                dataKey="value"
                                fill="#4f46e5"
                                radius={[
                                    5,
                                    5,
                                    0,
                                    0
                                ]}
                                barSize={34}
                            />

                        </BarChart>

                    </ResponsiveContainer>

                </div>

            </div>

            <div className="chart-card">

                <div className="chart-header">

                    <div>
                        <span className="section-eyebrow">
                            ISSUE ANALYSIS
                        </span>

                        <h2>
                            Issue Distribution
                        </h2>

                        <p>
                            Distribution of detected quality issues.
                        </p>
                    </div>

                </div>

                <div className="chart-container pie-container">

                    {issueData.length > 0 ? (

                        <ResponsiveContainer
                            width="100%"
                            height={280}
                        >

                            <PieChart>

                                <Pie
                                    data={issueData}
                                    dataKey="value"
                                    nameKey="name"
                                    cx="50%"
                                    cy="45%"
                                    innerRadius={65}
                                    outerRadius={100}
                                    paddingAngle={3}
                                >

                                    {issueData.map(
                                        (_, index) => (
                                            <Cell
                                                key={`cell-${index}`}
                                                fill={
                                                    chartColors[
                                                        index %
                                                        chartColors.length
                                                    ]
                                                }
                                            />
                                        )
                                    )}

                                </Pie>

                                <Tooltip />

                            </PieChart>

                        </ResponsiveContainer>

                    ) : (

                        <div className="no-issues-chart">

                            <strong>
                                No detected issues
                            </strong>

                            <span>
                                Your dataset has no recorded quality issues.
                            </span>

                        </div>

                    )}

                </div>

                <div className="chart-legend">

                    {issueData.map(
                        (item, index) => (

                            <div
                                className="legend-item"
                                key={item.name}
                            >

                                <span
                                    className="legend-dot"
                                    style={{
                                        background:
                                            chartColors[
                                                index %
                                                chartColors.length
                                            ]
                                    }}
                                />

                                <span>
                                    {item.name}
                                </span>

                                <strong>
                                    {item.value}
                                </strong>

                            </div>

                        )
                    )}

                </div>

            </div>

        </section>
    );
}

export default QualityCharts;