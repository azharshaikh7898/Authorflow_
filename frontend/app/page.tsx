"use client";
import Link from "next/link";
import Stats from "@/components/stats";
import { Card, Empty, State, useLoad } from "@/components/ui";
import { api } from "@/lib/api";
import { label } from "@/lib/types";

export default function Overview() {
  const { data, error, loading, reload } = useLoad(() => api("/analytics"));
  return (
    <>
      <h1 className="text-xl font-semibold">Overview</h1>
      <p className="text-sm text-zinc-500">Demo authors are fictional. Simulated AI output is labelled.</p>
      <State loading={loading} error={error} retry={reload} />
      {data && (
        <>
          <Stats data={data} />
          <Card title="Recent activity">
            {data.recent_activity.length === 0 && <Empty>No activity yet.</Empty>}
            <ul className="space-y-1 text-sm">
              {data.recent_activity.map((a: any) => (
                <li key={a.id}>
                  <Link className="text-indigo-600" href={`/authors/${a.author_id}`}>Author #{a.author_id}</Link>{" "}
                  {label(a.action)} <span className="text-zinc-500">{a.created_at.slice(0, 10)}</span>
                </li>
              ))}
            </ul>
          </Card>
        </>
      )}
    </>
  );
}
