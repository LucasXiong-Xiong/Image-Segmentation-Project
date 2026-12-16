Image Segmentation Using Kruskal's Algorithm and Union-Find

1. Project Overview

This project implements image segmentation using Kruskal's Minimum Spanning Tree (MST) algorithm and the Union-Find data structure.

Image segmentation divides an image into smaller regions based on similarities between neighboring pixels. In this implementation, pixels with similar RGB color values are more likely to be grouped together.

The program represents an image as a weighted graph. Each pixel is a vertex, and connections between neighboring pixels are edges. Kruskal's algorithm processes these edges to combine pixels into regions based on color similarity.

The final image displays each region using its average RGB color.

2. Requirements

The program requires:

Python 3

Pillow library for image processing

Install Pillow using:

python3 -m pip install pillow

3. How to Run the Program

Run the program using its built-in demonstration image:

python3 segment.py

This generates a demonstration image and segments it using the default settings.

To process an existing image, use:

python3 segment.py photo.jpg 6 output.png

The arguments are:

photo.jpg: Input image.

6: Requested number of large regions (K).

output.png: Name of the generated image.

The program also accepts an input image without specifying K or an output filename:

python3 segment.py photo.jpg

In that case, it uses a default K value of 6 and saves the result as segmented.png.

K must be a positive integer. Invalid values, including zero, negative numbers, and non-numeric inputs, are rejected with an error message.

4. How the Algorithm Works

Image Preprocessing

Before constructing the graph, the program prepares the image for segmentation.

The program:

Converts the image into RGB format.

Resizes the image so neither dimension exceeds 200 pixels while preserving its aspect ratio.

Applies a small Gaussian blur to reduce minor pixel variations.

These steps help reduce processing time and minimize unnecessary differences between neighboring pixels.

Step 1: Graph Construction

The image is converted into a weighted graph.

Every pixel becomes a vertex (node).

Each pixel is connected to its immediate right and bottom neighbors.

Each connection receives a weight based on the color difference between the two pixels.

The node ID is calculated using:

node = row × image width + column

The edge weight is calculated using Euclidean RGB color distance:

[
d(p,q)=\sqrt{(R_1-R_2)^2+(G_1-G_2)^2+(B_1-B_2)^2}
]

Smaller weights indicate that two neighboring pixels have more similar colors.

Step 2: Sorting Edges

Kruskal's algorithm sorts all edges in ascending order by weight.

This allows the algorithm to consider connections between the most similar neighboring pixels first.

Step 3: Union-Find and Kruskal's Algorithm

The Union-Find data structure tracks which pixels belong to the same connected region.

It uses two important optimizations:

Path compression: Makes future searches faster by connecting nodes directly to their component representative.

Union by size: Combines smaller components into larger components to keep the data structure efficient.

Kruskal's algorithm processes the sorted edges. If two endpoints belong to different components, their components may be merged. If they already belong to the same component, the edge is skipped.

The implementation also tracks the number of large regions and uses K as a target. Smaller regions are allowed to merge with neighboring regions even when the target number of large regions has been reached. This helps prevent many tiny regions from remaining in the final image.

Step 4: Rendering the Segmented Image

After segmentation, the program calculates the average RGB color of each region.

Every pixel in a region is then replaced with that region's average color.

This produces a simplified image where each segment appears as a solid color.

5. Important Settings

The implementation includes several settings that affect the result:

K: Controls the requested number of large regions.

MAX_SIZE = 200: Limits the maximum image dimension used during processing.

BLUR_RADIUS = 1: Applies a small Gaussian blur to reduce minor pixel variations.

MIN_REGION_FRACTION = 0.01: Sets the minimum region size to approximately 1% of the total number of pixels.

K is an approximate target rather than a guaranteed number of final regions. The final result may depend on the image and its color distribution.

6. Time and Space Complexity

Let N represent the total number of pixels and E represent the total number of graph edges.

For an image with width W and height H, the number of edges is:

[
E=H(W-1)+W(H-1)
]

This is approximately 2N for a large image.

The main operations have the following complexity:

Operation

Time Complexity

Graph construction

O(N)

Edge sorting

O(E log E)

Union-Find operations

O(E α(N)) amortized

Rendering

O(N)

The overall time complexity is dominated by edge sorting:

[
O(E\log E)
]

Since E is approximately 2N, this can also be expressed as:

[
O(N\log N)
]

The space complexity is O(N). The graph contains approximately 2N edges, the Union-Find structure stores information for N pixels, and the rendering process uses additional storage proportional to the number of pixels. Therefore, the total memory requirement grows linearly with the image size.

7. Limitations

This implementation has several limitations:

It uses RGB color distance, so it does not understand objects or image meaning.

It only connects pixels horizontally and vertically, not diagonally.

Similar colors can be grouped together even when they belong to different objects.

The requested K value is an approximate target rather than a guarantee for every possible image.

The maximum image dimension limits the amount of detail preserved during processing.

The program uses average region colors, which removes some of the original image's visual detail.

8. Conclusion

This project demonstrates how graph algorithms and data structures can be applied to image processing.

By representing pixels as graph vertices and color differences as weighted edges, Kruskal's algorithm can group similar neighboring pixels into connected regions. Union-Find makes these operations efficient through path compression and union by size.

The result is a simplified image that demonstrates the practical use of minimum spanning tree algorithms and disjoint-set data structures.


