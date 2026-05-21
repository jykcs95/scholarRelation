from graph import AuthorGraph
from utilities import orcid_api, parser
from collections import defaultdict

# Builds a custom graph using precalculated contribution counts.
def analyzeRelationships(contributor_registry):
    if not contributor_registry:
        print("\nNo contributors found to map.")
        return

    graph = AuthorGraph()
    
    # Register all author nodes first
    for key, author_obj in contributor_registry.items():
        graph.addAuthor(key, author_obj)
        
    # Extract keys to safely assign the root author
    all_keys = list(contributor_registry.keys())
    root_key = all_keys[0]  # The searched scholar/highest contributor
    root_author = graph.nodes[root_key]

    # Connect everyone to the root node using their precalculated counts
    for key in all_keys:
        if key != root_key:
            author_obj = contributor_registry[key]
            # Pass the count field directly from your Author object
            graph.addPrecalculatedCoauthorship(root_key, key, author_obj.count)

    print("\n" + "="*65)
    print(f"RELATIONAL DEPENDENCY MAP FOR: {root_author.first_name.upper()} {root_author.last_name.upper()}")
    print("="*65)

    # Run distance-tracking BFS
    author_analysis = graph.bfsWithDistances(root_key)
    
    # Group results by degree tier
    grouped_by_degree = defaultdict(list)
    for key, (distance, weight) in author_analysis.items():
        if key != root_key:  
            grouped_by_degree[distance].append((graph.nodes[key], weight))

    if not grouped_by_degree:
        print(" -> No co-author relationships could be linked from the data.")
        return

    # Print the structured network tiers
    for degree in sorted(grouped_by_degree.keys()):
        print(f"\n[Degree {degree} Collaborators] - ({len(grouped_by_degree[degree])} authors)")
        for author, papers in grouped_by_degree[degree]:
            middle = f" {author.middle_name} " if author.middle_name else " "
            paper_label = "paper" if papers == 1 else "papers"
            print(f"  • {author.first_name}{middle}{author.last_name} ({papers} co-authored {paper_label})")


if __name__ == "__main__":
    # Ask the user to search either by ORCID ID or by name and affiliation
    id = input("Enter ORCID ID (or press Enter to search by name and affiliation): ").strip()

    if id:
        first_name = ""
        last_name = ""
        affiliation = ""
    else:
        first_name = input("Enter first name: ").strip()
        last_name = input("Enter last name: ").strip()
        affiliation = input("Enter affiliation: ").strip()

    # Make the API call to get the data and store it in a json file
    orcid_api.apiCall(last_name, first_name, affiliation, id)

    # Load the data from the json file
    works_data = orcid_api.loadData()

    # Returns a dictionary of contributor names and their counts in the works data
    contributor = parser.getContributors(works_data)

    print("\nContributors and their counts:")
    # Printing all the contributor's name with their count number in order.
    for (first_name, last_name), author in contributor.items():
        if author.middle_name:
            print(f"{author.first_name} {author.middle_name} {author.last_name}: {author.count} contributions")
        else:
            print(f"{author.first_name} {author.last_name}: {author.count} contributions")

    # Call the new relationship mapping function
    analyzeRelationships(contributor)
