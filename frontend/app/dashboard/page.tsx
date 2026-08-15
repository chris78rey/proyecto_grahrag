"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { api } from "@/lib/api";
import type { Organization } from "@/lib/types";

export default function DashboardPage() {
  const router = useRouter();
  const [orgs, setOrgs] = useState<Organization[]>([]);
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    api
      .listOrganizations()
      .then((items) => {
        if (!cancelled) setOrgs(items);
      })
      .catch((err) => {
        if (!cancelled) setError(err instanceof Error ? err.message : "Error al cargar");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      const org = await api.createOrganization(name);
      setName("");
      router.push(`/organizations/${org.id}/chat`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error al crear");
    }
  }

  function handleLogout() {
    localStorage.removeItem("grahrag_token");
    document.cookie = "grahrag_session=; path=/; max-age=0";
    router.push("/");
  }

  return (
    <main className="mx-auto w-full max-w-3xl p-6">
      <header className="mb-8 flex items-center justify-between">
        <h1 className="text-xl font-semibold">Mis organizaciones</h1>
        <button onClick={handleLogout} className="text-sm text-gray-500 hover:text-gray-700">
          Salir
        </button>
      </header>

      {error && <p className="mb-4 text-sm text-red-600">{error}</p>}

      <form onSubmit={handleCreate} className="mb-8 flex gap-2">
        <input
          type="text"
          required
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Nombre de la organización (ej. Acme S.A.)"
          className="flex-1 rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
        />
        <button
          type="submit"
          className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
        >
          Crear
        </button>
      </form>

      {loading ? (
        <p className="text-sm text-gray-500">Cargando…</p>
      ) : orgs.length === 0 ? (
        <p className="text-sm text-gray-500">
          Aún no tienes organizaciones. Crea una para empezar a cargar documentos.
        </p>
      ) : (
        <ul className="space-y-2">
          {orgs.map((org) => (
            <li
              key={org.id}
              className="flex items-center justify-between rounded-md border border-gray-200 p-4"
            >
              <div>
                <p className="font-medium">{org.name}</p>
                <p className="text-xs text-gray-500">Plan: {org.plan}</p>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => router.push(`/organizations/${org.id}/documents`)}
                  className="rounded-md border border-gray-300 px-3 py-1.5 text-sm hover:bg-gray-50"
                >
                  Documentos
                </button>
                <button
                  onClick={() => router.push(`/organizations/${org.id}/chat`)}
                  className="rounded-md bg-blue-600 px-3 py-1.5 text-sm text-white hover:bg-blue-700"
                >
                  Consultar
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
