import { useQuery, useQueryClient } from "@tanstack/react-query";
import { createFileRoute, Link } from "@tanstack/react-router";
import { useState } from "react";

import { annulerRun, lancerRun, listerRuns } from "../../runs/api";

export const Route = createFileRoute("/runs/")({
  component: PageRuns,
});

function PageRuns() {
  const queryClient = useQueryClient();
  const { data: runs, isLoading } = useQuery({ queryKey: ["runs"], queryFn: listerRuns });
  const [mode, setMode] = useState<"dry-run" | "reel">("dry-run");
  const [envoi, setEnvoi] = useState(false);

  const soumettre = async (e: React.FormEvent) => {
    e.preventDefault();
    setEnvoi(true);
    try {
      await lancerRun(mode);
      await queryClient.invalidateQueries({ queryKey: ["runs"] });
    } finally {
      setEnvoi(false);
    }
  };

  const annuler = async (runId: string) => {
    await annulerRun(runId);
    await queryClient.invalidateQueries({ queryKey: ["runs"] });
  };

  return (
    <main className="mx-auto max-w-3xl p-8">
      <h1 className="text-2xl font-semibold">Runs de tri</h1>

      <form onSubmit={soumettre} className="mt-4 flex gap-2">
        <select
          value={mode}
          onChange={(e) => setMode(e.target.value as "dry-run" | "reel")}
          className="rounded border px-2 py-1"
        >
          <option value="dry-run">dry-run</option>
          <option value="reel">reel</option>
        </select>
        <button
          type="submit"
          disabled={envoi}
          className="rounded bg-black px-3 py-1 text-white disabled:opacity-50"
        >
          Lancer un run
        </button>
      </form>

      {isLoading && <p className="mt-4">Chargement…</p>}
      <table className="mt-6 w-full text-left text-sm">
        <thead>
          <tr className="border-b">
            <th>Run</th>
            <th>Mode</th>
            <th>Statut</th>
            <th>Démarré</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {(runs ?? []).map((r) => (
            <tr key={r.run_id} className="border-b">
              <td>
                <Link to="/runs/$runId" params={{ runId: r.run_id }} className="underline">
                  {r.run_id.slice(0, 8)}
                </Link>
              </td>
              <td>{r.mode}</td>
              <td>{r.statut}</td>
              <td>{r.demarre_a ?? ""}</td>
              <td>
                {r.statut === "en_cours" && (
                  <button onClick={() => annuler(r.run_id)} className="text-red-600 underline">
                    Annuler
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
