import math

class Camera3D:
    def __init__(self, width, height, fov=600):
        self.width = width
        self.height = height
        self.fov = fov
        
        # Panning and Zooming controllers
        self.x_offset = 0.0
        self.y_offset = 0.0
        self.zoom = 1.0

    def transform_and_project(self, x, y, z, rx, ry, rz):
        fov_val = self.fov * self.zoom

        # 3D Euler Rotations (Pitch, Yaw, Roll)
        cx, sx = math.cos(rx), math.sin(rx)
        cy, sy = math.cos(ry), math.sin(ry)
        cz, sz = math.cos(rz), math.sin(rz)

        # 1. Rotate around Y (Yaw)
        x1 = x * cy - z * sy
        z1 = x * sy + z * cy

        # 2. Rotate around X (Pitch)
        y2 = y * cx - z1 * sx
        z2 = y * sx + z1 * cx

        # 3. Rotate around Z (Roll)
        x3 = x1 * cz - y2 * sz
        y3 = x1 * sz + y2 * cz

        # Translate using camera pan offsets
        x3 += self.x_offset
        y3 += self.y_offset

        # Perspective depth scaling
        # Shift orbital cloud along depth axis to fit within FOV
        render_z = z2 + self.fov

        if render_z > 5.0:
            # Scale coordinates up by 16.0 so orbitals are large and detailed on screen
            scale = (self.fov * self.zoom * 16.0) / render_z
            screen_x = (x3 * scale) + (self.width / 2)
            screen_y = (y3 * scale) + (self.height / 2)
            return (screen_x, screen_y), render_z
        return None, None
