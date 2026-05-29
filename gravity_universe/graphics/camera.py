import math

class Camera3D:
    def __init__(self, width, height, fov=600):
        self.width = width
        self.height = height
        self.fov = fov
        
        # Interactive camera offsets
        self.x_offset = 0.0
        self.y_offset = 0.0
        self.zoom = 1.0

    def transform_and_project(self, x, y, z, rx, ry, rz):
        # Incorporate zoom
        fov_val = self.fov * self.zoom

        # Camera rotations
        cx, sx = math.cos(rx), math.sin(rx)
        cy, sy = math.cos(ry), math.sin(ry)
        cz, sz = math.cos(rz), math.sin(rz)

        # 1. Yaw (Y-axis rotation)
        x1 = x * cy - z * sy
        z1 = x * sy + z * cy

        # 2. Pitch (X-axis rotation)
        y2 = y * cx - z1 * sx
        z2 = y * sx + z1 * cx

        # 3. Roll (Z-axis rotation)
        x3 = x1 * cz - y2 * sz
        y3 = x1 * sz + y2 * cz

        # Translate with manual offset
        x3 += self.x_offset
        y3 += self.y_offset

        render_z = z2 + fov_val

        # Depth safety check
        if render_z > 15:
            scale = fov_val / render_z
            screen_x = (x3 * scale) + (self.width / 2)
            screen_y = (y3 * scale) + (self.height / 2)
            return (screen_x, screen_y), render_z
        return None, None
