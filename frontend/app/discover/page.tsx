"use client";
import Link from "next/link";
import { useState } from "react";
import { Badge, Button, Card, Dialog, Empty, Select, State, useAction, useLoad, useToast } from "@/components/ui";
import { api, download } from "@/lib/api";
import { Author, COUNTRIES, GENRES, LANGUAGES, label } from "@/lib/types";

const BLANK = { full_name: "", country: "India", language: "en", genre: "romance", bio: "", profile_url: "", work_url: "" };

export default function Discover() {
  const [filters, setFilters] = useState({ q: "", country: "", language: "", genre: "" });
  const [form, setForm] = useState<typeof BLANK | null>(null);
  const toast = useToast();
  const { busy, run } = useAction();
  const query = new URLSearchParams(Object.entries(filters).filter(([, v]) => v)).toString();
  const { data, error, loading, reload } = useLoad(() => api<Author[]>(`/authors?${query}`), [query]);
  const set = (key: string) => (value: string) => setFilters({ ...filters, [key]: value });

  const save = (e: React.FormEvent) => {
    e.preventDefault();
    run(async () => {
      await api("/authors", "POST", { ...form, profile_url: form!.profile_url || null, work_url: form!.work_url || null });
      setForm(null);
      reload();
    }, "Author added");
  };
  const upload = (file?: File) => file && run(async () => {
    const result = await api("/authors/import", "POST", { content: await file.text() });
    toast(`Imported ${result.created}, ${result.duplicates} duplicates, ${result.errors.length} rows with errors`);
    reload();
  });

  const [source, setSource] = useState("France");
  const find = () => run(async () => {
    const r = await api("/discovery/wikidata", "POST", { country: source, limit: 10 });
    toast(`Found ${r.found}, added ${r.created} new`);
    reload();
  });

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h1 className="text-xl font-semibold">Discover Authors</h1>
        <div className="flex flex-wrap gap-2">
          <Button onClick={() => setForm(BLANK)}>Add author</Button>
          <label className="cursor-pointer rounded-md border border-zinc-300 px-3 py-1.5 text-sm dark:border-zinc-700">
            Import CSV
            <input type="file" accept=".csv" className="hidden" onChange={(e) => { upload(e.target.files?.[0]); e.target.value = ""; }} />
          </label>
          <Button variant="ghost" disabled={busy} onClick={() => run(() => download("/authors/export.csv", "authors.csv"))}>Export CSV</Button>
        </div>
      </div>
      <div className="flex flex-wrap items-center gap-2 text-sm">
        Find living novelists on Wikidata
        <Select name="Source country" options={COUNTRIES} value={source} onChange={setSource} />
        <Button variant="ghost" disabled={busy} onClick={find}>{busy ? "Working..." : "Find authors"}</Button>
      </div>
      <div className="flex flex-wrap gap-2">
        <input className="input !w-56" placeholder="Search by name" value={filters.q} onChange={(e) => set("q")(e.target.value)} />
        <Select name="Country" all="All countries" options={COUNTRIES} value={filters.country} onChange={set("country")} />
        <Select name="Language" all="All languages" options={LANGUAGES} value={filters.language} onChange={set("language")} />
        <Select name="Genre" all="All genres" options={GENRES} value={filters.genre} onChange={set("genre")} />
      </div>
      <State loading={loading && !data} error={error} retry={reload} />
      {data?.length === 0 && <Empty>No authors match. Change the filters or add one.</Empty>}
      {!!data?.length && (
        <Card className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead><tr className="text-zinc-500"><th className="py-1">Name</th><th>Country</th><th>Language</th><th>Genre</th><th>Stage</th></tr></thead>
            <tbody>
              {data.map((a) => (
                <tr key={a.id} className="border-t border-zinc-200 dark:border-zinc-800">
                  <td className="py-1.5"><Link className="text-indigo-600" href={`/authors/${a.id}`}>{a.full_name}</Link> {a.is_demo && <Badge>Demo</Badge>}</td>
                  <td>{a.country}</td><td>{a.language}</td><td>{label(a.genre)}</td><td><Badge>{label(a.stage)}</Badge></td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
      {form && (
        <Dialog title="Add author" onClose={() => setForm(null)}>
          <form onSubmit={save} className="space-y-2">
            <input required minLength={2} className="input" placeholder="Full name" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
            <div className="flex flex-wrap gap-2">
              <Select name="Country" options={COUNTRIES} value={form.country} onChange={(v) => setForm({ ...form, country: v })} />
              <Select name="Language" options={LANGUAGES} value={form.language} onChange={(v) => setForm({ ...form, language: v })} />
              <Select name="Genre" options={GENRES} value={form.genre} onChange={(v) => setForm({ ...form, genre: v })} />
            </div>
            <textarea className="input" rows={4} placeholder="Short biography" value={form.bio} onChange={(e) => setForm({ ...form, bio: e.target.value })} />
            <input type="url" className="input" placeholder="Public profile URL" value={form.profile_url} onChange={(e) => setForm({ ...form, profile_url: e.target.value })} />
            <input type="url" className="input" placeholder="Published work URL" value={form.work_url} onChange={(e) => setForm({ ...form, work_url: e.target.value })} />
            <Button type="submit" disabled={busy}>Save</Button>
          </form>
        </Dialog>
      )}
    </>
  );
}
