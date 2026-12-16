import math
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

MAX_SIZE = 200
BLUR_RADIUS = 1
MIN_REGION_FRACTION = 0.01


def load_image(path):
    img = Image.open(path).convert("RGB")
    img.thumbnail((MAX_SIZE, MAX_SIZE))
    return img.filter(ImageFilter.GaussianBlur(BLUR_RADIUS))


def color_distance(p, q):
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(p, q)))


def build_edges(img):
    w, h = img.size
    px = img.load()
    edges = []

    for r in range(h):
        for c in range(w):
            node = r * w + c

            if c + 1 < w:
                edges.append((
                    color_distance(px[c, r], px[c + 1, r]),
                    node,
                    node + 1
                ))

            if r + 1 < h:
                edges.append((
                    color_distance(px[c, r], px[c, r + 1]),
                    node,
                    node + w
                ))

    return edges

class UnionFind:

    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)

        if ra == rb:
            return False

        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra

        self.parent[rb] = ra
        self.size[ra] += self.size[rb]

        return True


def segment(img, k, min_fraction=MIN_REGION_FRACTION):
    w, h = img.size
    n = w * h

    min_size = max(2, int(n * min_fraction))

    edges = build_edges(img)
    edges.sort(key=lambda edge: edge[0])

    uf = UnionFind(n)

    big = 0

    for _, a, b in edges:
        ra = uf.find(a)
        rb = uf.find(b)

        if ra == rb:
            continue

        sa = uf.size[ra]
        sb = uf.size[rb]

        if sa < min_size and sb < min_size:
            small = True
        else:
            small = False

        if not small and big <= k:
            continue

        if uf.union(ra, rb):
            big += (
                    (sa + sb >= min_size)
                    - (sa >= min_size)
                    - (sb >= min_size)
            )

    return uf


def render(img, uf):
    w, h = img.size
    px = img.load()

    sums = {}
    counts = {}

    for r in range(h):
        for c in range(w):
            node = r * w + c
            root = uf.find(node)

            if root not in sums:
                sums[root] = [0, 0, 0]
                counts[root] = 0

            color = px[c, r]

            for i in range(3):
                sums[root][i] += color[i]

            counts[root] += 1

    averages = {}

    for root in sums:
        averages[root] = tuple(
            round(value / counts[root])
            for value in sums[root]
        )

    output = Image.new("RGB", (w, h))
    out_px = output.load()

    for r in range(h):
        for c in range(w):
            node = r * w + c
            root = uf.find(node)
            out_px[c, r] = averages[root]

    return output, len(sums)

