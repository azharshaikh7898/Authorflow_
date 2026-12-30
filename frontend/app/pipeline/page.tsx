"use client";
import Link from "next/link";
import { useState } from "react";
import { Button, Dialog, Select, State, useAction, useLoad } from "@/components/ui";
import { api } from "@/lib/api";
import { Author, COUNTRIES, STAGES, label } from "@/lib/types";

export default function Pipeline() {
  const [q, setQ] = useState("");
  const [country, setCountry] = useState("");
  const [move, setMove] = useState<{ author: Author; stage: string } | null>(null);
  const [reason, setReason] = useState("");
  const { busy, run } = useAction();
  const { data, error, loading, reload } = useLoad(() => api<Author[]>("/authors"));
  const shown = (data || []).filter((a) => a.full_name.toLowerCase().includes(q.toLowerCase()) && (!country || a.country === country));

  const save = (e: React.FormEvent) => {
    e.preventDefault();
    run(async () => {
      await api(`/authors/${move!.author.id}/stage`, "PATCH", { stage: move!.stage, reason });
      setMove(null);
      setReason("");
      reload();
    }, "Stage updated");
  };

  return (
    <>
      <h1 className="text-xl font-semibold">Author Pipeline</h1>
      <div className="flex flex-wrap gap-2">
        <input className="input !w-56" placeholder="Search by name" value={q} onChange={(e) => setQ(e.target.value)} />
        <Select name="Country" all="All countries" options={COUNTRIES} value={country} onChange={setCountry} />
      </div>
      <State loading={loading && !data} error={error} retry={reload} />
      {data && (
        <div className="flex gap-3 overflow-x-auto pb-2">
          {STAGES.map((stage) => {
            const items = shown.filter((a) => a.stage === stage);
            return (
              <div key={stage} className="w-56 shrink-0 space-y-2">
                <h2 className="text-sm font-semibold">{label(stage)} <span className="text-zinc-500">{items.length}</span></h2>
                {items.map((a) => (
                  <div key={a.id} className="space-y-1 rounded-md border border-zinc-200 bg-white p-2 text-sm dark:border-zinc-800 dark:bg-zinc-900">
                    <Link className="text-indigo-600" href={`/authors/${a.id}`}>{a.full_name}</Link>
                    <p className="text-xs text-zinc-500">{a.country} · {label(a.genre)}</p>
                    <Select name={`Stage for ${a.full_name}`} options={STAGES} value={a.stage} onChange={(s) => setMove({ author: a, stage: s })} />
                  </div>
                ))}
              </div>
            );
          })}
        </div>
      )}
      {move && (
        <Dialog title={`Move ${move.author.full_name} to ${label(move.stage)}`} onClose={() => setMove(null)}>
          <form onSubmit={save} className="space-y-2">
            <textarea required minLength={3} className="input" placeholder="Reason" value={reason} onChange={(e) => setReason(e.target.value)} />
            <Button type="submit" disabled={busy}>Save</Button>
          </form>
        </Dialog>
      )}
    </>
  );
}
