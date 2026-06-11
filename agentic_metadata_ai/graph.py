# Graph utilities for metadata relationships and agent workflows.

class MetadataGraph:
    def __init__(self):
        self.nodes = []
        self.edges = []

    def add_node(self, node):
        self.nodes.append(node)

    def add_edge(self, from_node, to_node, relation=None):
        self.edges.append({"from": from_node, "to": to_node, "relation": relation})

    def get_neighbors(self, node):
        return [edge["to"] for edge in self.edges if edge["from"] == node]
