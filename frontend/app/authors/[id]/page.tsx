"use client";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useState } from "react";
import Report from "@/components/report";
import { Badge, Button, Card, Empty, Select, State, useAction, useLoad } from "@/components/ui";
import { api } from "@/lib/api";
import { LANGUAGES, label } from "@/lib/types";

const OBJECTIVES = ["invitation", "introduction", "follow_up", "more_info", "welcome"];

export default function Profile() {
  const { id } = useParams<{ id: string }>();
  const [objective, setObjective] = useState("invitation");
  const [language, setLanguage] = useState("en");
  const [reply, setReply] = useState("");
  const { busy, run } = useAction();
  const { data, error, loading, reload } = useLoad(async () => {
    const d = await api(`/authors/${id}`);
    setLanguage(d.author.language);
    return d;
  }, [id]);
  if (!data) return <State loading={loading} error={error} retry={reload} />;
  const a = data.author;

  return (
    <>
      <h1 className="text-xl font-semibold">{a.full_name} {a.is_demo && <Badge>Fictional demo</Badge>}</h1>
      <Card>
        <p className="text-sm">{a.country} · {a.language} · {label(a.genre)} · <Badge>{label(a.stage)}</Badge></p>
        <p className="mt-2 text-sm">{a.bio || "No biography."}</p>
        <p className="mt-2 flex gap-3 text-sm">
          {a.profile_url && <a className="text-indigo-600" href={a.profile_url} target="_blank" rel="noreferrer">Profile</a>}
          {a.work_url && <a className="text-indigo-600" href={a.work_url} target="_blank" rel="noreferrer">Published work</a>}
        </p>
      </Card>
      <Card title="Generate outreach">
        <div className="flex flex-wrap items-center gap-2">
          <Select name="Objective" options={OBJECTIVES} value={objective} onChange={setObjective} />
          <Select name="Language" options={LANGUAGES} value={language} onChange={setLanguage} />
          <Button disabled={busy} onClick={() => run(async () => {
            await api(`/authors/${id}/drafts`, "POST", { objective, language });
            reload();
          }, "Draft saved")}>Generate draft</Button>
          <Link className="text-sm text-indigo-600" href="/outreach">Review drafts</Link>
        </div>
      </Card>
      <Report research={data.research[0]} score={data.scores[0]} />
      <Card title="Record a response from this author">
        <form className="flex gap-2" onSubmit={(e) => { e.preventDefault(); run(async () => {
          await api(`/authors/${id}/response`, "POST", { text: reply });
          setReply("");
          reload();
        }, "Response recorded"); }}>
          <input required className="input" placeholder="What did they say?" value={reply} onChange={(e) => setReply(e.target.value)} />
          <Button type="submit" disabled={busy}>Record</Button>
        </form>
      </Card>
      <Card title="History">
        {data.activity.length === 0 && <Empty>No history.</Empty>}
        <ul className="space-y-1 text-sm">
          {data.activity.map((x: any) => <li key={x.id}>{x.created_at.slice(0, 10)} · {label(x.action)} {x.detail}</li>)}
        </ul>
      </Card>
    </>
  );
}
