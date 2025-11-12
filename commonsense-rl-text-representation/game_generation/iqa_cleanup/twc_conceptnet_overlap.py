from iqa_cleanup_entities import load_json
from pathlib import Path
from iqa_cleanup_config import config
import networkx as nx
from tqdm import tqdm

KG_PATH = Path("../../../../kg.txt")

NEIGHBORS = load_json(Path(config.data_path) / "map.json")
FURNITURE = load_json(Path(config.data_path) / "furniture.json")
DOORS = load_json(Path(config.data_path) / "doors.json")
OBJECTS = load_json(Path(config.data_path) / "objects.json")
FOOD = load_json(Path(config.data_path) / "food.json")
KITCHENWARE = load_json(Path(config.data_path) / "kitchenware.json")
CLOTHING = load_json(Path(config.data_path) / "clothing.json")
MODIFIERS = load_json(Path(config.data_path) / "modifiers.json")
QUALIFIERS = load_json(Path(config.data_path) / "qualifiers.json")
ROOMS = list(NEIGHBORS.keys())

OBJECTS.update(FOOD)
OBJECTS.update(CLOTHING)
OBJECTS.update(KITCHENWARE)
TWC_ENTITIES = dict(OBJECTS)
TWC_ENTITIES.update(FURNITURE)


def escape(e):
    return "_".join(e.lower().strip().split())


def escape_entities(ents):
    return {escape(e) for e in ents}


def read_triples(path):
    print("Reading KG at ", path)
    entities = set()
    triples = []
    with open(path, 'r') as fp:
        for idx, line in enumerate(fp):
            e1, r, e2 = line.rstrip("\n").split("\t")
            triples.append((e1.lower().strip(), r.lower().strip(), e2.lower().strip()))
            entities.add(e1)
            entities.add(e2)
    return triples, entities


def ego_graph_seed_expansion(graph, seed, radius, undirected=True, max_degree=None):
    working_graph = graph
    if undirected:
        working_graph = graph.to_undirected()
    marked = set(seed)
    nodes = set(seed)

    for _ in range(radius):
        border = set()
        for node in marked:
            neighbors = {n for n in working_graph[node]}
            if max_degree is None or len(neighbors) <= max_degree:
                border |= neighbors
        nodes |= border
        marked = border

    return graph.subgraph(nodes)


def construct_graph(triples):
    graph = nx.DiGraph()
    graph.add_edges_from([(s, o) for s, r, o in triples])
    return graph.to_undirected()


def main():
    kg_triples, kg_entities = read_triples(KG_PATH)
    twc_ents = escape_entities(TWC_ENTITIES.keys())
    common_entities = twc_ents & kg_entities
    entities_overlap = len(common_entities) / len(twc_ents)
    print("Entity-level overlap:", entities_overlap)

    twc_pairs = {(escape(e), escape(l)) for e in TWC_ENTITIES for l in TWC_ENTITIES[e]["locations"]}
    kg_pairs = {(s, o) for (s, r, o) in kg_triples}

    common_pairs = twc_pairs & kg_pairs
    pair_overlap = len(common_pairs) / len(twc_pairs)
    print("1-hop overlap:", pair_overlap)

    print()

    print("Constructing NX graph")
    graph = construct_graph(kg_triples)
    for r in [2, 3]:
        count = 0
        for ent, loc in tqdm(twc_pairs):
            if ent in kg_entities and loc in kg_entities:
                subgraph = ego_graph_seed_expansion(graph, {ent}, radius=r, undirected=False)
                if loc in subgraph:
                    count += 1
        overlap = count / len(twc_pairs)
        print(f"{r}-hop overlap: {overlap}")


if __name__ == '__main__':
    main()
