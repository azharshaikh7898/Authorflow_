"use client";
import { useState } from "react";
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import Stats from "@/components/stats";
import { Card, Empty, Select, State, useLoad } from "@/components/ui";
import { api } from "@/lib/api";
import { COUNTRIES, GENRES, LANGUAGES, label } from "@/lib/types";

export default function Analytics() {
  const [f, setF] = useState({ start: "", end: "", country: "", language: "", genre: "" });
  const query = new URLSearchParams(Object.entries(f).filter(([, v]) => v)).toString();
  const { data, error, loading, reload } = useLoad(() => api(`/analytics?${query}`), [query]);
  const set = (k: string) => (v: string) => setF({ ...f, [k]: v });
  const funnel = data ? Object.entries(data.funnel).map(([k, v]) => ({ name: label(k), count: v })) : [];
  const countries = data ? Object.entries(data.by_country).map(([name, count]) => ({ name, count })) : [];

  return (
    <>
      <h1 className="text-xl font-semibold">Analytics</h1>
      <div className="flex flex-wrap items-center gap-2">
        <input type="date" aria-label="Start date" className="input !w-auto" value={f.start} onChange={(e) => set("start")(e.target.value)} />
        <input type="date" aria-label="End date" className="input !w-auto" value={f.end} onChange={(e) => set("end")(e.target.value)} />
        <Select name="Country" all="All countries" options={COUNTRIES} value={f.country} onChange={set("country")} />
        <Select name="Language" all="All languages" options={LANGUAGES} value={f.language} onChange={set("language")} />
        <Select name="Genre" all="All genres" options={GENRES} value={f.genre} onChange={set("genre")} />
      </div>
      <State loading={loading && !data} error={error} retry={reload} />
      {data && data.authors === 0 && <Empty>No authors match these filters.</Empty>}
      {data && data.authors > 0 && (
        <>
          <Stats data={data} />
          <div className="grid gap-4 lg:grid-cols-2">
            <Card title="Funnel">
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={funnel} layout="vertical">
                  <XAxis type="number" allowDecimals={false} /><YAxis type="category" dataKey="name" width={90} /><Tooltip />
                  <Bar dataKey="count" fill="#6366f1" />
                </BarChart>
              </ResponsiveContainer>
            </Card>
            <Card title="Authors by country">
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={countries}>
                  <XAxis dataKey="name" /><YAxis allowDecimals={false} /><Tooltip />
                  <Bar dataKey="count" fill="#14b8a6" />
                </BarChart>
              </ResponsiveContainer>
            </Card>
            <Card title="Engagement events by day" className="lg:col-span-2">
              {data.engagement_trend.length === 0 ? <Empty>No engagement yet.</Empty> : (
                <ResponsiveContainer width="100%" height={260}>
                  <LineChart data={data.engagement_trend}>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                    <XAxis dataKey="date" /><YAxis allowDecimals={false} /><Tooltip />
                    <Line dataKey="events" stroke="#6366f1" />
                  </LineChart>
                </ResponsiveContainer>
              )}
            </Card>
          </div>
        </>
      )}
    </>
  );
}
