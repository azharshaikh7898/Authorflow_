"use client";
import Link from "next/link";
import { useState } from "react";
import { Badge, Button, Card, useAction, useToast } from "./ui";
import { api } from "@/lib/api";
import { Draft, label } from "@/lib/types";

export default function DraftCard({ draft, name, onChange }: { draft: Draft; name: string; onChange: () => void }) {
  const [subject, setSubject] = useState(draft.subject);
  const [body, setBody] = useState(draft.body);
  const [email, setEmail] = useState("");
  const { busy, run } = useAction();
  const toast = useToast();
  const edited = subject !== draft.subject || body !== draft.body;
  const act = (fn: () => Promise<unknown>, message?: string) => run(async () => { await fn(); onChange(); }, message);

  return (
    <Card>
      <p className="mb-2 flex flex-wrap items-center gap-2 text-sm">
        <Link className="text-indigo-600" href={`/authors/${draft.author_id}`}>{name}</Link>
        <Badge>{label(draft.objective)}</Badge><Badge>{draft.language}</Badge><Badge>{label(draft.status)}</Badge>
        {draft.simulated && <Badge>Simulated</Badge>}
        <span className="text-zinc-500">{draft.created_at.slice(0, 10)}</span>
      </p>
      <input aria-label="Subject" className="input mb-2" value={subject} onChange={(e) => setSubject(e.target.value)} />
      <textarea aria-label="Message" className="input" rows={5} value={body} onChange={(e) => setBody(e.target.value)} />
      <p className="my-2 text-xs text-zinc-500">{draft.reasoning}</p>
      <div className="flex flex-wrap gap-2">
        <Button variant="ghost" disabled={busy || !edited} onClick={() => act(() => api(`/drafts/${draft.id}`, "PUT", { subject, body }), "Saved. Approve it again before sending.")}>Save edits</Button>
        <Button disabled={busy || edited || draft.status === "approved"} onClick={() => act(() => api(`/drafts/${draft.id}/decision`, "POST", { approve: true }), "Approved")}>Approve</Button>
        <Button variant="danger" disabled={busy || draft.status === "rejected"} onClick={() => act(() => api(`/drafts/${draft.id}/decision`, "POST", { approve: false }), "Rejected")}>Reject</Button>
        {draft.status === "approved" && !edited && (
          <form className="flex gap-2" onSubmit={(e) => { e.preventDefault(); act(async () => {
            const result = await api(`/drafts/${draft.id}/send`, "POST", { to_email: email });
            toast(result.mode === "mock" ? "Recorded as sent (mock, no email left the system)" : "Email sent");
          }); }}>
            <input type="email" required className="input" placeholder="Recipient email" value={email} onChange={(e) => setEmail(e.target.value)} />
            <Button type="submit" disabled={busy}>Send</Button>
          </form>
        )}
      </div>
    </Card>
  );
}
