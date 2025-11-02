from collections import deque, defaultdict
from typing import Dict, List, Tuple

class EdmondsKarp:
    def __init__(self):
        self.graph: Dict[str, Dict[str, int]] = defaultdict(dict)

    def add_edge(self, u: str, v: str, c: int) -> None:
        if c < 0:
            raise ValueError("Capacity must be non-negative")
        if v not in self.graph[u]:
            self.graph[u][v] = 0
        if u not in self.graph[v]:
            self.graph[v][u] = 0
        self.graph[u][v] += c

    def _bfs(self, s: str, t: str) -> Tuple[int, Dict[str, str]]:
        parent = {s: ""}
        q = deque([s])
        flow_to = {s: float("inf")}
        
        while q:
            u = q.popleft()
            for v, cap in self.graph[u].items():
                if cap > 0 and v not in parent:
                    parent[v] = u
                    flow_to[v] = min(flow_to[u], cap)
                    if v == t:
                        return int(flow_to[v]), parent
                    q.append(v)
        return 0, parent

    def max_flow(self, s: str, t: str) -> int:
        flow = 0
        while True:
            increment, parent = self._bfs(s, t)
            if increment == 0:
                break
            flow += increment
            v = t
            while v != s:
                u = parent[v]
                self.graph[u][v] -= increment
                self.graph[v][u] += increment
                v = u
        return flow


def build_and_solve():
    S, T = "Source", "Sink"
    terminals = ["Terminal 1", "Terminal 2"]
    warehouses = ["Warehouse 1", "Warehouse 2", "Warehouse 3", "Warehouse 4"]

    edges_tw: List[Tuple[str, str, int]] = [
        ("Terminal 1", "Warehouse 1", 25),
        ("Terminal 1", "Warehouse 2", 20),
        ("Terminal 1", "Warehouse 3", 15),
        ("Terminal 2", "Warehouse 3", 15),
        ("Terminal 2", "Warehouse 4", 30),
        ("Terminal 2", "Warehouse 2", 10),
    ]

    store_map: Dict[str, List[Tuple[str, int]]] = {
        "Warehouse 1": [("Store 1", 15), ("Store 2", 10), ("Store 3", 20)],
        "Warehouse 2": [("Store 4", 15), ("Store 5", 10), ("Store 6", 25)],
        "Warehouse 3": [("Store 7", 20), ("Store 8", 15), ("Store 9", 10)],
        "Warehouse 4": [("Store 10", 20), ("Store 11", 10), ("Store 12", 15), 
                        ("Store 13", 5), ("Store 14", 10)],
    }

    ek = EdmondsKarp()

    cap_T1 = sum(c for u, v, c in edges_tw if u == "Terminal 1")
    cap_T2 = sum(c for u, v, c in edges_tw if u == "Terminal 2")
    ek.add_edge(S, "Terminal 1", cap_T1)
    ek.add_edge(S, "Terminal 2", cap_T2)

    for u, v, c in edges_tw:
        ek.add_edge(u, v, c)

    for wh, stores in store_map.items():
        for store, cap in stores:
            ek.add_edge(wh, store, cap)
            ek.add_edge(store, T, cap)

    original = defaultdict(dict)
    for u in list(ek.graph.keys()):
        for v, cap in ek.graph[u].items():
            if cap > 0:
                original[u][v] = cap

    maxflow = ek.max_flow(S, T)

    def edge_flow(u: str, v: str) -> int:
        cap = original.get(u, {}).get(v, 0)
        res = ek.graph.get(u, {}).get(v, 0)
        return max(0, cap - res)

    tw_flow: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for u, v, _ in edges_tw:
        tw_flow[v][u] = edge_flow(u, v)

    ws_flow: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for wh, stores in store_map.items():
        for store, _ in stores:
            ws_flow[wh][store] = edge_flow(wh, store)

    terminals_to_stores: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for wh in warehouses:
        term_left = {t: tw_flow[wh].get(t, 0) for t in terminals}
        stores_here = store_map[wh]
        for store, _ in stores_here:
            need = ws_flow[wh][store]
            if need <= 0:
                continue
            for t in sorted(terminals):
                if need == 0:
                    break
                take = min(term_left.get(t, 0), need)
                if take > 0:
                    terminals_to_stores[t][store] += take
                    term_left[t] -= take
                    need -= take

    print("=" * 50)
    print(f"МАКСИМАЛЬНИЙ ПОТІК: {maxflow} одиниць")
    print("=" * 50)
    
    total_by_terminal = {t: sum(terminals_to_stores[t].values()) for t in terminals}
    print("\nДоставлено по терміналах:")
    for t in terminals:
        print(f"  {t}: {total_by_terminal[t]} одиниць")
    
    print("\n" + "=" * 50)
    print("ДЕТАЛІЗАЦІЯ ПОТОКІВ")
    print("=" * 50)
    print(f"{'Термінал':<15} {'Магазин':<12} {'Потік (од.)':<12}")
    print("-" * 50)
    
    for t in terminals:
        for wh, stores in store_map.items():
            for store, _ in stores:
                f = terminals_to_stores[t].get(store, 0)
                if f > 0:
                    print(f"{t:<15} {store:<12} {f:<12}")

    path = "distribution_flows.csv"
    with open(path, "w", encoding="utf-8") as file:
        file.write("Terminal,Store,Actual Flow (units)\n")
        for t in terminals:
            for wh, stores in store_map.items():
                for store, _ in stores:
                    amt = terminals_to_stores[t].get(store, 0)
                    file.write(f"{t},{store},{amt}\n")
    
    print("\n" + "=" * 50)
    print(f"CSV збережено: {path}")
    print("=" * 50)


if __name__ == "__main__":
    build_and_solve()