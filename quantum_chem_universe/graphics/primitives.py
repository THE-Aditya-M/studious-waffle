class Point3D:
    def __init__(self, x, y, z, psi=0.0, phase_sign=1):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)
        self.psi = float(psi)
        self.phase_sign = int(phase_sign) # 1 for positive, -1 for negative phase

class PointCloud:
    def __init__(self, raw_points, nuclei_positions=None):
        """PointCloud contains list of Point3D and locations of atomic nuclei."""
        self.points = [Point3D(p[0], p[1], p[2], p[3], p[4]) for p in raw_points]
        self.nuclei = nuclei_positions if nuclei_positions else [] # list of (x, y, z, name)
