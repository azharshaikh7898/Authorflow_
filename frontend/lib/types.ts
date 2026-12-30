export const STAGES = ["discovered", "researching", "qualified", "outreach_drafted", "contacted",
  "responded", "interested", "onboarded", "rejected"];
export const LANGUAGES = ["en", "fr", "de", "es"];
export const COUNTRIES = ["France", "Germany", "Mexico", "India"];
export const GENRES = ["romance", "thriller", "fantasy", "drama", "horror", "mystery", "poetry", "memoir"];
export const label = (s: string) => s.replace(/_/g, " ").replace(/^./, (c) => c.toUpperCase());

export type Author = {
  id: number; full_name: string; country: string; language: string; genre: string; bio: string;
  stage: string; source: string; notes: string; profile_url: string | null; work_url: string | null;
  is_demo: boolean; created_at: string;
};
export type Draft = {
  id: number; author_id: number; objective: string; language: string; subject: string; body: string;
  reasoning: string; status: string; simulated: boolean; created_at: string;
};
