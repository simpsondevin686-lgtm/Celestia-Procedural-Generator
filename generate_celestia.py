import os
import random
import math

# ==========================================
# CONFIGURATION
# ==========================================
# IMPORTANT: Update this path to match your specific device
BASE_TEXTURE_PATH = "/storage/emulated/0/CelestiaResources26.8.1/CelestiaResources/textures"

# The output folder for Celestia Mobile
OUTPUT_DIR = "/storage/emulated/0/Android/media/space.celestia.mobilecelestia/CelestiaResources/extras"
STC_FILE = os.path.join(OUTPUT_DIR, "procedural_stars.stc")
SSC_FILE = os.path.join(OUTPUT_DIR, "procedural_planets.ssc")

NUM_SYSTEMS = 15000 
MAX_DIST_LY = 5000.0 
SUN_RADIUS_KM = 696340.0

# ==========================================
# CLUSTER CONFIG
# ==========================================
SHOWCASE_CLUSTER_COUNT = 3
FIELD_CLUSTER_COUNT = 37
SHOWCASE_MIN_MEMBERS = 80
SHOWCASE_MAX_MEMBERS = 120
FIELD_MIN_MEMBERS = 15
FIELD_MAX_MEMBERS = 60
SHOWCASE_MIN_DIST = 100.0
SHOWCASE_MAX_DIST = 400.0
FIELD_MIN_DIST = 500.0
FIELD_MAX_DIST = 3000.0
SHOWCASE_HOT_STAR_MIN = 8

# ==========================================
# DEBUG: Force first N systems to specific star types
# Set to 0 to disable and restore realism
# ==========================================
DEBUG_FORCE_FIRST_N = 0
DEBUG_FORCED_TYPES = [
    "RedGiant", "BlueSupergiant",
    "SubgiantK", "SubgiantG",
    "OrangeGiant", "YellowGiant",
    "BrightRedGiant",
    "RedSupergiant", "YellowSupergiant",
    "RedHypergiant", "YellowHypergiant", "BlueHypergiant", "LuminousBlueVariable",
    "CarbonStar", "STypeStar",
    "TTauri", "SubdwarfB",
]
DEBUG_INDEX = [0]

