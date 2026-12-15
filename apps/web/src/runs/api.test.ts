import { afterEach, describe, expect, mock, test } from "bun:test";

import { annulerRun, getRapport, listerRuns, lancerRun } from "./api";

const reponse = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json" },
  });

const mockFetch = (body: unknown, status = 200) => {
  const f = mock(() => Promise.resolve(reponse(body, status)));
  globalThis.fetch = f as unknown as typeof fetch;
  return f;
};

afterEach(() => {
  // bun restaure fetch entre les tests via le setup, mais on nettoie quand même
});

describe("runs api", () => {
  test("listerRuns appelle GET /api/runs", async () => {
    const f = mockFetch([{ run_id: "r1", mode: "dry-run", statut: "succes" }]);
    const runs = await listerRuns();
    expect(f).toHaveBeenCalledWith("/api/runs", expect.anything());
    expect(runs[0].run_id).toBe("r1");
  });

  test("getRapport appelle GET /api/runs/{id}/rapport", async () => {
    const f = mockFetch({ run_id: "r1", rapport: { statut_global: "succes" } });
    const r = await getRapport("r1");
    expect(f.mock.calls[0][0]).toBe("/api/runs/r1/rapport");
    expect(r.rapport.statut_global).toBe("succes");
  });

  test("lancerRun poste le mode (dry-run par défaut)", async () => {
    const f = mockFetch({ run_id: "r2", mode: "dry-run", statut: "en_cours" }, 201);
    const r = await lancerRun();
    expect(f.mock.calls[0][0]).toBe("/api/runs");
    expect(JSON.parse(f.mock.calls[0][1].body as string).mode).toBe("dry-run");
    expect(r.run_id).toBe("r2");
  });

  test("lancerRun avec mode reel", async () => {
    const f = mockFetch({ run_id: "r3", mode: "reel", statut: "en_cours" }, 201);
    await lancerRun("reel");
    expect(JSON.parse(f.mock.calls[0][1].body as string).mode).toBe("reel");
  });

  test("annulerRun poste cancel", async () => {
    const f = mockFetch({ run_id: "r1", mode: "", statut: "annule" });
    const r = await annulerRun("r1");
    expect(f.mock.calls[0][0]).toBe("/api/runs/r1/cancel");
    expect(r.statut).toBe("annule");
  });

  test("erreur HTTP levée", async () => {
    mockFetch({ detail: "mode invalide" }, 400);
    await expect(lancerRun("bidon")).rejects.toThrow("400");
  });
});
