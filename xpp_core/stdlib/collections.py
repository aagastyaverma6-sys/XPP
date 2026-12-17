"""
collections - Advanced Data Structures & Container Datatypes for X++ v0.5.0
"""

import collections as _col
import heapq as _heapq
from . import XModule


def Counter(iterable=None):
    return _col.Counter(iterable or [])


def deque(iterable=None, maxlen=None):
    return _col.deque(iterable or [], maxlen=maxlen)


def OrderedDict(d=None):
    return _col.OrderedDict(d or {})


def defaultdict(default_factory):
    return _col.defaultdict(default_factory)


def namedtuple(typename, field_names):
    return _col.namedtuple(typename, field_names)


def ChainMap(*maps):
    return _col.ChainMap(*maps)


class LRUCache:
    """O(1) Least Recently Used Cache."""
    def __init__(self, capacity=128):
        self.capacity = max(1, int(capacity))
        self._cache = _col.OrderedDict()

    def get(self, key, default=None):
        if key not in self._cache:
            return default
        self._cache.move_to_end(key)
        return self._cache[key]

    def put(self, key, value):
        if key in self._cache:
            self._cache.move_to_end(key)
        self._cache[key] = value
        if len(self._cache) > self.capacity:
            self._cache.popitem(last=False)

    def has(self, key):
        return key in self._cache

    def size(self):
        return len(self._cache)

    def clear(self):
        self._cache.clear()


class PriorityQueue:
    """Min-heap priority queue."""
    def __init__(self):
        self._heap = []
        self._idx = 0

    def push(self, item, priority=0):
        _heapq.heappush(self._heap, (priority, self._idx, item))
        self._idx += 1

    def pop(self):
        if not self._heap:
            raise IndexError("pop from empty PriorityQueue")
        return _heapq.heappop(self._heap)[2]

    def peek(self):
        return self._heap[0][2] if self._heap else None

    def empty(self):
        return len(self._heap) == 0

    def __len__(self):
        return len(self._heap)


class Trie:
    """Prefix tree for fast autocomplete and dictionary lookup."""
    def __init__(self):
        self._root = {}

    def insert(self, word):
        node = self._root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True

    def search(self, word):
        node = self._root
        for ch in word:
            if ch not in node:
                return False
            node = node[ch]
        return "$" in node

    def starts_with(self, prefix):
        node = self._root
        for ch in prefix:
            if ch not in node:
                return []
            node = node[ch]
        results = []
        def _dfs(cur, path):
            if "$" in cur:
                results.append(prefix + path)
            for k, nxt in cur.items():
                if k != "$":
                    _dfs(nxt, path + k)
        _dfs(node, "")
        return results


class Graph:
    """Adjacency-list graph with BFS, DFS, and shortest path."""
    def __init__(self, directed=False):
        self.directed = directed
        self.adj = _col.defaultdict(list)

    def add_edge(self, u, v, weight=1):
        self.adj[u].append((v, weight))
        if not self.directed:
            self.adj[v].append((u, weight))

    def bfs(self, start):
        visited, q, order = {start}, _col.deque([start]), []
        while q:
            u = q.popleft()
            order.append(u)
            for v, _ in self.adj[u]:
                if v not in visited:
                    visited.add(v)
                    q.append(v)
        return order

    def dfs(self, start):
        visited, order = set(), []
        def _visit(u):
            visited.add(u)
            order.append(u)
            for v, _ in self.adj[u]:
                if v not in visited:
                    _visit(v)
        _visit(start)
        return order

    def shortest_path(self, start, goal):
        dist = {start: 0}
        prev = {}
        pq = [(0, start)]
        while pq:
            d, u = _heapq.heappop(pq)
            if u == goal:
                path = []
                while u in prev:
                    path.append(u)
                    u = prev[u]
                path.append(start)
                return list(reversed(path))
            if d > dist.get(u, float("inf")):
                continue
            for v, w in self.adj[u]:
                nd = d + w
                if nd < dist.get(v, float("inf")):
                    dist[v] = nd
                    prev[v] = u
                    _heapq.heappush(pq, (nd, v))
        return None


def group_by(items, key_fn):
    out = _col.defaultdict(list)
    for item in items:
        out[key_fn(item)].append(item)
    return dict(out)


def frequency(items):
    return dict(_col.Counter(items))


EXPORT = XModule(
    "collections",
    Counter=Counter, deque=deque, OrderedDict=OrderedDict, defaultdict=defaultdict,
    namedtuple=namedtuple, ChainMap=ChainMap, LRUCache=LRUCache,
    PriorityQueue=PriorityQueue, Trie=Trie, Graph=Graph,
    group_by=group_by, frequency=frequency,
)
