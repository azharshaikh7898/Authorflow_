import { Badge, Card, Empty } from "./ui";
import { label } from "@/lib/types";

export default function Report({ research, score }: { research?: any; score?: any }) {
  if (!research) return <Empty>No research yet. Run the AI workflow for this author.</Empty>;
  const r = research.report;
  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <Card title="Research report">
        <Badge>{research.simulated ? "Simulated (demo mode)" : "AI-generated, not verified"}</Badge>
        <dl className="mt-2 space-y-2 text-sm">
          {["summary", "genre_classification", "content_niche", "relevant_experience", "potential_fit"].map((k) => (
            <div key={k}><dt className="text-zinc-500">{label(k)}</dt><dd>{r[k]}</dd></div>
          ))}
          <div><dt className="text-zinc-500">Missing information</dt><dd>{r.missing_information.join(", ") || "None listed"}</dd></div>
          <div><dt className="text-zinc-500">Research confidence</dt><dd>{Math.round(r.confidence * 100)}%</dd></div>
        </dl>
      </Card>
      {score && (
        <Card title={`Lead score: ${score.total}/100`}>
          <ul className="space-y-2 text-sm">
            {Object.entries(score.detail.breakdown).map(([k, v]) => (
              <li key={k}><strong>{label(k)}: {String(v)}</strong><br /><span className="text-zinc-500">{score.detail.reasons[k]}</span></li>
            ))}
          </ul>
          <p className="mt-2 text-sm">Next action: {score.detail.next_action}</p>
          <p className="text-xs text-zinc-500">A triage aid, not a verified measure of quality.</p>
        </Card>
      )}
    </div>
  );
}
