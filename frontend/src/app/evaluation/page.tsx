
"use client";

import { useCallback, useEffect, useState } from "react";
import { getEvaluation, EvaluationReport } from "@/lib/api";

const SCENE_ID = "scene_00042";

function formatLatency(ms: number) {
  const seconds = ms / 1000;

  if (seconds >= 60) {
    return `${(seconds / 60).toFixed(2)} min`;
  }

  return `${seconds.toFixed(2)} sec`;
}

function statusStyle(status: string) {
  switch (status) {
    case "correct":
      return "bg-emerald-500/15 text-emerald-400";
    case "incorrect":
      return "bg-red-500/15 text-red-400";
    case "unmatched":
      return "bg-amber-500/15 text-amber-400";
    default:
      return "bg-slate-500/15 text-slate-400";
  }
}

export default function EvaluationPage() {
  const [report, setReport] = useState<EvaluationReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadEvaluation = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const data = await getEvaluation(SCENE_ID);
      setReport(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to load evaluation"
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
  let cancelled = false;

  async function fetchInitialEvaluation() {
    try {
      const data = await getEvaluation(SCENE_ID);

      if (!cancelled) {
        setReport(data);
      }
    } catch (err) {
      if (!cancelled) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to load evaluation"
        );
      }
    } finally {
      if (!cancelled) {
        setLoading(false);
      }
    }
  }

  void fetchInitialEvaluation();

  return () => {
    cancelled = true;
  };
}, []);
  if (loading) {
    return (
      <main className="min-h-screen bg-slate-950 text-white flex items-center justify-center">
        <div className="text-center">
          <div className="mx-auto mb-4 h-10 w-10 animate-spin rounded-full border-4 border-slate-700 border-t-cyan-400" />
          <p className="text-slate-400">Loading evaluation report...</p>
        </div>
      </main>
    );
  }

  if (error || !report) {
    return (
      <main className="min-h-screen bg-slate-950 text-white p-8">
        <div className="mx-auto max-w-3xl rounded-2xl border border-red-500/30 bg-slate-900 p-8">
          <h1 className="text-xl font-semibold">Evaluation unavailable</h1>
          <p className="mt-3 text-sm text-red-300">
            {error || "No evaluation report was returned."}
          </p>
          <p className="mt-3 text-sm text-slate-400">
            Check that your FastAPI backend is running on port 8000 and that
            the scene evaluation result exists.
          </p>
          <button
            onClick={loadEvaluation}
            className="mt-6 rounded-lg bg-cyan-500 px-5 py-2 font-medium text-slate-950 hover:bg-cyan-400"
          >
            Try again
          </button>
        </div>
      </main>
    );
  }

  const { overall, category_accuracy, question_results } = report;

  const metrics = [
    {
      label: "Accuracy",
      value: `${overall.accuracy_percent.toFixed(2)}%`,
      detail: "Overall benchmark accuracy",
      color: "text-cyan-400",
    },
    {
      label: "Correct",
      value: overall.correct,
      detail: "Correct model answers",
      color: "text-emerald-400",
    },
    {
      label: "Incorrect",
      value: overall.incorrect,
      detail: "Incorrect model answers",
      color: "text-red-400",
    },
    {
      label: "Unmatched",
      value: overall.unmatched,
      detail: "Answers not matched to ground truth",
      color: "text-amber-400",
    },
  ];

  return (
    <main className="min-h-screen bg-slate-950 px-5 py-8 text-white md:px-10">
      <div className="mx-auto max-w-7xl space-y-8">

        <header className="flex flex-col justify-between gap-5 border-b border-slate-800 pb-6 md:flex-row md:items-center">
          <div>
            <p className="text-sm font-semibold tracking-widest text-cyan-400">
              VISIONBENCH AI
            </p>
            <h1 className="mt-2 text-3xl font-bold tracking-tight">
              Evaluation Dashboard
            </h1>
            <p className="mt-2 text-sm text-slate-400">
              Visual reasoning benchmark and model performance analysis
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <span className="rounded-lg border border-slate-700 bg-slate-900 px-4 py-2 text-sm text-slate-300">
              Scene: {report.scene_id}
            </span>
            <button
              onClick={loadEvaluation}
              className="rounded-lg bg-cyan-500 px-4 py-2 text-sm font-semibold text-slate-950 hover:bg-cyan-400"
            >
              Refresh
            </button>
          </div>
        </header>

        <section className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {metrics.map((metric) => (
            <div
              key={metric.label}
              className="rounded-2xl border border-slate-800 bg-slate-900 p-5"
            >
              <p className="text-sm text-slate-400">{metric.label}</p>
              <p className={`mt-3 text-3xl font-bold ${metric.color}`}>
                {metric.value}
              </p>
              <p className="mt-2 text-xs text-slate-500">
                {metric.detail}
              </p>
            </div>
          ))}
        </section>

        <section className="grid gap-5 lg:grid-cols-3">
          <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6 lg:col-span-2">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold">Category Performance</h2>
              <span className="text-xs text-slate-500">Accuracy by category</span>
            </div>

            <div className="mt-7 space-y-6">
              {Object.entries(category_accuracy).map(([category, data]) => (
                <div key={category}>
                  <div className="mb-2 flex justify-between gap-4 text-sm">
                    <span className="capitalize text-slate-300">
                      {category.replaceAll("_", " ")}
                    </span>
                    <span className="font-semibold text-white">
                      {data.accuracy_percent.toFixed(1)}%
                    </span>
                  </div>

                  <div className="h-3 overflow-hidden rounded-full bg-slate-800">
                    <div
                      className="h-full rounded-full bg-cyan-400 transition-all"
                      style={{
                        width: `${Math.max(
                          0,
                          Math.min(100, data.accuracy_percent)
                        )}%`,
                      }}
                    />
                  </div>

                  <p className="mt-2 text-xs text-slate-500">
                    {data.correct} correct / {data.total} total
                  </p>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-2xl border border-slate-800 bg-slate-900 p-6">
            <h2 className="text-lg font-semibold">Model Information</h2>

            <div className="mt-6 space-y-5">
              <div>
                <p className="text-xs text-slate-500">Provider</p>
                <p className="mt-1 font-medium capitalize">{report.provider}</p>
              </div>

              <div>
                <p className="text-xs text-slate-500">Model</p>
                <p className="mt-1 break-all font-medium">{report.model}</p>
              </div>

              <div>
                <p className="text-xs text-slate-500">Total Questions</p>
                <p className="mt-1 text-2xl font-bold">
                  {overall.total_questions}
                </p>
              </div>

              <div>
                <p className="text-xs text-slate-500">Evaluation Latency</p>
                <p className="mt-1 text-2xl font-bold text-cyan-400">
                  {formatLatency(report.latency_ms)}
                </p>
              </div>
            </div>
          </div>
        </section>

        <section className="overflow-hidden rounded-2xl border border-slate-800 bg-slate-900">
          <div className="border-b border-slate-800 p-6">
            <h2 className="text-lg font-semibold">Question-Level Results</h2>
            <p className="mt-1 text-sm text-slate-400">
              Comparison of model answers against benchmark ground truth
            </p>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-800/60 text-xs uppercase text-slate-400">
                <tr>
                  <th className="px-5 py-4">Question ID</th>
                  <th className="px-5 py-4">Category</th>
                  <th className="px-5 py-4">Ground Truth</th>
                  <th className="px-5 py-4">Model Answer</th>
                  <th className="px-5 py-4">Status</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-800">
                {question_results.map((question) => (
                  <tr
                    key={question.question_id}
                    className="hover:bg-slate-800/30"
                  >
                    <td className="whitespace-nowrap px-5 py-4 font-mono text-xs text-slate-300">
                      {question.question_id}
                    </td>
                    <td className="whitespace-nowrap px-5 py-4 capitalize text-slate-300">
                      {question.category.replaceAll("_", " ")}
                    </td>
                    <td className="px-5 py-4 text-slate-300">
                      {String(question.ground_truth)}
                    </td>
                    <td className="px-5 py-4 text-slate-300">
                      {question.model_answer === null
                        ? "No answer"
                        : String(question.model_answer)}
                    </td>
                    <td className="px-5 py-4">
                      <span
                        className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${statusStyle(
                          question.status
                        )}`}
                      >
                        {question.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <footer className="border-t border-slate-800 pt-5 text-center text-xs text-slate-500">
          VisionBench AI · Visual reasoning evaluation · Powered by real benchmark results
        </footer>
      </div>
    </main>
  );
}
