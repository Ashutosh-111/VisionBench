
const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export type BackendHealth = {
  status: string;
  application: string;
  database: string;
};

export async function checkBackendHealth(): Promise<BackendHealth> {
  const response = await fetch(
    `${API_BASE_URL}/api/v1/health`,
    {
      cache: "no-store",
    }
  );

  if (!response.ok) {
    throw new Error(`Backend returned status ${response.status}`);
  }

  return response.json();
}
