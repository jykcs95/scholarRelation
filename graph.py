from collections import deque

class AuthorGraph:
    def __init__(self):
        # Maps an author key to a dictionary of {co_author_key: weight}
        self.adj_list = {}
        # Maps an author key to their actual Author object for metadata retrieval
        self.nodes = {}

    def add_author(self, author_key, author_obj):
        """Adds a unique author node to the graph."""
        if author_key not in self.adj_list:
            self.adj_list[author_key] = {}
            self.nodes[author_key] = author_obj

    def add_coauthorship(self, author_key1, author_key2):
        """Creates or increments a weighted edge between two authors."""
        if author_key1 == author_key2:
            return  # Skip self-loops
            
        # Ensure both nodes exist
        if author_key1 in self.adj_list and author_key2 in self.adj_list:
            # Undirected graph: update relationship both ways
            self.adj_list[author_key1][author_key2] = self.adj_list[author_key1].get(author_key2, 0) + 1
            self.adj_list[author_key2][author_key1] = self.adj_list[author_key2].get(author_key1, 0) + 1

    def bfs(self, start_key):
        """Traverses the network level-by-level to find closest collaborators."""
        visited = set()
        queue = deque([start_key])
        order = []

        visited.add(start_key)
        while queue:
            current = queue.popleft()
            order.append(current)

            for neighbor in self.adj_list.get(current, {}):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return order

    def dfs(self, start_key):
        """Traverses deep into a collaboration chain before backtracking."""
        visited = set()
        order = []

        def _dfs_helper(node_key):
            visited.add(node_key)
            order.append(node_key)
            for neighbor in self.adj_list.get(node_key, {}):
                if neighbor not in visited:
                    _dfs_helper(neighbor)

        if start_key in self.adj_list:
            _dfs_helper(start_key)
        return order
    
    def bfs_with_distances(self, start_key):
        """
        Traverses the network level-by-level tracking degrees of separation.
        Returns a dictionary of {node_key: degree_of_separation}.
        """
        distances = {start_key: 0}
        queue = deque([start_key])

        while queue:
            current = queue.popleft()
            current_dist = distances[current]

            for neighbor in self.adj_list.get(current, {}):
                if neighbor not in distances:
                    distances[neighbor] = current_dist + 1
                    queue.append(neighbor)
                    
        return distances