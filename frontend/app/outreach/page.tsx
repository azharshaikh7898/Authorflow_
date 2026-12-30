"use client";
import { useState } from "react";
import DraftCard from "@/components/draft-card";
import { Empty, Select, State, useLoad } from "@/components/ui";
import { api } from "@/lib/api";
import { Author, Draft } from "@/lib/types";

export default function Outreach() {
  const [status, setStatus] = useState("draft");
  const { data, error, loading, reload } = useLoad(async () => {
    const [drafts, authors] = await Promise.all([api<Draft[]>("/drafts"), api<Author[]>("/authors")]);
    return { drafts, names: new Map(authors.map((a) => [a.id, a.full_name])) };
  });
  const shown = data?.drafts.filter((d) => !status || d.status === status).reverse();
  return (
    <>
      <h1 className="text-xl font-semibold">Outreach Studio</h1>
      <p className="text-sm text-zinc-500">Nothing is sent without your approval. Create drafts from an author profile.</p>
      <Select name="Status" all="All statuses" options={["draft", "approved", "rejected"]} value={status} onChange={setStatus} />
      <State loading={loading && !data} error={error} retry={reload} />
      {shown?.length === 0 && <Empty>No drafts with this status.</Empty>}
      {shown?.map((d) => <DraftCard key={`${d.id}-${d.status}`} draft={d} name={data!.names.get(d.author_id) || "Author"} onChange={reload} />)}
    </>
  );
}
