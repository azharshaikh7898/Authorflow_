import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import DraftCard from "@/components/draft-card";

vi.mock("next/link", () => ({ default: (props: any) => <a {...props} /> }));
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

const draft = {
  id: 7, author_id: 1, objective: "invitation", language: "en", subject: "Hi", body: "Hello",
  reasoning: "r", status: "draft", simulated: true, created_at: "2026-01-01T00:00:00",
};

test("a draft cannot be sent before approval", () => {
  render(<DraftCard draft={draft} name="Demo" onChange={() => {}} />);
  expect(screen.queryByText("Send")).toBeNull();
});

test("approving calls the decision endpoint", async () => {
  const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => ({}) });
  vi.stubGlobal("fetch", fetchMock);
  const onChange = vi.fn();
  render(<DraftCard draft={draft} name="Demo" onChange={onChange} />);
  fireEvent.click(screen.getByText("Approve"));
  await waitFor(() => expect(onChange).toHaveBeenCalled());
  expect(fetchMock.mock.calls[0][0]).toContain("/drafts/7/decision");
});
