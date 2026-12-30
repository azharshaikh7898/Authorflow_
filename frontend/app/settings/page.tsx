"use client";
import { useEffect, useState } from "react";
import { Button, Card, Select, useAction, useToast } from "@/components/ui";
import { API_URL, api, getKey, setKey } from "@/lib/api";

export default function Settings() {
  const [key, setValue] = useState("");
  const [status, setStatus] = useState("");
  const [email, setEmail] = useState("");
  const [role, setRole] = useState("viewer");
  const [created, setCreated] = useState("");
  const { busy, run } = useAction();
  const toast = useToast();
  useEffect(() => setValue(getKey()), []);

  const connect = (e: React.FormEvent) => {
    e.preventDefault();
    setKey(key.trim());
    run(async () => {
      const health = await api("/health");
      await api("/analytics");
      setStatus(health.demo_mode ? "Connected. Demo mode: AI output is simulated." : "Connected. Claude is enabled.");
      toast("Connected");
    });
  };

  return (
    <>
      <h1 className="text-xl font-semibold">Settings</h1>
      <Card title="Connection">
        <p className="mb-2 text-sm text-zinc-500">API: {API_URL}</p>
        <form className="flex gap-2" onSubmit={connect}>
          <input type="password" required aria-label="API key" className="input" placeholder="Your API_KEY from backend/.env" value={key} onChange={(e) => setValue(e.target.value)} />
          <Button type="submit" disabled={busy}>Save and test</Button>
        </form>
        <p className="mt-2 text-sm">{status}</p>
        <p className="mt-1 text-xs text-zinc-500">The key is stored in this browser only. Do not use shared computers.</p>
      </Card>
      <Card title="Create a user key (admin only)">
        <form className="flex flex-wrap gap-2" onSubmit={(e) => { e.preventDefault(); run(async () => {
          const user = await api("/users", "POST", { email, role });
          setCreated(user.api_key);
        }, "User created"); }}>
          <input type="email" required className="input !w-64" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
          <Select name="Role" options={["viewer", "admin"]} value={role} onChange={setRole} />
          <Button type="submit" disabled={busy}>Create</Button>
        </form>
        {created && <p className="mt-2 break-all text-sm">Copy now, it is shown once: <code>{created}</code></p>}
      </Card>
    </>
  );
}
