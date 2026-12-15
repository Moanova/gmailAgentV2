import { useQuery, useQueryClient } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";

import { annulerRun, getRapport } from "../../runs/api";

export const Route = createFileRoute("/runs/$runId")({
  component: PageRunDetail,
});

function PageRunDetail() {
  const { runId } = Route.useParams();
  const queryClient = useQueryClient();
  const { data } = useQuery({
    queryKey: ["rapport", runId],
    queryFn: () => getRapport(runId),
  });

  const annuler = async () => {
    await annulerRun(runId);
    await queryClient.invalidateQueries({ queryKey: ["runs"] });
  };

  const rapport = data?.rapport ?? {};

  return (
    <main className="mx-auto max-w-3xl p-8">
      <h1 className="text-2xl font-semibold">Run {runId}</h1>
      <p className="mt-2 text-sm">
        Statut global : <strong>{String(rapport.statut_global ?? "—")}</strong>
        {rapport.etape_fautive ? ` (étape fautive : ${String(rapport.etape_fautive)})` : ""}
      </p>
      <button onClick={annuler} className="mt-4 rounded border px-3 py-1 text-red-600">
        Annuler le run
      </button>
      <h2 className="mt-6 text-lg font-semibold">Rapport final</h2>
      <pre className="mt-2 overflow-auto rounded bg-gray-100 p-4 text-xs">
        {JSON.stringify(rapport, null, 2)}
      </pre>
    </main>
  );
}
