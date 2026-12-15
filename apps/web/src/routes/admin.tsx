import { useQuery, useQueryClient } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";

import {
  getHistorique,
  listerLibelles,
  listerSettings,
  migrerLibelle,
  putLibelle,
  putSetting,
} from "../admin/api";

export const Route = createFileRoute("/admin")({
  component: PageAdmin,
});

function PageAdmin() {
  const queryClient = useQueryClient();
  const libelles = useQuery({ queryKey: ["admin", "libelles"], queryFn: listerLibelles });
  const settings = useQuery({ queryKey: ["admin", "settings"], queryFn: listerSettings });
  const historique = useQuery({ queryKey: ["admin", "history"], queryFn: getHistorique });
  const [migration, setMigration] = useState<Record<string, string>>({});
  const [edition, setEdition] = useState<Record<string, string>>({});

  const rafraichir = () =>
    queryClient.invalidateQueries({ queryKey: ["admin"] });

  const sauvegarderLibelle = async (cle: string) => {
    await putLibelle(cle, edition[cle] ?? "", "");
    await rafraichir();
  };

  const migrer = async (cle: string) => {
    const nouveau = migration[cle];
    if (nouveau) {
      await migrerLibelle(cle, nouveau);
      await rafraichir();
    }
  };

  const changerSetting = async (cle: string, valeur: string) => {
    await putSetting(cle, valeur);
    await rafraichir();
  };

  return (
    <main className="mx-auto max-w-3xl p-8">
      <h1 className="text-2xl font-semibold">Administration</h1>

      <h2 className="mt-6 text-lg font-semibold">Libellés</h2>
      <table className="mt-2 w-full text-left text-sm">
        <thead>
          <tr className="border-b">
            <th>Clé logique</th>
            <th>Libellé physique</th>
            <th>Migration</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {Object.entries(libelles.data ?? {}).map(([cle, entry]) => (
            <tr key={cle} className="border-b">
              <td className="font-mono">{cle}</td>
              <td>
                <input
                  className="w-full rounded border px-2 py-1"
                  value={edition[cle] ?? entry.libelle}
                  onChange={(e) => setEdition({ ...edition, [cle]: e.target.value })}
                />
              </td>
              <td>
                <input
                  className="w-full rounded border px-2 py-1"
                  placeholder="nouveau libellé"
                  value={migration[cle] ?? ""}
                  onChange={(e) => setMigration({ ...migration, [cle]: e.target.value })}
                />
              </td>
              <td className="flex gap-2">
                <button onClick={() => sauvegarderLibelle(cle)} className="underline">
                  Enregistrer
                </button>
                <button onClick={() => migrer(cle)} className="text-red-600 underline">
                  Migrer
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <h2 className="mt-8 text-lg font-semibold">Settings</h2>
      <table className="mt-2 w-full text-left text-sm">
        <tbody>
          {Object.entries(settings.data ?? {}).map(([cle, s]) => (
            <tr key={cle} className="border-b">
              <td className="font-mono">{cle}</td>
              <td>{s.description}</td>
              <td>
                <input
                  className="rounded border px-2 py-1"
                  defaultValue={s.valeur}
                  onBlur={(e) => changerSetting(cle, e.target.value)}
                />
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <h2 className="mt-8 text-lg font-semibold">Historique de configuration</h2>
      <ul className="mt-2 text-sm">
        {(historique.data ?? []).map((h) => (
          <li key={h.id}>
            {h.timestamp} — {h.table}/{h.cle} : {h.ancienne_valeur} → {h.nouvelle_valeur} ({h.acteur})
          </li>
        ))}
      </ul>
    </main>
  );
}
