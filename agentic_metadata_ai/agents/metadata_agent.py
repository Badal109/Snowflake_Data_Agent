# Metadata processing agent

class MetadataAgent:
    def __init__(self, state):
        self.state = state

    def process_metadata(self, metadata=None, snowflake_tools=None, database=None, schema=None):
        """Normalize metadata from a Snowflake source or raw metadata object."""
        if metadata is None:
            if snowflake_tools is None:
                metadata = self.state.metadata
            else:
                metadata = snowflake_tools.fetch_metadata(database=database, schema=schema)

        if metadata is None:
            raise ValueError("No metadata provided. Pass raw metadata or a configured SnowflakeTools instance.")

        normalized = {
            "database": metadata.get("database"),
            "schema": metadata.get("schema"),
            "schemas": metadata.get("schemas", []),
            "tables": metadata.get("tables", {}),
            "sources": metadata.get("sources", []),
        }

        self.state.metadata = normalized
        return normalized
