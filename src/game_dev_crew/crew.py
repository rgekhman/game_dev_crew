"""
GameDevCrew: a 3-agent crew (Lore Keeper, Narrative Writer, Consistency QA)
sharing one RAG knowledge base for lore-consistent content generation.
"""
import os

from crewai import LLM, Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import RagTool

KNOWLEDGE_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "knowledge")

# Explicit LLM for every agent — without this, CrewAI may fall back to an
# OpenAI default. This runs fully locally via Ollama: no API key, no cost,
# no cloud dependency at all (pairs with the local Ollama embeddings in
# build_lore_rag() below). Requires `ollama pull llama3.1:8b` first.
#
# Swap back to Claude any time by using:
#   claude_llm = LLM(model="anthropic/claude-sonnet-4-5-20250929")
# (needs ANTHROPIC_API_KEY in .env + billing set up on your Console account)
claude_llm = LLM(
    model="ollama/llama3.1:8b",
    base_url="http://localhost:11434",
)


def build_lore_rag() -> RagTool:
    """One RagTool instance = one shared ChromaDB collection.
    Pass this SAME instance to every agent that needs lore access so they
    all query the same vector store instead of each building their own.

    Embeddings run locally via Ollama (no OpenAI key, no cost, no network
    call out). Requires Ollama installed and running, with the model
    pulled first: `ollama pull nomic-embed-text`.
    """
    rag_tool = RagTool(
        config={
            "embedding_model": {
                "provider": "ollama",
                "config": {
                    "model_name": "nomic-embed-text",
                    "url": "http://localhost:11434",
                },
            }
        }
    ) 
    lore_dir = os.path.join(KNOWLEDGE_DIR, "lore")
    runs_dir = os.path.join(KNOWLEDGE_DIR, "previous_runs")

    if os.path.isdir(lore_dir) and os.listdir(lore_dir):
        rag_tool.add(data_type="directory", path=lore_dir)
    if os.path.isdir(runs_dir) and os.listdir(runs_dir):
        rag_tool.add(data_type="directory", path=runs_dir)

    return rag_tool


@CrewBase
class GameDevCrew:
    """Lore-consistent content generation crew."""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    def __init__(self) -> None:
        self.lore_rag = build_lore_rag()

    @agent
    def lore_keeper(self) -> Agent:
        return Agent(
            config=self.agents_config["lore_keeper"],
            tools=[self.lore_rag],
            llm=claude_llm,
            allow_delegation=False,
            verbose=True,
        )

    @agent
    def narrative_writer(self) -> Agent:
        return Agent(
            config=self.agents_config["narrative_writer"],
            tools=[self.lore_rag],
            llm=claude_llm,
            allow_delegation=True,
            verbose=True,
        )

    @agent
    def consistency_qa(self) -> Agent:
        return Agent(
            config=self.agents_config["consistency_qa"],
            tools=[self.lore_rag],
            llm=claude_llm,
            allow_delegation=False,
            verbose=True,
        )

    @task
    def write_dialogue_task(self) -> Task:
        return Task(config=self.tasks_config["write_dialogue_task"])

    @task
    def qa_review_task(self) -> Task:
        return Task(config=self.tasks_config["qa_review_task"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )