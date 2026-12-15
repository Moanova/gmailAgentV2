// Client API admin (TSK23) — appelle l'API admin de l'app via le gateway (/api/admin).

export interface LibelleEntry {
  libelle: string;
  description: string;
}

export interface SettingEntry {
  valeur: string;
  type: string;
  description: string;
}

export interface HistoriqueEntry {
  id: number;
  table: string;
  cle: string;
  ancienne_valeur: string;
  nouvelle_valeur: string;
  timestamp: string;
  acteur: string;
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

export const listerLibelles = () =>
  appel<Record<string, LibelleEntry>>("/api/admin/libelles");

export const putLibelle = (cle: string, libelle: string, description: string) =>
  appel(`/api/admin/libelles/${encodeURIComponent(cle)}`, {
    method: "PUT",
    body: JSON.stringify({ libelle, description }),
  });

export const migrerLibelle = (cle: string, nouveauLibelle: string) =>
  appel(`/api/admin/libelles/${encodeURIComponent(cle)}/migrer`, {
    method: "POST",
    body: JSON.stringify({ nouveau_libelle: nouveauLibelle }),
  });

export const listerSettings = () =>
  appel<Record<string, SettingEntry>>("/api/admin/settings");

export const putSetting = (cle: string, valeur: string) =>
  appel(`/api/admin/settings/${encodeURIComponent(cle)}`, {
    method: "PUT",
    body: JSON.stringify({ valeur }),
  });

export const getHistorique = () =>
  appel<HistoriqueEntry[]>("/api/admin/config-history");
