import heapq
from collections import defaultdict, OrderedDict
from database import get_db_connection

class LRUCache:
    def __init__(self, capacity: int = 50):
        self.cache = OrderedDict()
        self.capacity = capacity

    def get(self, key):
        if key not in self.cache:
            return None
        self.cache.move_to_end(key)
        return self.cache[key]

    def put(self, key, value):
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)

class RoutingEngine:
    def __init__(self):
        self.graph = defaultdict(list)
        self.locations = {}
        self.route_cache = LRUCache(capacity=100)
        self.refresh_graph()

    def refresh_graph(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        self.graph.clear()
        for row in cursor.execute("SELECT location_id, area_name FROM Locations"):
            self.locations[row['location_id']] = row['area_name']
        for row in cursor.execute("SELECT source_id, destination_id, (distance_km * traffic_multiplier) as weight FROM Routes"):
            self.graph[row['source_id']].append((row['destination_id'], round(row['weight'], 2)))
        conn.close()

    def get_shortest_path(self, start: int, end: int):
        cached = self.route_cache.get((start, end))
        if cached:
            return cached

        min_heap = [(0, start, [start])]
        visited = set()

        while min_heap:
            dist, curr, path = heapq.heappop(min_heap)
            if curr == end:
                result = (round(dist, 2), [self.locations[n] for n in path])
                self.route_cache.put((start, end), result)
                return result
            if curr in visited:
                continue
            visited.add(curr)
            for neighbor, weight in self.graph[curr]:
                if neighbor not in visited:
                    heapq.heappush(min_heap, (dist + weight, neighbor, path + [neighbor]))
        return float('inf'), []