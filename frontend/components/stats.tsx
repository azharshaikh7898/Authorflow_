import { Card } from "./ui";

export default function Stats({ data }: { data: any }) {
  const items: [string, string | number][] = [
    ["Authors discovered", data.authors], ["Authors researched", data.researched],
    ["Qualified authors", data.funnel.qualified], ["Outreach drafts", data.drafts],
    ["Approved messages", data.approved], ["Responses received", data.responses],
    ["Interested authors", data.funnel.interested], ["Onboarded authors", data.onboarded],
    ["Conversion rate", `${data.conversion_rate}%`],
  ];
  return (
    <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
      {items.map(([name, value]) => (
        <Card key={name}><p className="text-xs text-zinc-500">{name}</p><p className="text-2xl font-semibold">{value}</p></Card>
      ))}
    </div>
  );
}
