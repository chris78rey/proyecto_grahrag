"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";

import { api } from "@/lib/api";
import type { DocumentItem } from "@/lib/types";

interface Props {
  organizationId: number;
}

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function DocumentsPanel({ organizationId }: Props) {
  const [docs, setDocs] = useState<DocumentItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  const load = useCallback(async () => {
    try {
      const items = await api.listDocuments(organizationId);
      setDocs(items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error al cargar documentos");
    } finally {
      setLoading(false);
    }
  }, [organizationId]);

  useEffect(() => {
    let cancelled = false;
    api
      .listDocuments(organizationId)
      .then((items) => {
        if (!cancelled) setDocs(items);
      })
      .catch((err) => {
        if (!cancelled) setError(err instanceof Error ? err.message : "Error al cargar documentos");
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [organizationId]);

  async function handleUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setError(null);
    try {
      await api.uploadDocument(organizationId, file);
      void load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error al subir");
    } finally {
      setUploading(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  }

  async function handleDelete(doc: DocumentItem) {
    if (!window.confirm(`¿Eliminar "${doc.filename}"? Esta acción no se puede deshacer.`)) return;
    setDeletingId(doc.id);
    setError(null);
    try {
      await api.deleteDocument(organizationId, doc.id);
      setDocs((current) => current.filter((item) => item.id !== doc.id));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error al eliminar");
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <main className="mx-auto w-full max-w-3xl p-6">
      <header className="mb-6 flex items-center justify-between">
        <h1 className="text-xl font-semibold">Documentos</h1>
        <Link href={`/organizations/${organizationId}/chat`} className="text-sm text-blue-600 hover:underline">
          ← Ir al chat
        </Link>
      </header>

      {error && <p className="mb-4 text-sm text-red-600">{error}</p>}

      <div className="mb-6 rounded-md border border-dashed border-gray-300 p-4 text-center">
        <input
          ref={fileRef}
          type="file"
          accept=".pdf,.docx,.txt,.md"
          onChange={(e) => void handleUpload(e)}
          className="hidden"
          id="file-input"
        />
        <label htmlFor="file-input" className="cursor-pointer text-sm text-blue-600 hover:underline">
          {uploading ? "Subiendo…" : "Subir documento (PDF, DOCX, TXT, MD · máx. 25 MB)"}
        </label>
      </div>

      {loading ? (
        <p className="text-sm text-gray-500">Cargando…</p>
      ) : docs.length === 0 ? (
        <p className="text-sm text-gray-500">Sin documentos. Sube el primero para poder consultarlo.</p>
      ) : (
        <ul className="space-y-2">
          {docs.map((doc) => (
            <li key={doc.id} className="flex items-center justify-between rounded-md border border-gray-200 p-3">
              <div>
                <p className="font-medium">{doc.filename}</p>
                <p className="text-xs text-gray-500">{formatBytes(doc.size_bytes)}</p>
              </div>
              <div className="flex items-center gap-2">
                <span className="rounded-full bg-gray-100 px-2 py-0.5 text-xs text-gray-600">{doc.status}</span>
                <button
                  type="button"
                  onClick={() => void handleDelete(doc)}
                  disabled={deletingId === doc.id}
                  className="text-xs text-red-600 hover:text-red-800 disabled:opacity-50"
                >
                  {deletingId === doc.id ? "Eliminando…" : "Eliminar"}
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
