# Clarification agent

class ClarificationAgent:
    def __init__(self, state):
        self.state = state

    def clarify(self, requirements, existing_context=None):
        """Review requirements and generate clarification questions.

        Args:
            requirements (list[str] | list[dict]): The requirements to clarify.
            existing_context (str, optional): Additional context to help with clarification.

        Returns:
            list[dict]: Clarified requirement objects containing status and questions.
        """
        clarified = []
        questions = []

        if requirements is None:
            requirements = self.state.requirements

        for item in requirements:
            if isinstance(item, dict):
                text = item.get("text", "").strip()
            else:
                text = str(item).strip()

            if not text:
                question = "Can you provide the requirement details for this item?"
                status = "needs_clarification"
            else:
                status = "clarified"
                question = None

                lower_text = text.lower()
                if len(text) < 30:
                    status = "needs_clarification"
                    question = f"Can you expand this requirement: '{text}'?"
                elif any(token in lower_text for token in ["etc", "as needed", "as necessary", "something", "unspecified"]):
                    status = "needs_clarification"
                    question = f"This requirement is vague: '{text}'. What specifically should be included?"
                elif "data source" in lower_text and "table" not in lower_text and "schema" not in lower_text:
                    status = "needs_clarification"
                    question = f"Which data source or table does this requirement refer to?"
                elif "report" in lower_text and "frequency" not in lower_text:
                    status = "needs_clarification"
                    question = f"What frequency and format should the report use for: '{text}'?"

            clarified_item = {
                "requirement": text,
                "status": status,
                "question": question,
            }
            clarified.append(clarified_item)
            if question:
                questions.append(question)

        self.state.requirements = requirements
        self.state.clarified_requirements = clarified
        self.state.clarification_questions = questions
        self.state.clarification_context = existing_context

        return clarified
