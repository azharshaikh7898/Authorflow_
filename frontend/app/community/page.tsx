"use client";
import { useState } from "react";
import { Badge, Button, Card, Empty, State, useAction, useLoad, useToast } from "@/components/ui";
import { api } from "@/lib/api";
import { label } from "@/lib/types";

export default function Community() {
  const [selected, setSelected] = useState<number>();
  const [user, setUser] = useState("test-user");
  const [text, setText] = useState("");
  const [reply, setReply] = useState("");
  const { busy, run } = useAction();
  const toast = useToast();
  const list = useLoad(() => api<any[]>("/community/conversations"));
  const thread = useLoad(() => (selected ? api(`/community/conversations/${selected}`) : Promise.resolve(null)), [selected]);
  const refresh = () => { list.reload(); thread.reload(); };

  return (
    <>
      <h1 className="text-xl font-semibold">Community</h1>
      <Card title="Simulate an incoming message (mock mode)">
        <form className="flex flex-wrap gap-2" onSubmit={(e) => { e.preventDefault(); run(async () => {
          const r = await api("/community/messages", "POST", { external_user: user, text });
          toast(`${r.category}: ${r.auto_replied ? "answered from FAQ" : "needs a human"}`);
          setSelected(r.conversation_id);
          setText("");
          refresh();
        }); }}>
          <input required aria-label="User" className="input !w-40" value={user} onChange={(e) => setUser(e.target.value)} />
          <input required className="input min-w-0 flex-1" placeholder="Message, e.g. How do I submit my manuscript?" value={text} onChange={(e) => setText(e.target.value)} />
          <Button type="submit" disabled={busy}>Receive</Button>
        </form>
      </Card>
      <State loading={list.loading && !list.data} error={list.error} retry={list.reload} />
      <div className="grid gap-4 lg:grid-cols-3">
        <Card title="Conversations">
          {list.data?.length === 0 && <Empty>No conversations yet.</Empty>}
          {list.data?.map((c) => (
            <button key={c.id} onClick={() => setSelected(c.id)} className="flex w-full justify-between gap-2 py-1.5 text-sm">
              <span>{c.external_user}</span><Badge>{label(c.status)}</Badge>
            </button>
          ))}
        </Card>
        <Card title="Messages" className="lg:col-span-2">
          {!selected && <Empty>Select a conversation.</Empty>}
          {thread.data?.messages.map((m: any) => (
            <p key={m.id} className={`mb-2 text-sm ${m.direction === "out" ? "text-right" : ""}`}>
              {m.text} {m.category && <Badge>{m.category}</Badge>}
            </p>
          ))}
          {selected && (
            <form className="flex gap-2" onSubmit={(e) => { e.preventDefault(); run(async () => {
              await api(`/community/conversations/${selected}/reply`, "POST", { text: reply });
              setReply("");
              refresh();
            }, "Reply recorded"); }}>
              <input required className="input" placeholder="Human reply (recorded, not posted to Discord)" value={reply} onChange={(e) => setReply(e.target.value)} />
              <Button type="submit" disabled={busy}>Reply</Button>
            </form>
          )}
        </Card>
      </div>
    </>
  );
}
