# Gap analysis agent

class GapAnalysisAgent:
    def __init__(self, state):
        self.state = state

    def analyze_gaps(self, requirements=None, metadata=None):
        """Compare requirements to available metadata and identify coverage gaps."""
        if requirements is None:
            requirements = self.state.clarified_requirements or self.state.requirements

        if metadata is None:
            metadata = self.state.metadata or {}

        tables = metadata.get("tables", {}) or {}
        sources = metadata.get("sources", []) or []
        reports = metadata.get("reports", []) or []
        tables_lower = {name.lower(): info for name, info in tables.items()}
        all_columns = {
            column.lower()
            for info in tables.values()
            for column in info.get("columns", [])
        }

        analysis = []

        if not requirements:
            analysis.append({
                "gap": "No requirements provided.",
                "category": "requirements",
                "severity": "high",
            })

        for item in requirements:
            if isinstance(item, dict):
                text = item.get("requirement") or item.get("text") or ""
                status = item.get("status")
            else:
                text = str(item)
                status = None

            text = text.strip()
            lower_text = text.lower()

            if not text:
                analysis.append({
                    "gap": "Empty requirement entry detected.",
                    "category": "requirements",
                    "severity": "high",
                })
                continue

            if status == "needs_clarification":
                analysis.append({
                    "gap": f"Requirement still needs clarification: '{text}'",
                    "category": "requirements",
                    "severity": "medium",
                })

            if any(token in lower_text for token in ["data source", "source", "table", "schema"]):
                if not tables and not sources:
                    analysis.append({
                        "gap": f"Requirement references data structure but no metadata sources or tables are available: '{text}'",
                        "category": "metadata",
                        "severity": "high",
                    })

            if "column" in lower_text:
                if not all_columns:
                    analysis.append({
                        "gap": f"Requirement requests column-level metadata but no columns are available: '{text}'",
                        "category": "metadata",
                        "severity": "high",
                    })
                else:
                    # identify explicit column names if present
                    tokens = [token.strip(" ,.'\"()") for token in lower_text.split()]
                    mentioned = [token for token in tokens if token in all_columns]
                    if "column" in lower_text and not mentioned:
                        analysis.append({
                            "gap": f"Requirement mentions columns but does not match existing column metadata: '{text}'",
                            "category": "metadata",
                            "severity": "medium",
                        })

            if any(token in lower_text for token in ["description", "business glossary", "data dictionary", "metadata details"]):
                missing_descriptions = []
                for table_name, info in tables_lower.items():
                    if not info.get("description"):
                        missing_descriptions.append(table_name)
                if missing_descriptions:
                    analysis.append({
                        "gap": f"Metadata descriptions are missing for tables: {', '.join(missing_descriptions)}",
                        "category": "metadata",
                        "severity": "medium",
                    })

            if "report" in lower_text:
                if not reports:
                    analysis.append({
                        "gap": f"Requirement requests reporting metadata but no report metadata is defined: '{text}'",
                        "category": "metadata",
                        "severity": "medium",
                    })
                elif not any("frequency" in text or "schedule" in text for text in reports):
                    analysis.append({
                        "gap": "Report metadata exists but may lack frequency or schedule details.",
                        "category": "metadata",
                        "severity": "low",
                    })

        if not analysis:
            analysis.append({
                "gap": "No gaps detected; requirements and metadata appear aligned.",
                "category": "summary",
                "severity": "low",
            })

        self.state.analysis = analysis
        return analysis
