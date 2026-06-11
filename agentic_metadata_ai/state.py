# Shared application state

class AppState:
    def __init__(self):
        self.requirements = []
        self.clarified_requirements = []
        self.clarification_questions = []
        self.clarification_context = None
        self.metadata = {}
        self.analysis = {}
        self.recommendations = []
        self.report = ""
