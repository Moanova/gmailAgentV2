import { describe, expect, mock, test } from "bun:test";

import {
  getHistorique,
  listerLibelles,
  listerSettings,
  migrerLibelle,
  putLibelle,
  putSetting,
} from "./api";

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

describe("admin api", () => {
  test("listerLibelles -> GET /api/admin/libelles", async () => {
    const f = mockFetch({ "suivi.traite": { libelle: "Agent/traité" } });
    const l = await listerLibelles();
    expect(f.mock.calls[0][0]).toBe("/api/admin/libelles");
    expect(l["suivi.traite"].libelle).toBe("Agent/traité");
  });

  test("putLibelle -> PUT /api/admin/libelles/{cle}", async () => {
    const f = mockFetch({ cle_logique: "suivi.traite", libelle: "Agent/traite-v2" });
    await putLibelle("suivi.traite", "Agent/traite-v2", "desc");
    expect(f.mock.calls[0][0]).toBe("/api/admin/libelles/suivi.traite");
    expect(f.mock.calls[0][1].method).toBe("PUT");
  });

  test("migrerLibelle -> POST .../migrer", async () => {
    const f = mockFetch({ cle_logique: "suivi.traite", libelle: "Agent/traite-v2" });
    await migrerLibelle("suivi.traite", "Agent/traite-v2");
    expect(f.mock.calls[0][0]).toBe("/api/admin/libelles/suivi.traite/migrer");
    expect(f.mock.calls[0][1].method).toBe("POST");
  });

  test("settings get/put", async () => {
    const f = mockFetch({ retention_runs_jours: { valeur: "90", type: "int" } });
    const s = await listerSettings();
    expect(f.mock.calls[0][0]).toBe("/api/admin/settings");
    expect(s.retention_runs_jours.valeur).toBe("90");
    mockFetch({ cle: "retention_runs_jours", valeur: "30" });
    await putSetting("retention_runs_jours", "30");
    expect(globalThis.fetch).toHaveBeenCalledWith(
      "/api/admin/settings/retention_runs_jours",
      expect.objectContaining({ method: "PUT" })
    );
  });

  test("getHistorique -> GET /api/admin/config-history", async () => {
    const f = mockFetch([{ id: 1, table: "settings", cle: "retention_runs_jours" }]);
    const h = await getHistorique();
    expect(f.mock.calls[0][0]).toBe("/api/admin/config-history");
    expect(h[0].table).toBe("settings");
  });

  test("erreur 400 levée", async () => {
    mockFetch({ detail: "libellé invalide" }, 400);
    await expect(putLibelle("bad key", "Agent/x", "")).rejects.toThrow("400");
  });
});
