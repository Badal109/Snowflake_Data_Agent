# Entry point for the agentic metadata AI application.

from agents.requirement_agent import RequirementAgent
from agents.clarification_agent import ClarificationAgent
from agents.metadata_agent import MetadataAgent
from agents.gap_analysis_agent import GapAnalysisAgent
from agents.recommendation_agent import RecommendationAgent
from agents.report_agent import ReportAgent
from tools.snowflake_tools import SnowflakeTools
from tools.rag_tools import RAGTools
from state import AppState


def run_snowflake_metadata_flow():
    state = AppState()
    snowflake = SnowflakeTools(state)
    metadata_agent = MetadataAgent(state)

    connection = snowflake.connect()
    print("Connected to Snowflake.")

    raw_metadata = snowflake.fetch_metadata()
    print(f"Fetched {len(raw_metadata.get('tables', {}))} tables from Snowflake.")

    normalized = metadata_agent.process_metadata(raw_metadata)
    print(f"Normalized metadata for database/schema: {normalized.get('database')}/{normalized.get('schema')}")
    return state


def main():
    state = AppState()
    snowflake = SnowflakeTools(state)
    rag = RAGTools(state)
    requirement_agent = RequirementAgent(state)
    clarification_agent = ClarificationAgent(state)
    metadata_agent = MetadataAgent(state)
    gap_analysis_agent = GapAnalysisAgent(state)
    recommendation_agent = RecommendationAgent(state)
    report_agent = ReportAgent(state)

    print("Agentic Metadata AI application initialized.")
    print("Run `python app.py` with Snowflake environment variables to fetch metadata.")


if __name__ == "__main__":
    run_snowflake_metadata_flow()
