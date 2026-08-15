"use client";

import { useState } from "react";
import Link from "next/link";

import { api } from "@/lib/api";
import type { QueryResponse } from "@/lib/types";

interface Props {
  organizationId: number;
}

interface Message {
  question: string;
  response: QueryResponse | null;
  error: string | null;
}

export default function ChatPanel({ organizationId }: Props) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const q = question.trim();
    if (!q || loading) return;
    setQuestion("");
    setLoading(true);
    setMessages((prev) => [...prev, { question: q, response: null, error: null }]);

    try {
      const response = await api.runQuery(organizationId, q);
      setMessages((prev) => {
        const next = [...prev];
        next[next.length - 1] = { question: q, response, error: null };
        return next;
      });
    } catch (err) {
      setMessages((prev) => {
        const next = [...prev];
        next[next.length - 1] = {
          question: q,
          response: null,
          error: err instanceof Error ? err.message : "Error en la consulta",
        };
        return next;
      });
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto flex h-full w-full max-w-3xl flex-col p-6">
      <header className="mb-4 flex items-center justify-between">
        <h1 className="text-xl font-semibold">Asistente GraphRAG</h1>
        <div className="flex gap-3 text-sm">
          <Link href={`/organizations/${organizationId}/documents`} className="text-blue-600 hover:underline">
            Documentos
          </Link>
          <Link href="/dashboard" className="text-gray-500 hover:underline">
            Organizaciones
          </Link>
        </div>
      </header>

      <div className="flex-1 space-y-4 overflow-y-auto rounded-md border border-gray-200 p-4">
        {messages.length === 0 && (
          <p className="text-center text-sm text-gray-400">
            Pregunta sobre tu documentación. Las respuestas incluyen citas a las fuentes.
          </p>
        )}

        {messages.map((m, i) => (
          <div key={i} className="space-y-2">
            <div className="flex justify-end">
              <div className="max-w-[80%] rounded-lg bg-blue-600 px-3 py-2 text-sm text-white">
                {m.question}
              </div>
            </div>

            {m.error && (
              <div className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{m.error}</div>
            )}

            {m.response && (
              <div className="max-w-[90%] space-y-2 rounded-lg bg-gray-100 px-3 py-2 text-sm">
                {m.response.warning && (
                  <p className="rounded bg-amber-50 px-2 py-1 text-amber-800">
                    ⚠ {m.response.warning}
                  </p>
                )}
                {m.response.answer ? (
                  <p className="whitespace-pre-wrap">{m.response.answer}</p>
                ) : !m.response.warning ? (
                  <p className="text-gray-500">Sin respuesta.</p>
                ) : null}
                {m.response.citations.length > 0 && (
                  <p className="text-xs text-gray-500">
                    Fuentes: {m.response.citations.map((c) => `[${c}]`).join(" ")}
                  </p>
                )}
              </div>
            )}

            {!m.response && !m.error && loading && i === messages.length - 1 && (
              <div className="rounded-lg bg-gray-100 px-3 py-2 text-sm text-gray-500">
                Consultando fuentes…
              </div>
            )}
          </div>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="mt-4 flex gap-2">
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Escribe tu pregunta…"
          className="flex-1 rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none"
        />
        <button
          type="submit"
          disabled={loading}
          className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:opacity-50"
        >
          Enviar
        </button>
      </form>
    </main>
  );
}
