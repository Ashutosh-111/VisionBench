
"use client";

import { useEffect, useState } from "react";
import {
  API_BASE_URL,
  generateScene,
  getScenes,
  WarehouseScene,
} from "@/lib/api";

export default function GeneratePage() {
  const [seed, setSeed] = useState("100");
  const [scene, setScene] = useState<WarehouseScene | null>(null);
  const [scenes, setScenes] = useState<WarehouseScene[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function loadScenes() {
    try {
      const result = await getScenes();
      setScenes(result);
    } catch (err) {
      console.error("Unable to load scenes:", err);
    }
  }

  useEffect(() => {
    let cancelled = false;

    async function fetchScenes() {
      try {
        const result = await getScenes();

        if (!cancelled) {
          setScenes(result);
        }
      } catch (err) {
        console.error("Unable to load scenes:", err);
      }
    }

    void fetchScenes();

    return () => {
      cancelled = true;
    };
  }, []);

  async function handleGenerate() {
    const numericSeed = Number(seed);

    if (
      !Number.isInteger(numericSeed) ||
      numericSeed < 0 ||
      numericSeed > 999999
    ) {
      setError("Enter a whole number between 0 and 999999.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const result = await generateScene(numericSeed);
      setScene(result);
      await loadScenes();
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  }

  function imageUrl(imagePath: string) {
    return `${API_BASE_URL}${imagePath}`;
  }

  return (
    <main className="min-h-screen bg-slate-950 p-6 text-white md:p-10">
      <div className="mx-auto max-w-6xl space-y-8">

        <header>
          <p className="text-sm font-medium text-blue-400">
            VISIONBENCH AI
          </p>

          <h1 className="mt-2 text-3xl font-bold">
            Warehouse Scene Generator
          </h1>

          <p className="mt-2 text-slate-400">
            Generate reproducible synthetic warehouse scenes
            for visual AI benchmarking.
          </p>
        </header>

        <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
          <h2 className="text-xl font-semibold">
            Generate a new scene
          </h2>

          <p className="mt-2 text-sm text-slate-400">
            Use a seed to generate a reproducible warehouse layout.
          </p>

          <div className="mt-5 flex flex-col gap-3 sm:flex-row">
            <input
              type="number"
              min="0"
              max="999999"
              value={seed}
              onChange={(event) => setSeed(event.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-3 text-white outline-none focus:border-blue-500"
              placeholder="Enter scene seed"
            />

            <button
              onClick={handleGenerate}
              disabled={loading}
              className="rounded-lg bg-blue-600 px-6 py-3 font-semibold text-white transition hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {loading ? "Generating..." : "Generate Scene"}
            </button>
          </div>

          {error && (
            <p className="mt-4 text-sm text-red-400">
              {error}
            </p>
          )}
        </section>

        {scene && (
          <section className="space-y-5 rounded-xl border border-slate-800 bg-slate-900 p-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-xl font-semibold">
                  Generated warehouse scene
                </h2>
                <p className="mt-1 text-sm text-slate-400">
                  {scene.scene_id}
                </p>
              </div>

              <span className="rounded-full bg-green-900 px-3 py-1 text-sm text-green-300">
                Generated successfully
              </span>
            </div>

            <div className="overflow-hidden rounded-lg border border-slate-700 bg-slate-950">
              <img
                src={imageUrl(scene.image_url)}
                alt={`Warehouse scene ${scene.scene_id}`}
                className="h-auto w-full"
              />
            </div>

            <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
              <div className="rounded-lg bg-slate-800 p-4">
                <p className="text-sm text-slate-400">Scene ID</p>
                <p className="mt-1 font-semibold">
                  {scene.scene_id}
                </p>
              </div>

              <div className="rounded-lg bg-slate-800 p-4">
                <p className="text-sm text-slate-400">Seed</p>
                <p className="mt-1 font-semibold">
                  {scene.seed}
                </p>
              </div>

              <div className="rounded-lg bg-slate-800 p-4">
                <p className="text-sm text-slate-400">Objects</p>
                <p className="mt-1 font-semibold">
                  {scene.object_count}
                </p>
              </div>

              <div className="rounded-lg bg-slate-800 p-4">
                <p className="text-sm text-slate-400">Image size</p>
                <p className="mt-1 font-semibold">
                  {scene.canvas.width} × {scene.canvas.height}
                </p>
              </div>
            </div>

            <div>
              <h3 className="mb-3 font-semibold">
                Objects in this scene
              </h3>

              <div className="flex flex-wrap gap-2">
                {scene.objects.map((object) => (
                  <span
                    key={object.id}
                    className="rounded-full border border-slate-700 px-3 py-1 text-sm text-slate-300"
                  >
                    {object.type}
                  </span>
                ))}
              </div>
            </div>
          </section>
        )}

        <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
          <div className="flex items-center justify-between gap-3">
            <h2 className="text-xl font-semibold">
              Previously generated scenes
            </h2>

            <button
              onClick={loadScenes}
              className="text-sm text-blue-400 hover:text-blue-300"
            >
              Refresh list
            </button>
          </div>

          {scenes.length === 0 ? (
            <p className="mt-5 text-sm text-slate-400">
              No scenes available yet.
            </p>
          ) : (
            <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {scenes.map((item) => (
                <button
                  key={item.scene_id}
                  onClick={() => setScene(item)}
                  className="rounded-lg border border-slate-700 p-4 text-left transition hover:border-blue-500"
                >
                  <p className="font-semibold">
                    {item.scene_id}
                  </p>
                  <p className="mt-1 text-sm text-slate-400">
                    Seed: {item.seed}
                  </p>
                  <p className="text-sm text-slate-400">
                    Objects: {item.object_count}
                  </p>
                </button>
              ))}
            </div>
          )}
        </section>

      </div>
    </main>
  );
}
