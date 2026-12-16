import math
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

# Maximum width and height allowed for an image.
MAX_SIZE = 200

# Amount of Gaussian blur applied to reduce image noise.
BLUR_RADIUS = 1

# Minimum fraction of the total pixels required for a region
# to be considered a sufficiently large region.
MIN_REGION_FRACTION = 0.01


def load_image(path):
    # Open the image and convert it to RGB format.
    img = Image.open(path).convert("RGB")

    # Resize the image if either dimension exceeds MAX_SIZE.
    # This reduces the amount of work required during segmentation.
    img.thumbnail((MAX_SIZE, MAX_SIZE))

    # Apply a small Gaussian blur to reduce noise.
    return img.filter(ImageFilter.GaussianBlur(BLUR_RADIUS))


def color_distance(p, q):
    # Calculate the Euclidean distance between two RGB colors.
    # A smaller distance means the colors are more similar.
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(p, q)))


def build_edges(img):
    # Get the image dimensions and pixel data.
    w, h = img.size
    px = img.load()
    edges = []

    # Visit every pixel and assign it a unique node number.
    for r in range(h):
        for c in range(w):
            node = r * w + c

            # Connect the current pixel to its right neighbor.
            # The color distance becomes the edge weight.
            if c + 1 < w:
                edges.append((
                    color_distance(px[c, r], px[c + 1, r]),
                    node,
                    node + 1
                ))

            # Connect the current pixel to its bottom neighbor.
            # Only right and bottom connections are needed because
            # the graph connections are treated as undirected.
            if r + 1 < h:
                edges.append((
                    color_distance(px[c, r], px[c, r + 1]),
                    node,
                    node + w
                ))

    return edges


class UnionFind:

    def __init__(self, n):
        # Initially, every pixel belongs to its own region.
        # Each node is its own parent and has a region size of 1.
        self.parent = list(range(n))
        self.size = [1] * n

    def find(self, x):
        # Find the root representing the region containing x.
        # Path compression makes future lookups more efficient.
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        # Find the roots of the two regions.
        ra, rb = self.find(a), self.find(b)

        # If both pixels already belong to the same region,
        # there is nothing to merge.
        if ra == rb:
            return False

        # Union by size: attach the smaller region to the larger one.
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra

        # Update the parent and size information after merging.
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]

        return True


def segment(img, k, min_fraction=MIN_REGION_FRACTION):
    # Get the image dimensions and calculate the total pixel count.
    w, h = img.size
    n = w * h

    # Calculate the minimum number of pixels required for a region.
    min_size = max(2, int(n * min_fraction))

    # Build the weighted graph and sort edges from smallest
    # color difference to largest. This is the key ordering
    # used by Kruskal's algorithm.
    edges = build_edges(img)
    edges.sort(key=lambda edge: edge[0])

    # Create a Union-Find structure to track connected regions.
    uf = UnionFind(n)

    # Track the number of regions that meet the minimum size.
    big = 0

    # Process edges in ascending order of their weights.
    for _, a, b in edges:
        # Find which regions the two connected pixels belong to.
        ra = uf.find(a)
        rb = uf.find(b)

        # Skip the edge if both pixels are already in the same region.
        if ra == rb:
            continue

        # Get the sizes of the two regions.
        sa = uf.size[ra]
        sb = uf.size[rb]

        # Check whether either region is smaller than the minimum size.
        if sa < min_size or sb < min_size:
            small = True
        else:
            small = False

        # If both regions are large enough and the current number
        # of large regions is at or below the requested target,
        # skip this merge.
        if not small and big <= k:
            continue

        # Merge the regions using Union-Find.
        if uf.union(ra, rb):
            # Update the count of regions that meet the minimum size.
            # This accounts for whether the two original regions
            # and their newly combined region meet the size threshold.
            big += (
                    (sa + sb >= min_size)
                    - (sa >= min_size)
                    - (sb >= min_size)
            )

    return uf


def render(img, uf):
    # Get the image dimensions and pixel data.
    w, h = img.size
    px = img.load()

    # Store the total RGB values and pixel count for each region.
    sums = {}
    counts = {}

    # Visit every pixel and group its color values by region.
    for r in range(h):
        for c in range(w):
            node = r * w + c
            root = uf.find(node)

            # Initialize storage for a region when first encountered.
            if root not in sums:
                sums[root] = [0, 0, 0]
                counts[root] = 0

            color = px[c, r]

            # Add the pixel's RGB values to its region's totals.
            for i in range(3):
                sums[root][i] += color[i]

            counts[root] += 1

    # Calculate the average RGB color for every region.
    averages = {}

    for root in sums:
        averages[root] = tuple(
            round(value / counts[root])
            for value in sums[root]
        )

    # Create a new image where every pixel receives the
    # average color of the region it belongs to.
    output = Image.new("RGB", (w, h))
    out_px = output.load()

    for r in range(h):
        for c in range(w):
            node = r * w + c
            root = uf.find(node)
            out_px[c, r] = averages[root]

    # Return the segmented image and the number of regions.
    return output, len(sums)


def make_demo_image(path):
    # Use a fixed random seed so the demonstration image
    # is generated consistently each time.
    random.seed(1)

    # Create a 120 by 120 image.
    img = Image.new("RGB", (120, 120))
    draw = ImageDraw.Draw(img)

    # Draw four colored sections to create distinct regions.
    draw.rectangle((0, 0, 59, 59), fill=(220, 70, 60))
    draw.rectangle((60, 0, 119, 59), fill=(60, 170, 80))
    draw.rectangle((0, 60, 59, 119), fill=(60, 90, 210))
    draw.rectangle((60, 60, 119, 119), fill=(230, 190, 60))

    # Add a white circle in the center of the image.
    draw.ellipse((40, 40, 80, 80), fill=(245, 245, 245))

    px = img.load()

    # Add random noise by changing the colors of 500 pixels.
    for _ in range(500):
        x = random.randrange(120)
        y = random.randrange(120)
        px[x, y] = (
            random.randrange(256),
            random.randrange(256),
            random.randrange(256)
        )

    # Save the generated demonstration image.
    img.save(path)


def main():
    # If an image path is provided through the command line,
    # use that image as the input.
    if len(sys.argv) >= 2:
        in_path = sys.argv[1]

        # Read the requested region count K.
        # If no K is provided, use the default value of 6.
        try:
            k = int(sys.argv[2]) if len(sys.argv) >= 3 else 6
        except ValueError:
            print("Error: K must be a positive integer.")
            return

        # Read the output filename if provided.
        # Otherwise, use the default filename.
        out_path = sys.argv[3] if len(sys.argv) >= 4 else "segmented.png"

    else:
        # If no input image is provided, generate a sample image.
        in_path, k, out_path = "demo_input.png", 5, "demo_output.png"
        make_demo_image(in_path)

    # Make sure the requested region count is positive.
    if k < 1:
        print("Error: K must be a positive integer.")
        return

    # Load the image, perform segmentation, and render the result.
    img = load_image(in_path)
    uf = segment(img, k)
    out, count = render(img, uf)

    # Save the final segmented image.
    out.save(out_path)

    # Display information about the image and segmentation result.
    print(f"Image size: {img.size[0]}x{img.size[1]} "
          f"({img.size[0] * img.size[1]} pixels)")
    print(f"Requested K = {k}, final regions = {count}")
    print(f"Saved {out_path}")


# Run main() only when this file is executed directly.
if __name__ == "__main__":
    main()
