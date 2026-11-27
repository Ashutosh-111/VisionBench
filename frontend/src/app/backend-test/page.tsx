
"use client";

import { useEffect, useState } from "react";
import { checkBackendHealth, BackendHealth } from "@/lib/api";

export default function BackendTestPage() {
  const [data, setData] = useState<BackendHealth | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function testConnection() {
      try {
        const result = await checkBackendHealth();
        setData(result);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Unable to connect to backend"
        );
      } finally {
        setLoading(false);
      }
    }

    testConnection();
  }, []);

  return (
    <main className="min-h-screen bg-slate-950 p-8 text-white">
      <div className="mx-auto max-w-2xl rounded-xl border border-slate-700 p-8">
        <h1 className="text-3xl font-bold">
          VisionBench AI
        </h1>

        <p className="mt-2 text-slate-400">
          Frontend and backend connection test
        </p>

        {loading && (
          <p className="mt-8">Checking backend connection...</p>
        )}

        {data && (
          <div className="mt-8 space-y-4">
            <p className="text-xl font-semibold text-green-400">
              Backend connected successfully!
            </p>

            <p>Application: {data.application}</p>
            <p>API status: {data.status}</p>
            <p>Database: {data.database}</p>
          </div>
        )}

        {error && (
          <div className="mt-8 text-red-400">
            <p className="font-semibold">Connection failed</p>
            <p>{error}</p>
            <p className="mt-2 text-sm text-slate-400">
              Check that FastAPI is running on port 8000.
            </p>
          </div>
        )}
      </div>
    </main>
  );
}
