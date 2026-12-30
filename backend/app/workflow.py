"""LangGraph: research -> score -> (draft if qualified) -> stop for human approval."""
import json
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from . import config, llm
from .scoring import score_author
from .workflow_settings import QUALIFY_AT


class State(TypedDict, total=False):
    author: dict
    research: dict
    score: dict
    draft: dict
    simulated: bool


def research_node(state: State) -> State:
    report, simulated = llm.research(state["author"])
    return {"research": report.model_dump(), "simulated": simulated}


def score_node(state: State) -> State:
    weights = json.loads(config.SCORING_WEIGHTS) if config.SCORING_WEIGHTS else None
    return {"score": score_author(state["author"], weights)}


def draft_node(state: State) -> State:
    message, _ = llm.draft(state["author"], "invitation", state["author"]["language"])
    return {"draft": message.model_dump()}


def build():
    g = StateGraph(State)
    g.add_node("research_agent", research_node)
    g.add_node("scoring_agent", score_node)
    g.add_node("outreach_agent", draft_node)
    g.add_edge(START, "research_agent")
    g.add_edge("research_agent", "scoring_agent")
    g.add_conditional_edges(
        "scoring_agent",
        lambda s: "outreach_agent" if s["score"]["total"] >= QUALIFY_AT else END,
        ["outreach_agent", END],
    )
    g.add_edge("outreach_agent", END)
    return g.compile()
