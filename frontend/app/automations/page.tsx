"use client";
import { useState } from "react";
import { Button, Card, Empty, State, useAction, useLoad, useToast } from "@/components/ui";
import { api } from "@/lib/api";
import { label } from "@/lib/types";

export default function Automations() {
  const [days, setDays] = useState("5");
  const { busy, run } = useAction();
  const toast = useToast();
  const { data, error, loading, reload } = useLoad(() => api("/automations/jobs"));
  return (
    <>
      <h1 className="text-xl font-semibold">Automations</h1>
      <Card title="Follow-up check">
        <form className="flex flex-wrap items-center gap-2 text-sm" onSubmit={(e) => { e.preventDefault(); run(async () => {
          const r = await api(`/automations/run?days=${days}`, "POST");
          toast(`${r.follow_ups} follow-up drafts, ${r.reply_tasks} reply tasks, ${r.failed} failed`);
          reload();
        }); }}>
          Follow up after
          <input type="number" min={0} max={90} aria-label="Days" className="input !w-20" value={days} onChange={(e) => setDays(e.target.value)} />
          days without a response
          <Button type="submit" disabled={busy}>Run now</Button>
        </form>
        <p className="mt-2 text-xs text-zinc-500">Creates drafts and tasks only. It never sends messages.</p>
      </Card>
      <State loading={loading && !data} error={error} retry={reload} />
      {data && (
        <Card title="Execution history">
          {data.jobs.length === 0 && <Empty>No jobs yet.</Empty>}
          <ul className="space-y-1 text-sm">
            {data.jobs.map((j: any) => (
              <li key={j.id}>{j.created_at.slice(0, 10)} · {label(j.kind)} · {j.status} (attempts {j.attempts}) {j.detail}</li>
            ))}
          </ul>
        </Card>
      )}
    </>
  );
}
