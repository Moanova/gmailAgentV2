// Client API des runs (TSK22) — appelle l'API de l'app via le gateway (/api).

export interface RunOut {
  run_id: string;
  mode: string;
  statut: string;
  demarre_a?: string | null;
  termine_a?: string | null;
  erreur?: string | null;
}

export interface RapportOut {
  run_id: string;
  rapport: Record<string, unknown>;
}

async function appel<T>(chemin: string, init?: RequestInit): Promise<T> {
  const r = await fetch(chemin, {
    ...init,
    headers: { "content-type": "application/json", ...(init?.headers ?? {}) },
  });
  if (!r.ok) {
    throw new Error(`${r.status} ${chemin}`);
  }
  return (await r.json()) as T;
}

export const listerRuns = () => appel<RunOut[]>("/api/runs");

export const getRapport = (runId: string) =>
  appel<RapportOut>(`/api/runs/${runId}/rapport`);

export const lancerRun = (mode: "dry-run" | "reel" = "dry-run") =>
  appel<RunOut>("/api/runs", { method: "POST", body: JSON.stringify({ mode }) });

export const annulerRun = (runId: string) =>
  appel<RunOut>(`/api/runs/${runId}/cancel`, { method: "POST" });