# Added "star" to prevent planets from getting star textures
BLACKLIST = ["sun", "star", "mercury", "venus", "earth", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto", "moon", "luna", "titan", "europa", "io", "ganymede", "callisto", "triton", "charon", "phobos", "deimos", "ceres", "eris", "haumea", "makemake", "vesta", "pallas", "hygiea"]

# REALISTIC STELLAR DISTRIBUTION (Initial Mass Function)
STELLAR_CLASSES = [
    {"type": "M", "temp": (2500, 3700), "rad": (0.1, 0.6), "mass": (0.08, 0.45), "min_dist": 4.5, "class": "star", "weight": 75.0},
    {"type": "K", "temp": (3700, 5200), "rad": (0.6, 0.9), "mass": (0.45, 0.8), "min_dist": 4.5, "class": "star", "weight": 12.0},
    {"type": "G", "temp": (5200, 6000), "rad": (0.9, 1.1), "mass": (0.8, 1.04), "min_dist": 4.5, "class": "star", "weight": 7.0},
    {"type": "F", "temp": (6000, 7500), "rad": (1.1, 1.4), "mass": (1.04, 1.4), "min_dist": 4.5, "class": "star", "weight": 3.0},
    {"type": "BrownDwarf", "temp": (500, 2500), "rad": (0.09, 0.15), "mass": (0.013, 0.08), "min_dist": 4.5, "class": "star", "weight": 5.0},
    {"type": "A", "temp": (7500, 10000), "rad": (1.4, 1.8), "mass": (1.4, 2.1), "min_dist": 4.5, "class": "star", "weight": 0.5},
    {"type": "RedGiant", "temp": (3000, 5000), "rad": (10.0, 100.0), "mass": (0.8, 8.0), "min_dist": 4.5, "class": "star", "weight": 0.8},

    {"type": "SubgiantK", "temp": (4000, 5000), "rad": (1.5, 4.0), "mass": (0.8, 1.5), "min_dist": 4.5, "class": "star", "weight": 0.8},
    {"type": "SubgiantG", "temp": (5000, 6000), "rad": (1.5, 5.0), "mass": (0.9, 1.5), "min_dist": 4.5, "class": "star", "weight": 0.4},
    {"type": "OrangeGiant", "temp": (4000, 5000), "rad": (5.0, 25.0), "mass": (1.0, 3.0), "min_dist": 4.5, "class": "star", "weight": 1.5},
    {"type": "YellowGiant", "temp": (5000, 6000), "rad": (5.0, 20.0), "mass": (1.0, 3.0), "min_dist": 4.5, "class": "star", "weight": 0.5},
    {"type": "BrightRedGiant", "temp": (3000, 4500), "rad": (100.0, 500.0), "mass": (1.0, 5.0), "min_dist": 50.0, "class": "star", "weight": 0.5},
    {"type": "RedSupergiant", "temp": (3000, 4500), "rad": (500.0, 1500.0), "mass": (10.0, 25.0), "min_dist": 100.0, "class": "star", "weight": 0.15},
    {"type": "YellowSupergiant", "temp": (4000, 7000), "rad": (100.0, 500.0), "mass": (8.0, 20.0), "min_dist": 100.0, "class": "star", "weight": 0.08},
    {"type": "RedHypergiant", "temp": (3000, 4000), "rad": (1000.0, 1700.0), "mass": (15.0, 40.0), "min_dist": 500.0, "class": "star", "weight": 0.04},
    {"type": "YellowHypergiant", "temp": (4000, 8000), "rad": (200.0, 800.0), "mass": (20.0, 50.0), "min_dist": 500.0, "class": "star", "weight": 0.03},
    {"type": "BlueHypergiant", "temp": (15000, 50000), "rad": (100.0, 500.0), "mass": (30.0, 100.0), "min_dist": 500.0, "class": "star", "weight": 0.03},
    {"type": "LuminousBlueVariable", "temp": (10000, 30000), "rad": (100.0, 500.0), "mass": (30.0, 100.0), "min_dist": 500.0, "class": "star", "weight": 0.02},
    {"type": "CarbonStar", "temp": (2500, 3500), "rad": (100.0, 500.0), "mass": (0.8, 4.0), "min_dist": 50.0, "class": "star", "weight": 0.2},
    {"type": "STypeStar", "temp": (2000, 3500), "rad": (100.0, 500.0), "mass": (1.0, 4.0), "min_dist": 100.0, "class": "star", "weight": 0.08},
    {"type": "TTauri", "temp": (3000, 5000), "rad": (1.0, 3.0), "mass": (0.5, 2.0), "min_dist": 20.0, "class": "star", "weight": 0.15},
    {"type": "SubdwarfB", "temp": (20000, 40000), "rad": (0.1, 0.3), "mass": (0.45, 0.55), "min_dist": 100.0, "class": "star", "weight": 0.15},
    {"type": "WhiteDwarf", "temp": (8000, 100000), "rad": (0.008, 0.02), "mass": (0.5, 1.4), "min_dist": 100.0, "class": "star", "weight": 1.0},
    {"type": "B", "temp": (10000, 30000), "rad": (1.8, 6.6), "mass": (2.1, 16.0), "min_dist": 4.5, "class": "star", "weight": 0.1},
    {"type": "BlueSupergiant", "temp": (10000, 40000), "rad": (30.0, 500.0), "mass": (10.0, 50.0), "min_dist": 4.5, "class": "star", "weight": 0.05},
    {"type": "NeutronStar", "temp": (600000, 1000000), "rad": (0.000015, 0.00002), "mass": (1.4, 2.1), "min_dist": 100.0, "class": "star", "weight": 0.05},
    {"type": "WolfRayet", "temp": (30000, 200000), "rad": (1.0, 15.0), "mass": (10.0, 25.0), "min_dist": 100.0, "class": "star", "weight": 0.01},
    {"type": "BlackHole", "temp": (0, 0), "rad": (0.00001, 0.0001), "mass": (3.0, 20.0), "min_dist": 100.0, "class": "blackhole", "weight": 0.01},
    {"type": "O", "temp": (30000, 50000), "rad": (6.6, 15.0), "mass": (16.0, 50.0), "min_dist": 4.5, "class": "star", "weight": 0.01}
]

PLANET_TYPES = [
    {"name": "Chthonian Core",   "chance": 3,  "dist": (0.01, 0.1),  "is_gas": False},
    {"name": "Lava World",       "chance": 8,  "dist": (0.01, 0.2),  "is_gas": False},
    {"name": "Hot Mercury",      "chance": 8,  "dist": (0.1, 0.4),   "is_gas": False},
    {"name": "Venusian",         "chance": 10, "dist": (0.4, 0.8),   "is_gas": False},
    {"name": "Temperate Rocky",  "chance": 10, "dist": (0.8, 1.5),   "is_gas": False},
    {"name": "Ocean World",      "chance": 5,  "dist": (0.8, 1.5),   "is_gas": False},
    {"name": "Super-Earth",      "chance": 8,  "dist": (0.5, 2.0),   "is_gas": False},
    {"name": "Cold Rocky",       "chance": 8,  "dist": (1.5, 4.0),   "is_gas": False},
    {"name": "Ice Planet",       "chance": 10, "dist": (4.0, 20.0),  "is_gas": False},
    {"name": "Mini-Neptune",     "chance": 6,  "dist": (0.5, 5.0),   "is_gas": True},
    {"name": "Ice Giant",        "chance": 5,  "dist": (5.0, 30.0),  "is_gas": True},
    {"name": "Ultra-Hot Jupiter","chance": 3,  "dist": (0.01, 0.1),  "is_gas": True},
    {"name": "Hot Jupiter",      "chance": 6,  "dist": (0.1, 0.8),   "is_gas": True},
    {"name": "Warm Gas Giant",   "chance": 5,  "dist": (0.8, 5.0),   "is_gas": True},
    {"name": "Cold Gas Giant",   "chance": 5,  "dist": (5.0, 30.0),  "is_gas": True},
    {"name": "Iron Planet",      "chance": 5,  "dist": (0.05, 0.5),  "is_gas": False},
    {"name": "Desert World",     "chance": 6,  "dist": (0.7, 2.0),   "is_gas": False},
    {"name": "Tundra World",     "chance": 6,  "dist": (2.0, 8.0),   "is_gas": False},
    {"name": "Savannah World",   "chance": 4,  "dist": (0.8, 1.5),   "is_gas": False},
    {"name": "Jungle World",     "chance": 4,  "dist": (0.7, 1.4),   "is_gas": False},
    {"name": "Carbon Planet",    "chance": 3,  "dist": (0.3, 3.0),   "is_gas": False},
    {"name": "Methane World",    "chance": 4,  "dist": (5.0, 30.0),  "is_gas": False},
    {"name": "Steam World",      "chance": 3,  "dist": (0.6, 1.5),   "is_gas": False},
    {"name": "Hycean World",     "chance": 3,  "dist": (0.7, 1.8),   "is_gas": False},
    {"name": "Eyeball World",    "chance": 3,  "dist": (0.05, 0.3),  "is_gas": False},
    {"name": "Hot Neptune",      "chance": 4,  "dist": (0.1, 1.0),   "is_gas": True},
    {"name": "Puffy Planet",     "chance": 3,  "dist": (0.05, 0.5),  "is_gas": True},
    {"name": "Super-Puff",       "chance": 2,  "dist": (0.05, 0.3),  "is_gas": True},
    {"name": "Ammonia World",    "chance": 4,  "dist": (10.0, 40.0), "is_gas": True},
    {"name": "Chthonian Gas Giant","chance": 3,  "dist": (0.02, 0.1),  "is_gas": True}
]

def get_usable_textures():
    gas_pool, rocky_barren, rocky_complex, hot_rocky_pool, unknown_pool = [], [], [], [], []
    icy_rings, dark_rings, lava = [], [], []
    
    if not os.path.exists(BASE_TEXTURE_PATH):
        print(f"WARNING: Texture path not found: {BASE_TEXTURE_PATH}")
        return gas_pool, rocky_barren, rocky_complex, hot_rocky_pool, unknown_pool, icy_rings, dark_rings, lava

    for folder in ["hires", "medres", "lores"]:
        folder_path = os.path.join(BASE_TEXTURE_PATH, folder)
        if not os.path.exists(folder_path): continue
        for filename in os.listdir(folder_path):
            if not filename.lower().endswith(('.jpg', '.png', '.dds', '.jpeg')): continue
            name_lower = filename.lower()
            
            if any(bad in name_lower for bad in BLACKLIST): continue
            
            if "ring" in name_lower: 
                if any(k in name_lower for k in ["saturn", "uranus", "neptune", "icy"]):
                    icy_rings.append(filename)
                else:
                    dark_rings.append(filename) 
                continue
                
            if "night" in name_lower or "lava" in name_lower or "magma" in name_lower or "molten" in name_lower:
                lava.append(filename)
                hot_rocky_pool.append(filename) 
                continue
                
            if any(kw in name_lower for kw in ["exo", "neptunelike", "gas", "giant", "band", "storm", "swirl"]):
                gas_pool.append(filename)
                continue
                
            if any(kw in name_lower for kw in ["venuslike", "hot", "volcan"]):
                hot_rocky_pool.append(filename)
                continue
                
            if any(kw in name_lower for kw in ["terra", "desert", "ocean", "water", "continent", "earthlike"]):
                rocky_complex.append(filename)
                continue
                
            if any(kw in name_lower for kw in ["rock", "crater", "barren", "asteroid", "ice", "frozen", "tundra"]):
                rocky_barren.append(filename)
                continue
                
            unknown_pool.append(filename)

    return gas_pool, rocky_barren, rocky_complex, hot_rocky_pool, unknown_pool, icy_rings, dark_rings, lava

def generate_star_system(age_factor=None, cluster_ra=None, cluster_dec=None, cluster_distance=None, forced_type=None):
    forced = None
    forced_idx = -1
    if forced_type is None and cluster_ra is None and DEBUG_INDEX[0] < DEBUG_FORCE_FIRST_N:
        forced_idx = DEBUG_INDEX[0]
        forced = DEBUG_FORCED_TYPES[forced_idx % len(DEBUG_FORCED_TYPES)]
        DEBUG_INDEX[0] += 1

    if forced_type is not None:
        stellar = next(s for s in STELLAR_CLASSES if s["type"] == forced_type)
    elif forced:
        stellar = next(s for s in STELLAR_CLASSES if s["type"] == forced)
    else:
        weights = [s["weight"] for s in STELLAR_CLASSES]
        if age_factor is not None:
            weights = [w * age_factor.get(s["type"], 1.0) for w, s in zip(weights, STELLAR_CLASSES)]
        total = sum(weights)
        if total <= 0:
            weights = [s["weight"] for s in STELLAR_CLASSES]
        stellar = random.choices(STELLAR_CLASSES, weights=weights, k=1)[0]
    
    s_type = stellar["type"]
    s_class = stellar["class"]
    temp = random.uniform(stellar["temp"][0], stellar["temp"][1])
    radius = random.uniform(stellar["rad"][0], stellar["rad"][1])
    mass = random.uniform(stellar["mass"][0], stellar["mass"][1])
    
    if s_type == "BlackHole":
        abs_mag = 20.0 
    else:
        luminosity = (radius ** 2) * ((temp / 5778.0) ** 4)
        abs_mag = 4.83 - (2.5 * math.log10(luminosity)) if luminosity > 0 else 20.0
    
    min_dist_sirius_pc = 10 ** ((-1.46 - abs_mag + 5) / 5)
    min_dist_sirius_ly = min_dist_sirius_pc * 3.26156
    
    min_d = max(4.5, stellar["min_dist"], min_dist_sirius_ly)
    max_d = max(MAX_DIST_LY, min_d + 100)
    
    if cluster_distance is not None:
        distance_ly = cluster_distance
    else:
        u = random.random()
        distance_ly = min_d + (max_d - min_d) * (u ** 3)
        if forced:
            distance_ly = 4.45 + forced_idx * 0.0005
    
    if cluster_ra is not None:
        ra = cluster_ra
    else:
        ra = random.uniform(0, 360)
    if cluster_dec is not None:
        dec = cluster_dec
    else:
        dec = math.degrees(math.asin(random.uniform(-1, 1)))
    
    if s_type in ["O", "B", "A", "WolfRayet", "BlueSupergiant"]: rot_days = random.uniform(1, 10)
    elif s_type in ["F", "G"]: rot_days = random.uniform(10, 30)
    elif s_type in ["K", "M", "RedGiant"]: rot_days = random.uniform(30, 100)
    elif s_type == "WhiteDwarf": rot_days = random.uniform(0.1, 2)
    elif s_type == "NeutronStar": rot_days = random.uniform(0.00001, 0.01)
    elif s_type == "BrownDwarf": rot_days = random.uniform(0.1, 1)
    elif s_type in ["SubgiantK", "SubgiantG"]: rot_days = random.uniform(30, 200)
    elif s_type in ["OrangeGiant", "YellowGiant"]: rot_days = random.uniform(50, 300)
    elif s_type in ["BrightRedGiant", "CarbonStar", "STypeStar"]: rot_days = random.uniform(100, 1000)
    elif s_type == "RedSupergiant": rot_days = random.uniform(200, 2000)
    elif s_type == "YellowSupergiant": rot_days = random.uniform(100, 1000)
    elif s_type in ["RedHypergiant", "YellowHypergiant"]: rot_days = random.uniform(500, 5000)
    elif s_type in ["BlueHypergiant", "LuminousBlueVariable"]: rot_days = random.uniform(10, 100)
    elif s_type == "TTauri": rot_days = random.uniform(1, 10)
    elif s_type == "SubdwarfB": rot_days = random.uniform(0.5, 10)
    else: rot_days = random.uniform(0.1, 10)
    
    SPECTRAL_MAP = {
        "RedGiant": "M3III",
        "BlueSupergiant": "B8Ia",
        "SubgiantK": "K3IV",
        "SubgiantG": "G5IV",
        "OrangeGiant": "K3III",
        "YellowGiant": "G5III",
        "BrightRedGiant": "M2II",
        "RedSupergiant": "M1Ia",
        "YellowSupergiant": "G5I",
        "RedHypergiant": "M4Ia",
        "YellowHypergiant": "F8Ia",
        "BlueHypergiant": "B2Ia",
        "LuminousBlueVariable": "B1Ia",
        "CarbonStar": "C4",
        "STypeStar": "S4",
        "TTauri": "K7IV",
        "SubdwarfB": "B6VI",
    }
    if s_type == "NeutronStar": spectral_type_str = '"X"'
    elif s_type in ["O", "B", "A", "F", "G", "K", "M"]: spectral_type_str = f'"{s_type}V"'
    elif s_type in SPECTRAL_MAP: spectral_type_str = f'"{SPECTRAL_MAP[s_type]}"'
    else: spectral_type_str = f'"{s_type}"'
        
    radius_km = radius * SUN_RADIUS_KM
    
    star_ssc = f'\n"TEMP_STAR"\n{{\n    Class "{s_class}"\n    RA {ra:.5f}\n    Dec {dec:.5f}\n    Distance {distance_ly:.2f}\n    SpectralType {spectral_type_str}\n    AbsMag {abs_mag:.2f}\n    Radius {radius_km:.0f} \n    Temperature {int(temp)}\n    UniformRotation\n    {{\n        Period<d> {rot_days:.5f}\n    }}\n}}\n'
    return star_ssc, mass, radius, temp, distance_ly

def pick_texture(primary_pool, unknown_pool):
    if not primary_pool and not unknown_pool: return None
    if not primary_pool: return random.choice(unknown_pool)
    if not unknown_pool: return random.choice(primary_pool)
    return random.choice(primary_pool) if random.random() < 0.5 else random.choice(unknown_pool)


def generate_moons(planet_mass_earth, planet_radius_km, distance_au, star_mass_solar, rocky_barren, unknown_pool):
    G = 6.67430e-11
    M_sun = 1.989e30
    M_earth = 5.972e24
    AU = 1.496e8
    
    star_mass_kg = star_mass_solar * M_sun
    planet_mass_kg = planet_mass_earth * M_earth
    planet_dist_m = distance_au * AU * 1000
    
    # Planet Density (kg/km^3) for Roche Limit
    vol_km3 = (4/3) * math.pi * (planet_radius_km**3)
    planet_density = planet_mass_kg / vol_km3
    
    # Hill Sphere (in km) - The absolute maximum reach of the planet's gravity
    hill_radius_km = (planet_dist_m / 1000) * (planet_mass_kg / (3 * star_mass_kg))**(1/3)
    
    # Max stable moon distance (approx 40% of Hill sphere) - Prevents the star from pulling them away
    max_moon_dist = hill_radius_km * 0.4
    
    # Roche limit - If a moon is closer than this, it gets ripped apart into a ring
    moon_density = 3e12 # Assuming icy/rocky moon density
    roche_limit = 2.44 * planet_radius_km * (planet_density / moon_density)**(1/3)
    
    min_moon_dist = max(planet_radius_km * 1.5, roche_limit)
    
    # If the stable zone is smaller than the Roche limit, no moons can form
    if min_moon_dist >= max_moon_dist:
        return ""
        
    # Number of moons based on planet mass
    if planet_mass_earth > 50:
        num_moons = random.randint(1, 8) # Gas giants get more moons
    elif planet_mass_earth > 1.0:
        num_moons = random.randint(0, 3) # Rocky planets
    else:
        num_moons = random.randint(0, 1) # Small planets
        
    moons_ssc = ""
    
    for i in range(num_moons):
        dist = random.uniform(min_moon_dist, max_moon_dist)
        
        if planet_mass_earth > 50:
            mass_earth = random.uniform(0.0001, 0.05)
        else:
            mass_earth = random.uniform(0.00001, 0.01)
            
        radius_km = (mass_earth ** 0.3) * 6371
        
        # Kepler's Third Law for Moon Orbit
        period_seconds = 2 * math.pi * math.sqrt(((dist * 1000)**3) / (G * planet_mass_kg))
        period_days = period_seconds / 86400
        
        # Tidal Locking - The moon takes the same time to rotate as it does to orbit
        rot_hours = period_days * 24
        
        # Tidal Squishing (Oblateness)
        omega = (2 * math.pi) / (rot_hours * 3600)
        moon_mass_kg = mass_earth * M_earth
        R_m = radius_km * 1000
        omega_crit = math.sqrt((G * moon_mass_kg) / (R_m ** 3))
        ratio = min(omega / omega_crit, 0.9)
        flattening = 0.73 * (ratio ** 2)
        if flattening > 0.4: flattening = 0.4
        
        semi_axes = f"[ {int(radius_km)} {int(radius_km)} {int(radius_km * (1-flattening))} ]"
        
        # Pick a barren texture for the moon
        pool = rocky_barren if rocky_barren else unknown_pool
        texture = random.choice(pool) if pool else "asteroid.jpg"
        
        # The main loop will replace "TEMP_NAME" with the final planet name
        moon_ssc = f"""
"Moon {i+1}:TEMP_NAME" "TEMP_STAR/TEMP_NAME"
{{
    Class "moon"
    Texture "{texture}"
    SemiAxes {semi_axes}
    Mass<kg> {moon_mass_kg:.5e}

    EllipticalOrbit
    {{
        Period {period_days:.3f}
        SemiMajorAxis {dist:.0f}
        Eccentricity {random.uniform(0.001, 0.05):.3f}
        Inclination {random.uniform(-5, 5):.2f}
        AscendingNode {random.uniform(0, 360):.2f}
        ArgOfPericenter {random.uniform(0, 360):.2f}
        MeanAnomaly {random.uniform(0, 360):.2f}
    }}
    
    OrbitFrame
    {{
        EquatorJ2000 {{ Center "TEMP_STAR/TEMP_NAME" }}
    }}
    
    UniformRotation
    {{
        Period {rot_hours:.3f}
    }}
    
    GeomAlbedo {random.uniform(0.05, 0.3):.3f}
    BondAlbedo {random.uniform(0.05, 0.3):.3f}
}}
"""
        moons_ssc += moon_ssc
        
    return moons_ssc

def generate_planet_data(star_mass, star_radius, star_temp, gas_pool, rocky_barren, rocky_complex, hot_rocky_pool, unknown_pool, icy_rings, dark_rings, lava):
    chosen_type = random.choices(PLANET_TYPES, weights=[p["chance"] for p in PLANET_TYPES], k=1)[0]
    is_gas = chosen_type["is_gas"]
    ptype = chosen_type["name"]
    
    dist_min = max(chosen_type["dist"][0], 0.0001)
    dist_max = chosen_type["dist"][1]
    r_star_au = star_radius * 0.00465
    
    # Prevent planets from spawning inside the star
    safe_min = r_star_au * 1.01
    
    if dist_max < safe_min:
        # The star engulfs the entire normal orbital range
        dist_min = safe_min
        dist_max = safe_min * random.uniform(1.2, 2.5)
    else:
        dist_min = max(dist_min, safe_min)
        
    # 15% chance for an inner planet to be grazing the star's surface
    if random.random() < 0.15 and dist_min < r_star_au * 2.0:
        distance_au = r_star_au * random.uniform(1.01, 1.08)
    else:
        distance_au = random.uniform(dist_min, dist_max)
        
    albedo = random.uniform(0.05, 0.6)
    
    if star_temp > 0 and r_star_au > 0:
        t_eq_k = star_temp * math.sqrt(r_star_au / (2 * distance_au)) * ((1 - albedo)**0.25)
        t_eq_f = (t_eq_k - 273.15) * 9/5 + 32
    else:
        t_eq_f = -450

    if is_gas:
        if ptype == "Ultra-Hot Jupiter":
            mass_earth = random.uniform(300, 1000); radius_earth = random.uniform(13.0, 18.0); primary_pool = gas_pool
        elif ptype == "Hot Jupiter":
            mass_earth = random.uniform(100, 800); radius_earth = random.uniform(10.0, 14.0); primary_pool = gas_pool
        elif ptype == "Mini-Neptune":
            mass_earth = random.uniform(5, 20); radius_earth = random.uniform(2.0, 4.0); primary_pool = gas_pool if gas_pool else rocky_complex
        elif ptype == "Ice Giant":
            mass_earth = random.uniform(10, 50); radius_earth = random.uniform(3.5, 6.0); primary_pool = gas_pool
        elif ptype == "Hot Neptune":
            mass_earth = random.uniform(5, 25); radius_earth = random.uniform(3.0, 5.0); primary_pool = gas_pool
        elif ptype == "Puffy Planet":
            mass_earth = random.uniform(20, 50); radius_earth = random.uniform(12.0, 18.0); primary_pool = gas_pool
        elif ptype == "Super-Puff":
            mass_earth = random.uniform(5, 20); radius_earth = random.uniform(15.0, 25.0); primary_pool = gas_pool
        elif ptype == "Ammonia World":
            mass_earth = random.uniform(30, 200); radius_earth = random.uniform(8.0, 12.0); primary_pool = gas_pool
        elif ptype == "Chthonian Gas Giant":
            mass_earth = random.uniform(10, 50); radius_earth = random.uniform(3.0, 5.0); primary_pool = hot_rocky_pool if hot_rocky_pool else gas_pool
        else: 
            mass_earth = random.uniform(50, 400); radius_earth = random.uniform(8.0, 12.0); primary_pool = gas_pool
        radius_km = radius_earth * 6371
    else:
        if ptype == "Chthonian Core":
            mass_earth = random.uniform(5, 20); radius_earth = random.uniform(1.0, 2.0); primary_pool = hot_rocky_pool
        elif ptype == "Lava World":
            mass_earth = random.uniform(0.5, 3.0); radius_earth = random.uniform(0.8, 1.3); primary_pool = hot_rocky_pool
        elif ptype == "Hot Mercury":
            mass_earth = random.uniform(0.05, 0.5); radius_earth = random.uniform(0.3, 0.8); primary_pool = hot_rocky_pool if hot_rocky_pool else rocky_barren
        elif ptype == "Venusian":
            mass_earth = random.uniform(0.5, 1.5); radius_earth = random.uniform(0.8, 1.1); primary_pool = hot_rocky_pool
        elif ptype == "Ocean World":
            mass_earth = random.uniform(1.0, 5.0); radius_earth = random.uniform(1.0, 1.6); primary_pool = rocky_complex
        elif ptype == "Super-Earth":
            mass_earth = random.uniform(2.0, 10.0); radius_earth = random.uniform(1.2, 2.0); primary_pool = rocky_complex
        elif ptype == "Iron Planet":
            mass_earth = random.uniform(2.0, 8.0); radius_earth = random.uniform(0.5, 0.9); primary_pool = hot_rocky_pool if hot_rocky_pool else rocky_barren
        elif ptype == "Desert World":
            mass_earth = random.uniform(0.5, 1.5); radius_earth = random.uniform(0.7, 1.2); primary_pool = hot_rocky_pool if hot_rocky_pool else rocky_barren
        elif ptype == "Tundra World":
            mass_earth = random.uniform(0.3, 2.0); radius_earth = random.uniform(0.6, 1.3); primary_pool = rocky_barren
        elif ptype == "Savannah World":
            mass_earth = random.uniform(0.5, 2.0); radius_earth = random.uniform(0.7, 1.2); primary_pool = rocky_complex
        elif ptype == "Jungle World":
            mass_earth = random.uniform(0.8, 3.0); radius_earth = random.uniform(0.9, 1.5); primary_pool = rocky_complex
        elif ptype == "Carbon Planet":
            mass_earth = random.uniform(1.0, 5.0); radius_earth = random.uniform(0.9, 1.5); primary_pool = rocky_barren
        elif ptype == "Methane World":
            mass_earth = random.uniform(0.1, 1.5); radius_earth = random.uniform(0.4, 1.0); primary_pool = rocky_barren
        elif ptype == "Steam World":
            mass_earth = random.uniform(1.0, 4.0); radius_earth = random.uniform(1.0, 1.7); primary_pool = rocky_complex
        elif ptype == "Hycean World":
            mass_earth = random.uniform(1.0, 10.0); radius_earth = random.uniform(1.2, 2.2); primary_pool = rocky_complex
        elif ptype == "Eyeball World":
            mass_earth = random.uniform(0.5, 5.0); radius_earth = random.uniform(0.8, 1.8); primary_pool = hot_rocky_pool if hot_rocky_pool else rocky_barren
        else: 
            mass_earth = random.uniform(0.1, 2.0); radius_earth = random.uniform(0.5, 1.2); primary_pool = rocky_complex if mass_earth > 0.8 else rocky_barren
        radius_km = radius_earth * 6371
        
    mass_kg = mass_earth * 5.972e24

    texture = pick_texture(primary_pool, unknown_pool)
    if not texture: return None

    period_years = math.sqrt((distance_au**3) / star_mass) if star_mass > 0 else 100
    period_days = period_years * 365.25
    lock_dist = 0.5 * (star_mass ** 0.33) 
    
    if distance_au < (lock_dist * 0.7):
        rotation_hours = period_days * 24 
    elif distance_au < lock_dist:
        resonance = random.choice([1.5, 2.0, 2.5])
        rotation_hours = (period_days * 24) / resonance
    else:
        if is_gas: rotation_hours = random.uniform(8, 22)
        else: rotation_hours = random.uniform(10, 60) if random.random() > 0.05 else random.uniform(1000, 5000)

    G = 6.67430e-11
    R_m = radius_km * 1000
    omega = (2 * math.pi) / (rotation_hours * 3600)
    omega_crit = math.sqrt((G * mass_kg) / (R_m ** 3))
    ratio = min(omega / omega_crit, 0.9) 
    flattening = 0.73 * (ratio ** 2)
    if flattening > 0.45: flattening = 0.45
    if flattening < 0: flattening = 0

    h2 = 0.5 if is_gas else 0.3
    M_SUN_KG = 1.989e30
    AU_KM = 1.495978707e8
    tidal_t = 1.5 * h2 * (star_mass * M_SUN_KG / mass_kg) * ((radius_km / (distance_au * AU_KM)) ** 3)
    if tidal_t > 0.3: tidal_t = 0.3
    if tidal_t < 0: tidal_t = 0
    perp = 1.0 / math.sqrt(1.0 + tidal_t)
    if tidal_t > 0.02:
        print(f"  TIDAL STRETCH {ptype} around {star_mass:.2f} Msun at {distance_au:.4f} AU: +{tidal_t*100:.2f}%")
    semi_axes = f"[ {int(radius_km * (1.0 + tidal_t))} {int(radius_km * perp)} {int(radius_km * (1.0 - flattening) * perp)} ]"

    has_atmosphere = False
    atm_height, rayleigh, mie_scale, mie_coeff = 0, "[ 0 0 0 ]", 20, 0.0001
    mass_factor = mass_earth ** 0.5 

    if is_gas or ptype in ["Venusian", "Mini-Neptune"]:
        has_atmosphere = True
        if ptype == "Mini-Neptune":
            atm_height = random.uniform(500, 1500); rayleigh = f"[ 0.001 0.003 0.005 ]"
        elif ptype in ["Ultra-Hot Jupiter", "Hot Jupiter"]:
            atm_height = random.uniform(3000, 10000) if t_eq_f > 900 else random.uniform(2000, 5000)
            rayleigh = f"[ 0.005 0.002 0.001 ]" if t_eq_f > 900 else f"[ 0.002 0.002 0.004 ]"
        else:
            atm_height = random.uniform(1000, 3000); rayleigh = f"[ 0.001 0.003 0.004 ]"
    else:
        if mass_earth > 0.05:
            if t_eq_f > 1800 and mass_earth < 2.0: 
                has_atmosphere = False
            else:
                has_atmosphere = True
                if t_eq_f > 700: 
                    atm_height = random.uniform(100, 800) * mass_factor
                    rayleigh = f"[ {0.006*mass_factor:.4f} {0.002*mass_factor:.4f} {0.0005*mass_factor:.4f} ]"
                    mie_coeff = 0.0003 * mass_factor
                elif t_eq_f > 200: 
                    atm_height = random.uniform(50, 120) * mass_factor
                    rayleigh = f"[ {0.001*mass_factor:.4f} {0.002*mass_factor:.4f} {0.005*mass_factor:.4f} ]"
                    mie_coeff = 0.00015 * mass_factor
                else: 
                    atm_height = random.uniform(10, 60) * mass_factor
                    rayleigh = f"[ {0.001*mass_factor:.4f} {0.003*mass_factor:.4f} {0.003*mass_factor:.4f} ]"
                    mie_coeff = 0.0001 * mass_factor

    has_rings = False
    if is_gas and ptype != "Ultra-Hot Jupiter":
        if ptype == "Hot Jupiter": has_rings = random.random() < 0.1
        elif ptype == "Warm Gas Giant": has_rings = random.random() < 0.4
        elif ptype in ["Cold Gas Giant", "Ice Giant"]: has_rings = random.random() < 0.8
    elif not is_gas: has_rings = random.random() < 0.05

    night_texture_str = ""
    if t_eq_f > 900: 
        if lava:
            night_tex = random.choice(lava)
            night_texture_str = f'\n    NightTexture "{night_tex}"'
        elif unknown_pool:
            night_tex = random.choice(unknown_pool)
            night_texture_str = f'\n    NightTexture "{night_tex}"'

    planet_ssc = f'\n"TEMP_NAME" "TEMP_STAR"\n{{\n    Class "planet"\n    Texture "{texture}"{night_texture_str}\n    Color [ {random.uniform(0.8, 1.0):.2f} {random.uniform(0.8, 1.0):.2f} {random.uniform(0.8, 1.0):.2f} ]\n    SemiAxes {semi_axes}\n    Mass<kg> {mass_kg:.5e}\n    \n    EllipticalOrbit\n    {{\n        Period {period_days:.2f}\n        SemiMajorAxis {distance_au:.5f}\n        Eccentricity {random.uniform(0.01, 0.15):.3f}\n        Inclination {random.uniform(-5, 5):.3f}\n        AscendingNode {random.uniform(0, 360):.2f}\n        ArgOfPericenter {random.uniform(0, 360):.2f}\n        MeanAnomaly {random.uniform(0, 360):.2f}\n    }}\n'

    if has_atmosphere:
        planet_ssc += f'    \n    Atmosphere\n    {{\n        Height {int(atm_height)}\n        Mie {mie_coeff:.6f}\n        MieScaleHeight {mie_scale}\n        MieHGAnisotropy 0.15\n        Rayleigh {rayleigh}\n    }}\n'

    planet_ssc += f'    \n    UniformRotation\n    {{\n        Period {rotation_hours:.2f}\n        Inclination {random.uniform(-60, 60):.2f}\n    }}\n    \n    GeomAlbedo {albedo:.3f}\n    BondAlbedo {random.uniform(0.05, 0.6):.3f}\n'

    if has_rings:
        if t_eq_f < 32:
            ring_pool = icy_rings if icy_rings else dark_rings
        else:
            ring_pool = dark_rings if dark_rings else icy_rings
            
        if ring_pool:
            ring_texture = random.choice(ring_pool)
            inner_ring = radius_km * random.uniform(1.2, 1.5)
            outer_ring = inner_ring + random.uniform(10000, 60000)
            planet_ssc += f'    \n    Rings\n    {{\n        Inner {int(inner_ring)}\n        Outer {int(outer_ring)}\n        Texture "{ring_texture}"\n    }}\n'
            
    planet_ssc += "}\n"
    
        # Inject Moons
    moons_ssc = generate_moons(mass_earth, radius_km, distance_au, star_mass, rocky_barren, unknown_pool)
    planet_ssc += moons_ssc
    
    return {"data": planet_ssc, "dist": distance_au}

AGE_FACTORS = {
    "young": {
        "RedGiant": 0.0, "BrightRedGiant": 0.0, "RedSupergiant": 0.0, "RedHypergiant": 0.0,
        "OrangeGiant": 0.0, "YellowGiant": 0.0, "YellowSupergiant": 0.0, "YellowHypergiant": 0.0,
        "WhiteDwarf": 0.0, "CarbonStar": 0.0, "STypeStar": 0.0, "SubdwarfB": 0.0,
        "SubgiantK": 0.0, "SubgiantG": 0.0,
    },
    "old": {
        "O": 0.0, "B": 0.0, "A": 0.02,
        "RedGiant": 3.0, "BrightRedGiant": 2.5, "RedSupergiant": 0.4, "RedHypergiant": 0.2,
        "OrangeGiant": 2.5, "YellowGiant": 1.5, "YellowSupergiant": 0.3, "YellowHypergiant": 0.1,
        "WhiteDwarf": 1.0, "CarbonStar": 1.5, "STypeStar": 1.0,
        "SubdwarfB": 0.5, "SubgiantK": 2.0, "SubgiantG": 1.5,
    },
}

def galactic_plane_dec(ra_deg):
    ra_gp = math.radians(192.86)
    dec_gp = math.radians(27.13)
    ra_r = math.radians(ra_deg)
    return math.degrees(math.atan2(-math.cos(ra_r - ra_gp) * math.cos(dec_gp), math.sin(dec_gp)))

def pick_cluster_member_position(cluster):
    center_ra = math.radians(cluster["center_ra"])
    center_dec = math.radians(cluster["center_dec"])
    center_dist = cluster["center_distance"]
    radius = cluster["radius_ly"]
    cx = center_dist * math.cos(center_dec) * math.cos(center_ra)
    cy = center_dist * math.cos(center_dec) * math.sin(center_ra)
    cz = center_dist * math.sin(center_dec)
    r = radius * (random.random() ** (1.0/3.0))
    theta = random.uniform(0, 2 * math.pi)
    phi = math.acos(random.uniform(-1, 1))
    ox = r * math.sin(phi) * math.cos(theta)
    oy = r * math.sin(phi) * math.sin(theta)
    oz = r * math.cos(phi)
    nx = cx + ox
    ny = cy + oy
    nz = cz + oz
    new_dist = math.sqrt(nx*nx + ny*ny + nz*nz)
    new_ra = math.degrees(math.atan2(ny, nx)) % 360
    new_dec = math.degrees(math.asin(max(-1.0, min(1.0, nz / new_dist))))
    return new_ra, new_dec, new_dist

def generate_open_clusters(showcase_count, field_count):
    clusters = []
    for i in range(showcase_count):
        ra = random.uniform(0, 360)
        base_dec = galactic_plane_dec(ra)
        dec = base_dec + random.gauss(0, 15)
        if dec > 90: dec = 180 - dec
        if dec < -90: dec = -180 - dec
        dist = random.uniform(SHOWCASE_MIN_DIST, SHOWCASE_MAX_DIST)
        members = random.randint(SHOWCASE_MIN_MEMBERS, SHOWCASE_MAX_MEMBERS)
        radius = random.uniform(3.0, 10.0)
        clusters.append({
            "index": i + 1,
            "center_ra": ra,
            "center_dec": dec,
            "center_distance": dist,
            "radius_ly": radius,
            "member_count": members,
            "age": "young",
            "showcase": True,
        })
    for i in range(field_count):
        ra = random.uniform(0, 360)
        base_dec = galactic_plane_dec(ra)
        dec = base_dec + random.gauss(0, 20)
        if dec > 90: dec = 180 - dec
        if dec < -90: dec = -180 - dec
        dist = random.uniform(FIELD_MIN_DIST, FIELD_MAX_DIST)
        members = random.randint(FIELD_MIN_MEMBERS, FIELD_MAX_MEMBERS)
        radius = random.uniform(3.0, 30.0)
        age = "young" if random.random() < 0.5 else "old"
        clusters.append({
            "index": showcase_count + i + 1,
            "center_ra": ra,
            "center_dec": dec,
            "center_distance": dist,
            "radius_ly": radius,
            "member_count": members,
            "age": age,
            "showcase": False,
        })
    return clusters

def main():
    print("Scanning textures...")
    gas, rocky_barren, rocky_complex, hot_rocky, unknown, icy_rings, dark_rings, lava = get_usable_textures()
    if not rocky_barren and not gas and not unknown: 
        print("Error: No valid textures found. Check your BASE_TEXTURE_PATH.")
        return
    
    print(f"Found: {len(icy_rings)} Icy Rings, {len(dark_rings)} Dark/Rocky Rings")
    print(f"Generating {NUM_SYSTEMS} systems...")
    
    all_systems = []
    romans = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII", "XIX", "XX"]
    
    # ===== PHASE 1: CLUSTERS =====
    clusters = generate_open_clusters(SHOWCASE_CLUSTER_COUNT, FIELD_CLUSTER_COUNT)
    total_cluster_members = 0
    print(f"Generating {len(clusters)} open clusters...")
    for cluster in clusters:
        age_factor = AGE_FACTORS.get(cluster["age"])
        hot_remaining = SHOWCASE_HOT_STAR_MIN if cluster["showcase"] else 0
        for m in range(cluster["member_count"]):
            cra, cdec, cdist = pick_cluster_member_position(cluster)
            if hot_remaining > 0:
                forced_hot = random.choice(["O", "B", "A"])
                star_data, star_mass, star_radius, star_temp, distance_ly = generate_star_system(
                    age_factor=age_factor, cluster_ra=cra, cluster_dec=cdec, cluster_distance=cdist, forced_type=forced_hot)
                hot_remaining -= 1
            else:
                star_data, star_mass, star_radius, star_temp, distance_ly = generate_star_system(
                    age_factor=age_factor, cluster_ra=cra, cluster_dec=cdec, cluster_distance=cdist)
            system_planets = []
            for p in range(random.randint(2, 9)):
                p_data = generate_planet_data(star_mass, star_radius, star_temp, gas, rocky_barren, rocky_complex, hot_rocky, unknown, icy_rings, dark_rings, lava)
                if p_data: system_planets.append(p_data)
            system_planets.sort(key=lambda x: x["dist"])
            all_systems.append({
                "distance": distance_ly,
                "star_data": star_data,
                "planets": system_planets,
                "cluster_index": cluster["index"],
                "member_index": m + 1,
            })
            total_cluster_members += 1
    print(f"  Generated {total_cluster_members} cluster members across {len(clusters)} clusters.")
    
    # ===== PHASE 2: FIELD STARS =====
    field_star_target = max(0, NUM_SYSTEMS - total_cluster_members)
    print(f"Generating {field_star_target} field stars...")
    for i in range(field_star_target):
        if i > 0 and i % 1000 == 0: print(f"Generated {i} systems...")
        
        star_data, star_mass, star_radius, star_temp, distance_ly = generate_star_system()
        
        system_planets = []
        for p in range(random.randint(2, 9)):
            p_data = generate_planet_data(star_mass, star_radius, star_temp, gas, rocky_barren, rocky_complex, hot_rocky, unknown, icy_rings, dark_rings, lava)
            if p_data: system_planets.append(p_data)
                
        system_planets.sort(key=lambda x: x["dist"])
        
        all_systems.append({
            "distance": distance_ly,
            "star_data": star_data,
            "planets": system_planets
        })

    print("Sorting all systems by distance from Earth...")
    all_systems.sort(key=lambda x: x["distance"])
    
    print("Assigning Catalog Names (FKE-10001 and up) and writing to file...")
    stc_content = []
    ssc_content = []
    
    field_counter = 0
    for index, system in enumerate(all_systems):
        if system.get("cluster_index") is not None:
            star_name = f"FKE-OPEN-{system['cluster_index']:02d}-{system['member_index']:03d}"
        else:
            star_name = f"FKE-{10001 + field_counter}"
            field_counter += 1
        
        final_star_data = system["star_data"].replace('"TEMP_STAR"', f'"{star_name}"')
        stc_content.append(final_star_data)
        
        for p_index, planet in enumerate(system["planets"]):
            roman_numeral = romans[p_index] if p_index < len(romans) else str(p_index + 1)
            planet_name = f"{star_name} {roman_numeral}"
            planet_str = planet["data"].replace('"TEMP_STAR"', f'"{star_name}"').replace('"TEMP_NAME"', f'"{planet_name}"')
            planet_str = planet_str.replace('"TEMP_STAR/TEMP_NAME"', f'"{star_name}/{planet_name}"')
            ssc_content.append(planet_str)

    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        with open(STC_FILE, "w") as f: f.write("".join(stc_content))
        with open(SSC_FILE, "w") as f: f.write("".join(ssc_content))
        print("Success! Generation Complete.")
        print(f"  Total systems: {len(all_systems)}")
        print(f"  Cluster members: {total_cluster_members}")
        print(f"  Field stars: {field_counter}")
    except Exception as e: print(f"Error writing files: {e}")

if __name__ == "__main__":
    main()
