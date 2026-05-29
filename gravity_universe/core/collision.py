import math
from gravity_universe.core.vectors import Vector3D

def handle_collisions(engine):
    """Inelastic collision handler: Merges overlapping bodies and conserves momentum.
    Returns True if a collision occurred (to trigger visual screen shake effects)."""
    if not engine.bodies:
        return False
        
    to_remove = set()
    bodies = engine.bodies
    collision_occurred = False
    
    for i in range(len(bodies)):
        if bodies[i].id in to_remove:
            continue
        for j in range(i + 1, len(bodies)):
            if bodies[j].id in to_remove:
                continue
                
            b1 = bodies[i]
            b2 = bodies[j]
            dist = (b2.pos - b1.pos).length()
            
            # Check overlap
            if dist < (b1.radius + b2.radius):
                collision_occurred = True
                
                # Determine winner (larger mass retains identity)
                primary, secondary = (b1, b2) if b1.mass >= b2.mass else (b2, b1)
                
                # If follow_body or selected_body was the secondary, re-route it to primary!
                if engine.selected_body == secondary:
                    engine.selected_body = primary
                if engine.follow_body == secondary:
                    engine.follow_body = primary
                
                # Conserve Linear Momentum: v_final = (m1*v1 + m2*v2) / (m1 + m2)
                total_mass = b1.mass + b2.mass
                if total_mass > 0:
                    combined_vel = (b1.vel * b1.mass + b2.vel * b2.mass) / total_mass
                    primary.density = (b1.density * b1.mass + b2.density * b2.mass) / total_mass
                    primary.mass = total_mass
                    # New radius based on combined volume
                    primary.radius = ((primary.mass / primary.density) / ((4.0 / 3.0) * math.pi)) ** (1.0 / 3.0)
                    primary.vel = combined_vel
                    
                    to_remove.add(secondary.id)
                
    if to_remove:
        engine.bodies = [b for b in bodies if b.id not in to_remove]
        
    return collision_occurred
