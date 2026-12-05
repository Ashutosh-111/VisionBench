
export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export type BackendHealth = {
  status: string;
  application: string;
  database: string;
};

export type SceneObject = {
  id: string;
  type: string;
  x: number;
  y: number;
  width: number;
  height: number;
  bbox: number[];
  center: number[];
  visible: boolean;
};

export type WarehouseScene = {
  scene_id: string;
  seed: number;
  renderer_version: string;
  canvas: {
    width: number;
    height: number;
    coordinate_system: string;
  };
  objects: SceneObject[];
  object_count: number;
  image_file: string;
  image_url: string;
};

export async function checkBackendHealth(): Promise<BackendHealth> {
  const response = await fetch(
    `${API_BASE_URL}/api/v1/health`,
    { cache: "no-store" }
  );

  if (!response.ok) {
    throw new Error(`Backend returned status ${response.status}`);
  }

  return response.json();
}

export async function generateScene(
  seed: number
): Promise<WarehouseScene> {
  const response = await fetch(
    `${API_BASE_URL}/api/v1/scenes/generate`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ seed }),
    }
  );

  if (!response.ok) {
    const error = await response.text();
    throw new Error(error || "Scene generation failed");
  }

  const result = await response.json();
  return result.scene;
}

export async function getScenes(): Promise<WarehouseScene[]> {
  const response = await fetch(
    `${API_BASE_URL}/api/v1/scenes`,
    { cache: "no-store" }
  );

  if (!response.ok) {
    throw new Error("Unable to load warehouse scenes");
  }

  const result = await response.json();
  return result.scenes;
}

export type EvaluationQuestionResult = {
  question_id: string;
  category: string;
  ground_truth: string | number | boolean;
  model_answer: string | number | boolean | null;
  status: "correct" | "incorrect" | "unmatched" | "missing";
};

export type CategoryAccuracy = {
  total: number;
  correct: number;
  incorrect: number;
  unmatched: number;
  missing: number;
  accuracy_percent: number;
};

export type EvaluationReport = {
  scene_id: string;
  provider: string;
  model: string;
  overall: {
    total_questions: number;
    correct: number;
    incorrect: number;
    unmatched: number;
    missing: number;
    accuracy_percent: number;
  };
  category_accuracy: Record<string, CategoryAccuracy>;
  question_results: EvaluationQuestionResult[];
  latency_ms: number;
};

export async function getEvaluation(
  sceneId: string
): Promise<EvaluationReport> {
  const response = await fetch(
    `${API_BASE_URL}/api/v1/evaluations/${sceneId}/score`,
    { cache: "no-store" }
  );

  if (!response.ok) {
    const error = await response.json().catch(() => null);

    throw new Error(
      error?.detail || `Unable to load evaluation (${response.status})`
    );
  }

  return response.json();
}
