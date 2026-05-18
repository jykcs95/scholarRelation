from graph import AuthorGraph
from utilities import orcid_api, parser

def analyze_relationships(works_data, contributor_registry):
    """
    Builds a custom collaboration graph and runs BFS/DFS traversal algorithms.
    """
    # 1. Initialize the custom graph structure
    graph = AuthorGraph()
    for key, author_obj in contributor_registry.items():
        graph.add_author(key, author_obj)
        
    # 2. Extract co-authors per work to draw relationship lines (edges)
    works = works_data if isinstance(works_data, list) else [works_data]
    for work in works:
        contributors = work.get("contributors", {}).get("contributor", [])
        
        # Collect all parsed keys present on this specific paper
        paper_author_keys = []
        for contributor in contributors:
            credit_name = contributor.get("credit-name", {}).get("value", "")
            if credit_name:
                credit_name = credit_name.replace("‘", "").replace("’", "")
                parsed = parser.parse_name(credit_name)
                current_key = (parsed["first_name"], parsed["last_name"])
                
                # Check against registry to use cleaned names
                if current_key in contributor_registry:
                    paper_author_keys.append(current_key)
                    
        # Create connections between all co-authors on this paper
        for i in range(len(paper_author_keys)):
            for j in range(i + 1, len(paper_author_keys)):
                graph.add_coauthorship(paper_author_keys[i], paper_author_keys[j])

    # 3. Find a starting point for traversals (the author with highest paper count)
    if not contributor_registry:
        print("\nNo contributors found to map.")
        return
        
    root_key = list(contributor_registry.keys())[0]
    root_author = graph.nodes[root_key]
    print(f"\n[Root Node Chosen for Traversals: {root_author.first_name} {root_author.last_name}]")

    # 4. Run Breadth-First Search (Closest collaborators first)
    print("\n--- BFS Dependency Mapping ---")
    bfs_result = graph.bfs(root_key)
    for key in bfs_result:
        author = graph.nodes[key]
        print(f" -> {author.first_name} {author.last_name}")

    # 5. Run Depth-First Search (Deep relational chains first)
    print("\n--- DFS Dependency Mapping ---")
    dfs_result = graph.dfs(root_key)
    for key in dfs_result:
        author = graph.nodes[key]
        print(f" -> {author.first_name} {author.last_name}")

if __name__ == "__main__":
    #Ask the user to search either by ORCID ID or by name and affiliation
    id = input("Enter ORCID ID (or press Enter to search by name and affiliation): ").strip()

    if id:
        first_name = ""
        last_name = ""
        affiliation = ""
    else:
        first_name = input("Enter first name: ").strip()
        last_name = input("Enter last name: ").strip()
        affiliation = input("Enter affiliation: ").strip()

    #Make the API call to get the data and store it in a json file
    orcid_api.apiCall(last_name, first_name, affiliation, id)

    #load the data from the json file
    works_data = orcid_api.loadData()

    #returns a dictionary of contributor names and their counts in the works data
    contributor = parser.getContributors(works_data)

    print("\nContributors and their counts:")
    #printing all the contributor's name with their count number in order.
    for (first_name, last_name), author in contributor.items():
        if author.middle_name:
            print(f"{author.first_name} {author.middle_name} {author.last_name}: {author.count} contributions")
        else:
            print(f"{author.first_name} {author.last_name}: {author.count} contributions")

    # Call the new relationship mapping function
    analyze_relationships(works_data, contributor)
