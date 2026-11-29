import networkx as nx

from src.retrieval import retrieve_subgraph

def test_two_hop_retrieval():
    graph = nx.MultiGraph()

    graph.add_edge(
        "アリス", "王国騎士団", relation="所属"
    )
    graph.add_edge(
        "王国騎士団", "王都", relation="拠点"
    )
    graph.add_edge(
        "王都", "北の森", relation="隣接"
    )

    result = retrieve_subgraph(
        graph,
        start_node="アリス",
        max_hops=2,
    )

    assert "アリス" in result
    assert "王国騎士団" in result
    assert "王都" in result

    assert "北の森" not in result

    assert result.has_edge("王国騎士団", "王都")

def test_reverse_direction():
    graph = nx.MultiGraph()
    graph.add_edge("ボブ", "アリス", relation="父親")

    result = retrieve_subgraph(
        graph,
        start_node="アリス",
        max_hops=1,
    )

    assert "ボブ" in result
    assert result.has_edge("ボブ", "アリス")
