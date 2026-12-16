Development Blog: Image Segmentation Using Kruskal's Algorithm and Union-Find

1. Project Planning and Setup

I started this project with the goal of implementing image segmentation using Kruskal's algorithm and the Union-Find data structure. I wanted to apply graph algorithms to a practical problem rather than just using them for traditional graph examples.

The main idea was to represent an image as a graph where each pixel is a vertex and connections between neighboring pixels are weighted based on their RGB color differences.

I decided to use Python because it provides useful libraries for image processing and makes it easier to focus on implementing the algorithms.

I used the Pillow library to load, resize, blur, and generate images. I also organized the project into separate functions so that each part of the algorithm would be easier to understand and test.

I initialized a Git repository before rebuilding the project in a clean folder. This allowed me to track the different implementation stages through separate commits.

2. Building the Image Graph

The first major step was converting the image into a graph.

I treated every pixel as a node and assigned it an ID using its row and column positions:

node = row * image_width + column

I then connected each pixel to its right and bottom neighbors. Each connection received a weight calculated using Euclidean RGB color distance.

I chose to use only horizontal and vertical connections instead of diagonal connections. This kept the graph simpler while still allowing neighboring pixels to be connected throughout the image.

One thing I had to consider was the number of edges being created. Since every pixel can have up to two connections when building the graph this way, the total number of edges is approximately twice the number of pixels.

After implementing graph construction, I checked the Python syntax and committed this stage to Git.

3. Implementing Union-Find

Next, I implemented the Union-Find data structure.

This was important because Kruskal's algorithm needs an efficient way to determine whether two pixels already belong to the same connected region.

I implemented three main operations:

Initialization: Creates a separate component for every pixel.

Find: Determines which component a pixel belongs to.

Union: Combines two different components.

I also included path compression and union by size to improve efficiency.

Path compression reduces the time needed for future searches by making nodes point closer to their component representative. Union by size keeps the structure more balanced by attaching smaller components to larger ones.

After implementing and checking the class, I committed it as a separate Git stage.

4. Implementing Kruskal's Algorithm

Once graph construction and Union-Find were complete, I implemented the main segmentation algorithm.

The program first sorts all graph edges by their color difference, starting with the smallest weights.

It then processes the edges one at a time. If two pixels belong to different components, the algorithm considers merging those components. If they already belong to the same component, the edge is skipped.

I also needed a way to handle the requested number of regions, K. Instead of treating every small component as a full region, I added logic to track components that reach a minimum size.

The minimum region size is based on approximately 1% of the total number of pixels. This allows smaller components to continue merging into neighboring regions instead of leaving too many tiny segments.

This part required some additional attention because the algorithm needed to track the number of large regions while still allowing smaller regions to merge.

5. Rendering the Segmented Image

After implementing segmentation, I needed a way to display the results.

I created a rendering function that calculates the average RGB color of every connected component.

The program goes through the pixels, groups their color values by component, and calculates an average color for each region. It then creates a new image where every pixel is replaced with the average color of its region.

This produces a simplified version of the original image where each segment appears as a solid color.

6. Testing and Debugging

After connecting the main functions, I created a demonstration image to test the program without needing to provide an external image every time.

The first test revealed an issue with the segmentation logic. When I requested five regions, the program produced 244 regions instead.

I investigated the condition used to determine whether a component was considered small. The original condition required both components being merged to be smaller than the minimum region size.

I realized that this was too restrictive. A small component should also be allowed to merge with a larger component.

I changed the condition from using and to using or. After making this correction, the program produced the expected five regions for the demonstration image.

I then tested several different K values to check whether the algorithm behaved correctly.

Requested K:
1, 3, 5, 8

Final Regions:
1, 3, 5, 8

I also tested invalid inputs to make sure the program handled them correctly.

The program rejected:

K = 0

Negative K values

Non-numeric values such as hello

Instead of continuing with invalid input, the program displayed an error message explaining that K must be a positive integer.

These tests helped confirm that the program was working as expected for the demonstration image and the tested inputs.

7. Documentation and Final Improvements

After completing the main implementation and testing, I worked on documenting the project.

I created a reference document explaining the graph representation, Kruskal's algorithm, Union-Find, time and space complexity, important settings, and limitations.

I also maintained this development blog to explain the decisions I made and the challenges I encountered during implementation.

Throughout the project, I used Git to keep track of the different stages, including graph construction, Union-Find, segmentation, rendering, testing-related fixes, and documentation.

8. Final Reflection

This project helped me better understand how graph algorithms can be applied to problems outside of traditional graph examples.

One of the most important parts was understanding how to represent an image as a graph and how Union-Find can efficiently track connected regions.

The biggest challenge was getting the region-merging logic to behave correctly. The first test showed that the algorithm was producing far more regions than requested, which helped me identify and correct the condition for merging smaller components.

Overall, I gained more experience with Kruskal's algorithm, Union-Find, Python image processing, debugging, testing, and Git version control. I also learned the importance of testing an implementation with different inputs rather than relying on only one successful example.


Github link for Commit History: https://github.com/LucasXiong-Xiong/Image-Segmentation-Project
