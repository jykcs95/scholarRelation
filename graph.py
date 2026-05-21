from collections import deque

# Create AuthorGraph Class
class AuthorGraph:
    def __init__(self):
        self.adj_list = {}  # {author_key: {co_author_key: weight}}
        self.nodes = {}     # {author_key: AuthorObject}

    def addAuthor(self, author_key, author_obj):
        if author_key not in self.adj_list:
            self.adj_list[author_key] = {}
            self.nodes[author_key] = author_obj

    # Assigns a direct precalculated weight between two authors.
    def addPrecalculatedCoauthorship(self, author_key1, author_key2, weight):
        if author_key1 == author_key2:
            return  
            
        if author_key1 in self.adj_list and author_key2 in self.adj_list:
            # Directly set the weight using your precalculated count
            self.adj_list[author_key1][author_key2] = weight
            self.adj_list[author_key2][author_key1] = weight

    # Traverses tracking distances and the custom edge weights.
    def bfsWithDistances(self, start_key):
        analysis_map = {start_key: (0, 0)}
        queue = deque([start_key])

        while queue:
            current = queue.popleft()
            current_dist, _ = analysis_map[current]

            for neighbor, weight in self.adj_list.get(current, {}).items():
                if neighbor not in analysis_map:
                    analysis_map[neighbor] = (current_dist + 1, weight)
                    queue.append(neighbor)
                    
        return analysis_map