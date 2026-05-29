import math
from gravity_universe.config.constants import G

class Vertex3D:
    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

class WireframeMesh:
    def __init__(self, vertices_list, edges_list, color="white", tag=""):
        self.vertices = []
        for v in vertices_list:
            if isinstance(v, Vertex3D):
                self.vertices.append(v)
            else:
                self.vertices.append(Vertex3D(v[0], v[1], v[2]))
        self.edges = edges_list
        self.color = color
        self.tag = tag


def generate_cube_mesh(size=40, color="white", tag=""):
    """Generates a wireframe cube mesh centered at (0, 0, 0)."""
    s = size / 2.0
    vertices = [
        [-s, -s, -s],  # 0
        [ s, -s, -s],  # 1
        [ s,  s, -s],  # 2
        [-s,  s, -s],  # 3
        [-s, -s,  s],  # 4
        [ s, -s,  s],  # 5
        [ s,  s,  s],  # 6
        [-s,  s,  s]   # 7
    ]
    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),  # back face
        (4, 5), (5, 6), (6, 7), (7, 4),  # front face
        (0, 4), (1, 5), (2, 6), (3, 7)   # connecting edges
    ]
    return WireframeMesh(vertices, edges, color, tag)


def generate_octahedron_mesh(size=40, color="white", tag=""):
    """Generates a wireframe octahedron centered at (0, 0, 0)."""
    s = size / 2.0
    vertices = [
        [0.0, -s, 0.0],  # 0: bottom
        [0.0,  s, 0.0],  # 1: top
        [-s, 0.0, -s],  # 2
        [ s, 0.0, -s],  # 3
        [ s, 0.0,  s],  # 4
        [-s, 0.0,  s]   # 5
    ]
    edges = [
        (0, 2), (0, 3), (0, 4), (0, 5),  # bottom to mid
        (1, 2), (1, 3), (1, 4), (1, 5),  # top to mid
        (2, 3), (3, 4), (4, 5), (5, 2)   # mid ring
    ]
    return WireframeMesh(vertices, edges, color, tag)


def generate_spacetime_grid_mesh(bodies, subdivisions=12, spacing=60.0):
    """Generates a dynamic 3D sheet warped downward by the gravitational potential of active bodies (General Relativity simulation)."""
    vertices = []
    edges = []
    
    half_size = (subdivisions * spacing) / 2.0
    stride = subdivisions + 1
    
    # Calculate warp at each vertex
    for i in range(stride):
        x = -half_size + i * spacing
        for j in range(stride):
            z = -half_size + j * spacing
            
            # Gravitational potential at (x, z)
            warp_y = 0.0
            for b in bodies:
                dx = x - b.pos.x
                dz = z - b.pos.z
                # Calculate X-Z horizontal distance
                dist_sq = dx**2 + dz**2
                denom = math.sqrt(dist_sq + 600.0) # Softening factor to prevent infinite singularity spike
                if denom > 0:
                    # Y potential deflection
                    warp_y -= (G * b.mass) / denom * 0.12
            
            # Clamp potential depth to keep rendering aesthetic
            warp_y = max(-150.0, warp_y)
            vertices.append(Vertex3D(x, warp_y, z))
            
    # Connect edges
    for i in range(stride):
        for j in range(stride):
            idx = i * stride + j
            if i < subdivisions:
                edges.append((idx, (i + 1) * stride + j))
            if j < subdivisions:
                edges.append((idx, i * stride + j + 1))
                
    return WireframeMesh(vertices, edges, color="#1e1e38", tag="spacetime_grid")
