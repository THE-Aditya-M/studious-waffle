import math
import random
import hashlib
from gravity_universe.config.constants import G, TIME_STEP, FORECAST_STEPS, FORECAST_DT
from gravity_universe.core.vectors import Vector3D

class CelestialBody:
    _id_counter = 0

    def __init__(self, radius, density, pos: Vector3D, vel: Vector3D, name=None, color=None, is_probe=False):
        CelestialBody._id_counter += 1
        self.id = CelestialBody._id_counter
        self.name = name if name else f"Body #{self.id}"
        self.radius = float(radius)
        self.density = float(density)
        self.color = color if color else "#ffffff"
        self.is_probe = is_probe
        
        # Astrophysics: Mass derived via Volume of a Sphere * Density
        self.volume = (4.0 / 3.0) * math.pi * (self.radius ** 3)
        self.mass = self.volume * self.density
        
        self.pos = pos
        self.vel = vel
        self.trail = []

    def update_mass_from_volume(self):
        self.volume = (4.0 / 3.0) * math.pi * (self.radius ** 3)
        self.mass = self.volume * self.density


class NBodyEngine:
    def __init__(self):
        self.bodies = []
        self.selected_body = None
        self.follow_body = None
        
        # Scenario configurations
        self.current_scenario = "Sandbox"
        
        # Game Mode: Sandbox vs Orbital Challenge
        self.game_mode = "Sandbox"  # "Sandbox" or "Challenge"
        self.challenge_status = "READY TO LAUNCH"
        self.challenge_score = 0
        self.challenge_timer = 0
        self.target_radius = 230.0  # Target circular orbit radius
        
        # Initialize default system
        self.load_preset_scenario("Solar System")

    def load_preset_scenario(self, name):
        self.bodies = []
        self.selected_body = None
        self.follow_body = None
        self.current_scenario = name
        self.challenge_status = "READY TO LAUNCH"
        self.challenge_timer = 0
        self.challenge_score = 0
        
        if name == "Solar System":
            # Sun
            sun = CelestialBody(35, 95, Vector3D(0, 0, 0), Vector3D(0, 0, 0), "Sol-Primary", "#ffcc00")
            self.bodies.append(sun)
            
            # 4 Planets
            planets_data = [
                (8, 6, 140, "#4fc3f7", "Mercury-Core"),
                (12, 5.5, 220, "#a5d6a7", "Earth-Prime"),
                (10, 4.5, 310, "#ff8a65", "Ares-Crimson"),
                (16, 3.8, 420, "#fff59d", "Zeus-Gas")
            ]
            for r, d, dist, col, name in planets_data:
                # Keplerian speed v = sqrt(G*M/r)
                speed = math.sqrt((G * sun.mass) / dist)
                angle = random.uniform(0, 2*math.pi)
                inclination = random.uniform(-0.08, 0.08)
                
                pos = Vector3D(
                    dist * math.cos(angle),
                    dist * math.sin(angle) * math.sin(inclination),
                    dist * math.sin(angle) * math.cos(inclination)
                )
                vel = Vector3D(
                    -speed * math.sin(angle),
                    speed * math.cos(angle) * math.sin(inclination),
                    speed * math.cos(angle) * math.cos(inclination)
                )
                self.bodies.append(CelestialBody(r, d, pos, vel, name, col))
                
        elif name == "Binary Stars":
            # Two massive bodies orbiting their barycenter
            star_mass = 12000.0
            r = 28.0
            # Calculate density to match mass given radius 28
            volume = (4.0 / 3.0) * math.pi * (r ** 3)
            density = star_mass / volume
            
            dist = 160.0
            # Circular speed around barycenter: v = sqrt(G * M_partner / (4 * d_from_barycenter))
            # d_from_barycenter = dist/2 = 80
            # v = sqrt(G * star_mass / (2 * dist))
            speed = math.sqrt((G * star_mass) / (2.0 * dist))
            
            s1 = CelestialBody(r, density, Vector3D(-dist/2, 0, 0), Vector3D(0, 0, -speed), "Sirius A", "#00e5ff")
            s2 = CelestialBody(r, density, Vector3D(dist/2, 0, 0), Vector3D(0, 0, speed), "Sirius B", "#ff4081")
            self.bodies.extend([s1, s2])
            
            # Add a chaotic planet in figure-eight zone
            planet = CelestialBody(5, 5, Vector3D(0, 50, 0), Vector3D(2.8, 0, 0), "Chaotic Moon", "#c5e1a5")
            self.bodies.append(planet)
            
        elif name == "Three-Body Chaos":
            # Elegant unstable choreography
            m = 10000.0
            r = 24.0
            vol = (4.0 / 3.0) * math.pi * (r ** 3)
            density = m / vol
            
            # Place in equilateral triangle
            s = 150.0
            h = s * math.sqrt(3) / 2
            
            s1 = CelestialBody(r, density, Vector3D(0, 0, 2*h/3), Vector3D(-2.5, 0, -0.5), "Alpha Centauri", "#ffb300")
            s2 = CelestialBody(r, density, Vector3D(-s/2, 0, -h/3), Vector3D(1.25, 0.5, 1.8), "Beta Centauri", "#ff80ab")
            s3 = CelestialBody(r, density, Vector3D(s/2, 0, -h/3), Vector3D(1.25, -0.5, -1.3), "Proxima Centauri", "#00e5ff")
            self.bodies.extend([s1, s2, s3])
            
        elif name == "Galaxy Collision":
            # Two supermassive black holes surrounded by light space debris
            bh1 = CelestialBody(18, 400.0, Vector3D(-180.0, -10.0, 0), Vector3D(1.8, 0, 0.4), "Sgr A*", "#ff0055") # Massive
            bh2 = CelestialBody(15, 350.0, Vector3D(180.0, 10.0, 0), Vector3D(-1.8, 0, -0.4), "M87* Core", "#8c00ff")
            self.bodies.extend([bh1, bh2])
            
            def add_disk(bh, color, name_prefix):
                for j in range(25):
                    dist = random.uniform(40.0, 100.0)
                    angle = random.uniform(0, 2*math.pi)
                    speed = math.sqrt((G * bh.mass) / dist)
                    
                    # Disk position relative to BH
                    px = bh.pos.x + dist * math.cos(angle)
                    py = bh.pos.y + random.uniform(-4, 4)
                    pz = bh.pos.z + dist * math.sin(angle)
                    
                    # Disk velocity plus BH bulk velocity
                    vx = bh.vel.x - speed * math.sin(angle)
                    vy = bh.vel.y
                    vz = bh.vel.z + speed * math.cos(angle)
                    
                    p = CelestialBody(2.5, 0.8, Vector3D(px, py, pz), Vector3D(vx, vy, vz), f"{name_prefix} Dust {j}", color)
                    self.bodies.append(p)
                    
            add_disk(bh1, "#40c4ff", "Blue")
            add_disk(bh2, "#ea80fc", "Violet")
            
        elif name == "Challenge Scenario":
            # For the Launch probe challenge: just spawn central massive star
            sun = CelestialBody(35, 105, Vector3D(0, 0, 0), Vector3D(0, 0, 0), "Sol-Core", "#ff9100")
            self.bodies.append(sun)

    def trigger_orbital_launch(self, x, y, z, vx, vy, vz):
        """Launches the probe satellite for the Orbital Insertion Challenge."""
        # Clean any old probe first
        self.bodies = [b for b in self.bodies if not b.is_probe]
        
        probe = CelestialBody(
            radius=6.0,
            density=2.0,
            pos=Vector3D(x, y, z),
            vel=Vector3D(vx, vy, vz),
            name="AlphaProbe-01",
            color="#00e5ff",
            is_probe=True
        )
        self.bodies.append(probe)
        self.selected_body = probe
        self.follow_body = probe
        self.challenge_status = "IN ORBIT: MONITORING"
        self.challenge_timer = 0
        self.challenge_score = 0

    def check_challenge_state(self):
        """Verifies if the launched probe is orbiting stably."""
        if self.game_mode != "Challenge":
            return
            
        # Find probe and central star
        probe = next((b for b in self.bodies if b.is_probe), None)
        star = next((b for b in self.bodies if b.name == "Sol-Core"), None)
        
        if not probe:
            self.challenge_status = "LAUNCH PAD EMPTY"
            self.challenge_score = 0
            return
            
        if not star:
            self.challenge_status = "ERROR: STAR MISSING"
            return
            
        # Distance checks
        disp = probe.pos - star.pos
        dist = disp.length()
        
        # 1. Collision Check
        if dist < (star.radius + probe.radius):
            self.challenge_status = "CRITICAL FAIL: COLLIDED WITH SUN"
            self.challenge_score = 0
            return
            
        # 2. Escape Check
        if dist > 600.0:
            self.challenge_status = "CRITICAL FAIL: PROBE ESCAPED SUN GRAVITY"
            self.challenge_score = 0
            return
            
        # 3. Circular Orbit checking
        # Stable orbit bounds: 180 to 300
        # Instantaneous velocity magnitude vs theoretical circular orbital velocity
        v_act = probe.vel.length()
        v_circ = math.sqrt((G * star.mass) / dist)
        circular_error = abs(v_act - v_circ) / v_circ
        
        # We need a stable radius range
        if 160.0 <= dist <= 310.0 and circular_error <= 0.18:
            self.challenge_timer += 1
            # Score goes up based on how circular it is!
            self.challenge_score += int((1.0 - circular_error) * 10)
            
            if self.challenge_timer >= 120:
                self.challenge_status = f"SUCCESS: STABLE ORBIT! SCORE: {self.challenge_score}"
            else:
                self.challenge_status = f"MONITORING: {self.challenge_timer}/120 SECS (CIRCULAR ERROR: {circular_error*100:.1f}%)"
        else:
            self.challenge_timer = max(0, self.challenge_timer - 1)
            self.challenge_status = f"WARNING: UNSTABLE ORBIT (CIRCULAR ERROR: {circular_error*100:.1f}%)"

    def get_acceleration(self, pos_dict):
        """Calculates gravitational acceleration vectors for all active bodies."""
        accels = {b.id: Vector3D() for b in self.bodies}
        for i, b1 in enumerate(self.bodies):
            p1 = pos_dict[b1.id]
            for b2 in self.bodies[i+1:]:
                p2 = pos_dict[b2.id]
                disp = p2 - p1
                dist = disp.length()
                
                min_dist = (b1.radius + b2.radius) * 0.2
                if dist > min_dist:
                    mag = G / (dist ** 2)
                    direction = disp.normalize()
                    
                    accels[b1.id] += direction * (mag * b2.mass)
                    accels[b2.id] -= direction * (mag * b1.mass)
        return accels

    def update_physics_rk4(self, multiplier=1.0):
        """Fourth-Order Runge-Kutta (RK4) ODE Integrator with time multiplier."""
        if not self.bodies:
            return

        dt = TIME_STEP * multiplier
        
        # Current states
        p_0 = {b.id: b.pos for b in self.bodies}
        v_0 = {b.id: b.vel for b in self.bodies}

        # k1 Step
        a_k1 = self.get_acceleration(p_0)
        v_k1 = v_0

        # k2 Step
        p_k2 = {b.id: p_0[b.id] + v_k1[b.id] * (dt * 0.5) for b in self.bodies}
        a_k2 = self.get_acceleration(p_k2)
        v_k2 = {b.id: v_0[b.id] + a_k1[b.id] * (dt * 0.5) for b in self.bodies}

        # k3 Step
        p_k3 = {b.id: p_0[b.id] + v_k2[b.id] * (dt * 0.5) for b in self.bodies}
        a_k3 = self.get_acceleration(p_k3)
        v_k3 = {b.id: v_0[b.id] + a_k2[b.id] * (dt * 0.5) for b in self.bodies}

        # k4 Step
        p_k4 = {b.id: p_0[b.id] + v_k3[b.id] * dt for b in self.bodies}
        a_k4 = self.get_acceleration(p_k4)
        v_k4 = {b.id: v_0[b.id] + a_k3[b.id] * dt for b in self.bodies}

        # Update actual positions and velocities
        for b in self.bodies:
            if b.id not in v_k1 or b.id not in a_k1:
                continue
            b.pos += (v_k1[b.id] + v_k2[b.id] * 2.0 + v_k3[b.id] * 2.0 + v_k4[b.id]) * (dt / 6.0)
            b.vel += (a_k1[b.id] + a_k2[b.id] * 2.0 + a_k3[b.id] * 2.0 + a_k4[b.id]) * (dt / 6.0)
            
            # Trail log
            b.trail.append((b.pos.x, b.pos.y, b.pos.z))
            if len(b.trail) > 120:
                b.trail.pop(0)

        # Check challenge status
        self.check_challenge_state()

    def predict_future_trajectories(self):
        """Runs a fast background N-body simulation to forecast future orbital lines."""
        if not self.bodies:
            return {}
            
        # Clone current states
        predictions = {b.id: [] for b in self.bodies}
        p_curr = {b.id: Vector3D(b.pos.x, b.pos.y, b.pos.z) for b in self.bodies}
        v_curr = {b.id: Vector3D(b.vel.x, b.vel.y, b.vel.z) for b in self.bodies}
        masses = {b.id: b.mass for b in self.bodies}
        radii = {b.id: b.radius for b in self.bodies}

        dt = FORECAST_DT
        
        # Fast projection loop
        for step in range(FORECAST_STEPS):
            # Compute accelerations
            accels = {bid: Vector3D() for bid in p_curr}
            body_ids = list(p_curr.keys())
            
            for i, id1 in enumerate(body_ids):
                p1 = p_curr[id1]
                for id2 in body_ids[i+1:]:
                    p2 = p_curr[id2]
                    disp = p2 - p1
                    dist = disp.length()
                    
                    if dist > (radii[id1] + radii[id2]) * 0.15:
                        mag = G / (dist ** 2)
                        direction = disp.normalize()
                        accels[id1] += direction * (mag * masses[id2])
                        accels[id2] -= direction * (mag * masses[id1])
            
            # Fast Euler integration for forecast speed
            for bid in p_curr:
                v_curr[bid] += accels[bid] * dt
                p_curr[bid] += v_curr[bid] * dt
                predictions[bid].append((p_curr[bid].x, p_curr[bid].y, p_curr[bid].z))
                
        return predictions

    def calculate_system_energy(self):
        """Calculates kinetic energy, potential energy, and total mass."""
        total_mass = sum(b.mass for b in self.bodies)
        ke = 0.0
        pe = 0.0
        
        for i, b1 in enumerate(self.bodies):
            ke += 0.5 * b1.mass * (b1.vel.length() ** 2)
            for b2 in self.bodies[i+1:]:
                dist = (b2.pos - b1.pos).length()
                if dist > 0:
                    pe -= (G * b1.mass * b2.mass) / dist
                    
        return total_mass, ke, pe, ke + pe
