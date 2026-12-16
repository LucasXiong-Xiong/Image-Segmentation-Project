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

def make_demo_image(path):
    random.seed(1)

    img = Image.new("RGB", (120, 120))
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, 59, 59), fill=(220, 70, 60))
    draw.rectangle((60, 0, 119, 59), fill=(60, 170, 80))
    draw.rectangle((0, 60, 59, 119), fill=(60, 90, 210))
    draw.rectangle((60, 60, 119, 119), fill=(230, 190, 60))

    draw.ellipse((40, 40, 80, 80), fill=(245, 245, 245))

    px = img.load()

    for _ in range(500):
        x = random.randrange(120)
        y = random.randrange(120)
        px[x, y] = (
            random.randrange(256),
            random.randrange(256),
            random.randrange(256)
        )

    img.save(path)


def main():
    if len(sys.argv) >= 2:
        in_path = sys.argv[1]

        try:
            k = int(sys.argv[2]) if len(sys.argv) >= 3 else 6
        except ValueError:
            print("Error: K must be a positive integer.")
            return

        out_path = sys.argv[3] if len(sys.argv) >= 4 else "segmented.png"

    else:
        in_path, k, out_path = "demo_input.png", 5, "demo_output.png"
        make_demo_image(in_path)

    if k < 1:
        print("Error: K must be a positive integer.")
        return

    img = load_image(in_path)
    uf = segment(img, k)
    out, count = render(img, uf)

    out.save(out_path)

    print(f"Image size: {img.size[0]}x{img.size[1]} "
          f"({img.size[0] * img.size[1]} pixels)")
    print(f"Requested K = {k}, final regions = {count}")
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()

