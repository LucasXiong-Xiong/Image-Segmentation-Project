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
