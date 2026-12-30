"use client";
import Link from "next/link";
import { useState } from "react";
import Report from "@/components/report";
import { Button, State, useAction, useLoad } from "@/components/ui";
import { api } from "@/lib/api";
import { Author, label } from "@/lib/types";

export default function Research() {
  const [id, setId] = useState("");
  const { busy, run } = useAction();
  const authors = useLoad(() => api<Author[]>("/authors"));
  const detail = useLoad(() => (id ? api(`/authors/${id}`) : Promise.resolve(null)), [id]);
  const author = authors.data?.find((a) => String(a.id) === id);
  const canRun = author && ["discovered", "researching", "qualified"].includes(author.stage);

  return (
    <>
      <h1 className="text-xl font-semibold">AI Research</h1>
      <State loading={authors.loading && !authors.data} error={authors.error} retry={authors.reload} />
      <div className="flex flex-wrap items-center gap-2">
        <select aria-label="Author" className="input !w-72" value={id} onChange={(e) => setId(e.target.value)}>
          <option value="">Select an author</option>
          {authors.data?.map((a) => <option key={a.id} value={a.id}>{a.full_name} ({label(a.stage)})</option>)}
        </select>
        <Button disabled={!canRun || busy} onClick={() => run(async () => {
          await api(`/authors/${id}/run`, "POST");
          authors.reload();
          detail.reload();
        }, "Workflow finished")}>{busy ? "Running..." : "Research and score"}</Button>
        {id && <Link className="text-sm text-indigo-600" href={`/authors/${id}`}>Open profile</Link>}
      </div>
      {author && !canRun && <p className="text-sm text-zinc-500">This author is past the research stage.</p>}
      {id && <State loading={detail.loading} error={detail.error} retry={detail.reload} />}
      {id && !detail.loading && detail.data && <Report research={detail.data.research[0]} score={detail.data.scores[0]} />}
    </>
  );
}
