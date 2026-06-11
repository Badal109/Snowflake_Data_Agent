# Snowflake integration tools

import os

try:
    import snowflake.connector
except ImportError:
    snowflake = None


class SnowflakeTools:
    def __init__(self, state):
        self.state = state
        self.connection = None

    def connect(
        self,
        user=None,
        password=None,
        account=None,
        warehouse=None,
        database=None,
        schema=None,
        role=None,
        authenticator=None,
    ):
        if snowflake is None:
            raise ImportError(
                "snowflake-connector-python is required. Install it with `pip install snowflake-connector-python`."
            )

        user = user or os.getenv("SNOWFLAKE_USER")
        password = password or os.getenv("SNOWFLAKE_PASSWORD")
        account = account or os.getenv("SNOWFLAKE_ACCOUNT")
        warehouse = warehouse or os.getenv("SNOWFLAKE_WAREHOUSE")
        database = database or os.getenv("SNOWFLAKE_DATABASE")
        schema = schema or os.getenv("SNOWFLAKE_SCHEMA")
        role = role or os.getenv("SNOWFLAKE_ROLE")
        authenticator = authenticator or os.getenv("SNOWFLAKE_AUTHENTICATOR")

        params = {
            "user": user,
            "password": password,
            "account": account,
            "warehouse": warehouse,
            "database": database,
            "schema": schema,
            "role": role,
        }
        if authenticator:
            params["authenticator"] = authenticator

        params = {k: v for k, v in params.items() if v is not None}

        if not params.get("user") or not params.get("account"):
            raise ValueError(
                "Snowflake connection requires SNOWFLAKE_USER and SNOWFLAKE_ACCOUNT. "
                "Provide them via arguments or environment variables."
            )

        self.connection = snowflake.connector.connect(**params)
        self.state.snowflake_connection = self.connection
        return self.connection

    def fetch_metadata(self):
        if self.connection is None:
            raise RuntimeError("Snowflake connection has not been established. Call connect() first.")

        cursor = self.connection.cursor()
        try:
            cursor.execute(
                "SELECT table_schema, table_name, table_type, comment FROM information_schema.tables "
                "WHERE table_schema NOT IN ('INFORMATION_SCHEMA')"
            )
            tables = {}
            for schema_name, table_name, table_type, comment in cursor.fetchall():
                key = f"{schema_name}.{table_name}" if schema_name else table_name
                tables[key] = {
                    "schema": schema_name,
                    "name": table_name,
                    "type": table_type,
                    "description": comment,
                    "columns": [],
                }

            cursor.execute(
                "SELECT table_schema, table_name, column_name, data_type, is_nullable, comment "
                "FROM information_schema.columns "
                "WHERE table_schema NOT IN ('INFORMATION_SCHEMA')"
            )
            for schema_name, table_name, column_name, data_type, is_nullable, comment in cursor.fetchall():
                key = f"{schema_name}.{table_name}" if schema_name else table_name
                if key not in tables:
                    tables[key] = {
                        "schema": schema_name,
                        "name": table_name,
                        "type": "TABLE",
                        "description": None,
                        "columns": [],
                    }
                tables[key]["columns"].append(
                    {
                        "name": column_name,
                        "type": data_type,
                        "nullable": is_nullable == "Y",
                        "description": comment,
                    }
                )

            metadata = {
                "tables": tables,
                "sources": list(tables.keys()),
            }
            self.state.metadata = metadata
            return metadata
        finally:
            cursor.close()
