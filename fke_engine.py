#!/usr/bin/env python3
import os, sys, math, time, random, platform, re

random.seed(time.time())
output_path = sys.argv[1] if len(sys.argv) > 1 else "."
stc_path = os.path.join(output_path, "fke_survey.stc")
ssc_path = os.path.join(output_path, "fke_survey.ssc")

TOTAL_SYSTEMS = 10000
START_SURVEY_ID = 100001
RSUN_TO_AU = 0.00465047
MEARTH_TO_MSUN = 3.003e-6
G, M_EARTH_KG, M_SUN_KG = 6.67430e-11, 5.9722e24, 1.98847e30
AU_M, K_B, M_H = 1.495978707e11, 1.380649e-23, 1.6735575e-27
LY_TO_AU = 63241.1

def find_celestia_dir(target_folder):
    c_dir = os.path.abspath(os.path.dirname(__file__))
    for _ in range(5):
        pot = os.path.join(c_dir, target_folder)
        if os.path.exists(pot): return pot
        alt = os.path.join(c_dir, "CelestiaResources1.9.18", "CelestiaResources", target_folder)
        if os.path.exists(alt): return alt
        c_dir = os.path.dirname(c_dir)
    paths = [
        f"/storage/emulated/0/CelestiaResources26.8.1/CelestiaResources/{target_folder}",
        f"/storage/emulated/0/Android/media/space.celestia.mobilecelestia/CelestiaResources1.9.18/CelestiaResources/{target_folder}", 
        f"/storage/emulated/0/Android/media/space.celestia.mobilecelestia/CelestiaResources/{target_folder}", 
        f"/storage/emulated/0/Android/data/space.celestia.mobilecelestia/files/{target_folder}"
    ]
    for p in paths:
        if os.path.exists(p): return p
    return None

DATA_DIR = find_celestia_dir("data")
TEXTURE_BASE_DIR = find_celestia_dir("textures")

BLACKLIST = {"mercury", "venus", "earth", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto", "moon", "luna", "io", "europa", "ganymede", "titan", "sun", "sol"}
SKIP_KEYWORDS = ["star", "flare", "corona", "halo", "galaxy", "nebula", "grid", "lens"]
tex_pools = {"hot_gas": set(), "cold_gas": set(), "gas_giant": set(), "hot_rocky": set(), "icy_rocky": set(), "terran": set(), "barren": set(), "asteroid": set()}
maps = {"night": {}, "spec": {}, "normal": {}, "cloud": {}}

learned_traits = {"albedo": []}
if DATA_DIR:
    for root, dirs, files in os.walk(DATA_DIR):
        for file in files:
            if file.endswith(('.ssc', '.stc')) and 'galaxy' not in file.lower() and not file.endswith('.dat'):
                try:
                    with open(os.path.join(root, file), 'r', encoding='utf-8', errors='ignore') as f:
                        albedos = re.findall(r'Albedo\s+([0-9.]+)', f.read(), re.IGNORECASE)
                        learned_traits["albedo"].extend([float(a) for a in albedos])
                except: pass

if TEXTURE_BASE_DIR:
    for subdir in ["hires", "medres"]:
        target_dir = os.path.join(TEXTURE_BASE_DIR, subdir)
        if os.path.exists(target_dir):
            for root, dirs, files in os.walk(target_dir):
                for file in files:
                    if file.lower().endswith(('.jpg', '.png', '.dds')):
                        name = file.rsplit('.', 1)[0]
                        nl = name.lower()
                        if "ring" in nl: continue
                        if any(kw in nl for kw in SKIP_KEYWORDS) or any(nl == b or nl.startswith(f"{b}-") for b in BLACKLIST): continue
                        t_str, is_map = f"{name}.*", False
                        for m_t, kw in [("night", "night"), ("spec", "spec"), ("normal", "normal"), ("normal", "bump"), ("cloud", "cloud"), ("topo", "topo"), ("mask", "mask"), ("elev", "elev")]:
                            if kw in nl:
                                maps.setdefault(m_t, {})[nl.replace(kw, "").strip("-_")] = t_str
                                is_map = True; break
                        if is_map: continue
                        if any(k in nl for k in ["gas", "jov", "puff", "giant", "class"]): tex_pools["hot_gas" if any(k in nl for k in ["class4", "class5", "hot"]) else ("cold_gas" if any(k in nl for k in ["class1", "ice", "cold"]) else "gas_giant")].add(t_str)
                        elif any(k in nl for k in ["ice", "icy", "snow"]): tex_pools["icy_rocky"].add(t_str)
                        elif any(k in nl for k in ["lava", "magma", "hot", "scorch"]): tex_pools["hot_rocky"].add(t_str)
                        elif any(k in nl for k in ["earth", "terran", "water", "bio", "hycean"]): tex_pools["terran"].add(t_str)
                        elif any(k in nl for k in ["ast", "comet", "meteor", "rock", "pulsar"]): tex_pools["asteroid"].add(t_str)
                        else: tex_pools["barren"].add(t_str)

final_pools = {k: sorted(list(v)) for k, v in tex_pools.items()}
def get_safe_tex(pref, fb):
    if final_pools[pref]: return random.choice(final_pools[pref])
    for f in fb:
        if final_pools[f]: return random.choice(final_pools[f])
    a = [t for p in final_pools.values() for t in p]
    return random.choice(a) if a else "asteroid.*"
def sample_kroupa_mass():
    u = random.random()
    if u < 0.73: return 0.08 + math.pow(random.random(), 1.0 / 0.7) * (0.45 - 0.08)
    elif u < 0.93: return 0.45 + math.pow(random.random(), 1.0 / 1.3) * (1.2 - 0.45)
    elif u < 0.99: return 1.2 + math.pow(random.random(), 1.0 / 2.3) * (8.0 - 1.2)
    else: return 8.0 + math.pow(random.random(), 1.0 / 2.3) * (60.0 - 8.0)

def sample_galactic_coords_for_index(idx, total_systems):
    ra = random.uniform(0.0, 360.0)
    dec = math.degrees(math.asin(random.uniform(-1.0, 1.0)))
    fraction = (idx + 1) / float(total_systems)
    dist_ly = 4.0 + math.pow(fraction, 1.2) * 65000.0
    return ra, dec, dist_ly

def calc_star(mass, star_seed):
    if star_seed < 0.0001:
        rad = random.uniform(2150.0, 3200.0)
        lum = math.pow(mass, 3.5) * random.uniform(1000.0, 5000.0)
        temp = random.uniform(3000.0, 4200.0) if random.random() < 0.70 else random.uniform(25000.0, 45000.0)
        spec_str = ("M" if temp < 5000 else "O") + f"{random.randint(0,9)}Ia+"
        return rad, lum, temp, spec_str, 4.83 - 2.5 * math.log10(max(lum, 1e-10)), ""

    if star_seed < 0.004: return (3.0 * mass) / 696340.0, 1e-10, 0, "X", 20.0, ""
    elif star_seed < 0.010: return 10.0 / 696340.0, 0.0001, 2000000, "Q", 18.0, ""
    elif star_seed < 0.020: return 10.0 / 696340.0, 0.0001, 1000000, "Q", 15.0, ""
    elif star_seed < 0.030: return 12.0 / 696340.0, 0.0001, 800000, "Q", 15.0, ""
    elif star_seed < 0.040: return 0.01 * math.pow(mass, -1/3), 1e-12, random.uniform(5, 100), "BlackDwarf", 30.0, ""
    elif star_seed < 0.100:
        lum = random.uniform(0.0001, 0.01)
        return 0.01 * math.pow(mass, -1/3), lum, random.uniform(8000, 40000), "DA", 4.83 - 2.5 * math.log10(max(lum, 1e-10)), ""

    rad, lum = math.pow(mass, 0.8), math.pow(mass, 3.5)
    temp = 5778 * math.pow(lum / math.pow(rad, 2), 0.25)
    
    if temp > 30000: spec, bt, st = "O", 30000, 1000
    elif temp > 10000: spec, bt, st = "B", 10000, 2000
    elif temp > 7500: spec, bt, st = "A", 7500, 250
    elif temp > 6000: spec, bt, st = "F", 6000, 150
    elif temp > 5200: spec, bt, st = "G", 5200, 80
    elif temp > 3700: spec, bt, st = "K", 3700, 150
    else: spec, bt, st = "M", 2000, 170
    spec_str = f"{spec}{max(0, min(9, int(9 - (temp - bt) / st)))}V"

    is_blue = (temp >= 10000.0 or spec in ["O", "B"])
    is_red = (temp <= 5000.0 or spec in ["K", "M"])

    if is_red and mass > 0.6 and random.random() < 0.15:
        rad *= random.uniform(10.0, 800.0)
        lum *= random.uniform(50.0, 40000.0)
        temp = 5778 * math.pow(lum / math.pow(rad, 2), 0.25)
        spec_str = ("M" if temp < 3700 else "K") + f"{random.randint(0,9)}" + ("Ia" if rad > 500 else ("I" if rad > 100 else "III"))
    elif is_blue and mass > 8.0 and random.random() < 0.25:
        rad *= random.uniform(5.0, 200.0)
        lum *= random.uniform(100.0, 50000.0)
        temp = 5778 * math.pow(lum / math.pow(rad, 2), 0.25)
        spec_str = ("O" if temp > 30000 else "B") + f"{random.randint(0,9)}" + ("Ia" if rad > 150 else ("I" if rad > 50 else "III"))

    mesh_name = ""

    return rad, lum, temp, spec_str, 4.83 - 2.5 * math.log10(max(lum, 1e-10)), mesh_name

def calculate_holman_wiegert_s_type(m1, m2, a_bin, e_binary):
    q = m2 / (m1 + m2)
    e = e_binary
    c = [0.464, -0.380, -0.631, 0.586, 0.150, -0.198, -0.061]
    a_crit = a_bin * (c[0] + c[1]*q + c[2]*e + c[3]*q*e + c[4]*(q**2) + c[5]*(e**2) + c[6]*(q**2)*(e**2))
    return max(0.01, a_crit)

def calculate_holman_wiegert_p_type(m1, m2, a_bin, e_binary):
    q = m2 / (m1 + m2)
    e = e_binary
    c = [1.60, 5.10, -1.16, 4.12, 5.04, -4.61, -5.38]
    a_crit = a_bin * (c[0] + c[1]*e + c[2]*(e**2) + c[3]*q + c[4]*q*e + c[5]*(q**2) + c[6]*(q**2)*(e**2))
    return max(a_bin * 2.0, a_crit)

def calculate_jeans_atmosphere(mass_kg, radius_m, temp_k, f_atm_initial, sma_au=1.0, star_lum=1.0, cat="rocky", is_young_star=False):
    if is_young_star and cat not in ["gas_giant", "brown_dwarf"]:
        f_atm_initial *= 0.05

    if cat in ["gas_giant", "hot_jupiter", "brown_dwarf", "super_puff"]:
        v_esc = math.sqrt(2 * G * mass_kg / radius_m)
        H = (K_B * temp_k) / (2.2 * M_H * (G * mass_kg / (radius_m**2)))
        vis_height_km = max(80.0, min(1200.0, (H * 8.0) / 1000.0))
        ray = [0.0015, 0.0028, 0.0065]
        absrp = [0.0010, 0.0005, 0.0001] if temp_k < 400 else [0.0050, 0.0020, 0.0005]
        return True, vis_height_km, ray, vis_height_km * 0.25, absrp, 15.0, temp_k

    v_esc = math.sqrt(2 * G * mass_kg / radius_m) if radius_m > 0 else 0
    solar_wind_factor = math.sqrt(max(0.001, star_lum)) / max(0.01, sma_au**2)
    
    mu_candidates = [44.0, 28.0, 18.0, 2.2]
    retained_mu = None
    esc_ratio = 0
    
    for mu in mu_candidates:
        v_th = math.sqrt((3.0 * K_B * temp_k) / (mu * M_H))
        ratio = v_esc / max(1e-5, v_th)
        if ratio >= 5.0:
            retained_mu = mu
            esc_ratio = ratio
            break
            
    if not retained_mu or esc_ratio < 5.0 or f_atm_initial < 1e-6:
        return False, 0, (0,0,0), 0, (0,0,0), 0, temp_k

    retention_factor = min(1.0, max(0.01, (esc_ratio - 5.0) / 10.0))
    retention_factor /= max(1.0, solar_wind_factor * 0.1)
    if retention_factor < 0.02:
        return False, 0, (0,0,0), 0, (0,0,0), 0, temp_k

    gravity = G * mass_kg / (radius_m**2)
    P_0 = (f_atm_initial * retention_factor * mass_kg * gravity) / (4.0 * math.pi * radius_m**2)
    if P_0 < 50.0:
        return False, 0, (0,0,0), 0, (0,0,0), 0, temp_k

    P_ratio = P_0 / 101325.0
    greenhouse_boost = 1.0
    if retained_mu == 44.0:
        greenhouse_boost += 0.25 * math.log10(max(1.0, P_ratio * 10.0))
    elif retained_mu == 18.0:
        greenhouse_boost += 0.15 * math.log10(max(1.0, P_ratio * 5.0))
    
    t_surf = temp_k * min(3.2, greenhouse_boost)

    H = (K_B * t_surf) / (retained_mu * M_H * gravity)
    if P_ratio < 0.05:
        vis_height_km = max(4.0, min(25.0, (H * math.log(1.0 + P_ratio * 100.0)) / 1000.0))
        scat_scale = 0.0003 * (P_ratio / 0.05)
        ray = [scat_scale * 0.8, scat_scale * 1.5, scat_scale * 3.5]
        absrp = [0.0, 0.0, 0.0]
        mie_sh = vis_height_km * 0.1
    elif P_ratio < 2.5:
        vis_height_km = max(20.0, min(90.0, (H * math.log(max(1.1, P_ratio * 15.0))) / 1000.0))
        scat_scale = 0.0012 * math.sqrt(P_ratio)
        ray = [scat_scale * random.uniform(0.7, 1.1), scat_scale * random.uniform(1.2, 1.8), scat_scale * random.uniform(3.0, 5.0)]
        absrp = [scat_scale * 0.05, scat_scale * 0.02, 0.0]
        mie_sh = vis_height_km * 0.2
    else:
        vis_height_km = max(80.0, min(350.0, (H * math.log(max(1.1, P_ratio * 5.0))) / 1000.0))
        scat_scale = 0.0035 * min(3.0, math.log10(P_ratio))
        ray = [scat_scale * random.uniform(0.4, 0.7), scat_scale * random.uniform(1.0, 1.6), scat_scale * random.uniform(2.2, 3.5)]
        absrp = [scat_scale * 0.4, scat_scale * 0.25, scat_scale * 0.1]
        mie_sh = vis_height_km * 0.3

    c_speed = math.sqrt(t_surf) * random.uniform(1.0, 6.0)
    return True, vis_height_km, ray, mie_sh, absrp, c_speed, t_surf

def calculate_ring_color(temp_k, sma_au, star_temp):
    if temp_k > 350.0:
        base_r = random.uniform(0.45, 0.65)
        base_g = random.uniform(0.30, 0.45)
        base_b = random.uniform(0.20, 0.35)
    elif temp_k > 150.0:
        base_r = random.uniform(0.65, 0.85)
        base_g = random.uniform(0.55, 0.75)
        base_b = random.uniform(0.40, 0.60)
    elif temp_k > 60.0:
        base_r = random.uniform(0.85, 0.98)
        base_g = random.uniform(0.85, 0.98)
        base_b = random.uniform(0.82, 0.95)
    else:
        if random.random() < 0.60:
            base_r = random.uniform(0.50, 0.70)
            base_g = random.uniform(0.70, 0.88)
            base_b = random.uniform(0.85, 0.99)
        else:
            base_r = random.uniform(0.75, 0.90)
            base_g = random.uniform(0.40, 0.60)
            base_b = random.uniform(0.30, 0.45)

    if star_temp < 3700.0:
        st_r, st_g, st_b = 1.15, 0.85, 0.65
    elif star_temp < 5200.0:
        st_r, st_g, st_b = 1.05, 0.95, 0.85
    elif star_temp > 10000.0:
        st_r, st_g, st_b = 0.80, 0.92, 1.20
    else:
        st_r, st_g, st_b = 1.00, 1.00, 1.00

    flux_factor = min(1.0, max(0.20, 1.0 / math.sqrt(max(0.1, sma_au))))

    r_final = max(0.05, min(1.0, base_r * st_r * flux_factor))
    g_final = max(0.05, min(1.0, base_g * st_g * flux_factor))
    b_final = max(0.05, min(1.0, base_b * st_b * flux_factor))

    return f"[ {r_final:.3f} {g_final:.3f} {b_final:.3f} ]"

def format_ssc_string(p):
    if p["cat"] in ["minor", "vesta_like"]: den, g_alb = random.uniform(2.5, 3.8), 0.20
    elif p["cat"] in ["stretched_dwarf", "dwarf_planet"]: den, g_alb = random.uniform(1.5, 3.0), 0.60
    elif p["cat"] in ["gas_giant", "hot_jupiter", "brown_dwarf"]: den, g_alb = (random.uniform(0.15, 0.5) if p.get("e") else random.uniform(0.5, 1.5)), 0.45
    elif p["cat"] == "super_puff": den, g_alb = random.uniform(0.05, 0.15), 0.30
    elif p["cat"] in ["ice_giant", "mini_neptune"]: den, g_alb = random.uniform(1.2, 1.8), 0.55
    elif p["cat"] == "desert": den, g_alb = random.uniform(3.5, 4.5), 0.25
    elif p["cat"] in ["carbon", "pulsar_planet"]: den, g_alb = random.uniform(5.0, 6.5), 0.08
    elif p["cat"] == "ocean": den, g_alb = random.uniform(3.0, 4.5), 0.35
    elif p["cat"] == "hycean": den, g_alb = random.uniform(1.8, 2.8), 0.40
    elif p["cat"] == "ice_planet": den, g_alb = random.uniform(1.5, 3.0), 0.75
    elif p["cat"] == "iron": den, g_alb = random.uniform(7.0, 10.0), 0.10
    elif p["cat"] == "chthonian": den, g_alb = random.uniform(6.0, 8.5), 0.12
    elif p["cat"] == "lava": den, g_alb = random.uniform(5.5, 8.0), 0.15
    elif p["cat"] == "super_earth": den, g_alb = random.uniform(4.5, 6.5), 0.30
    else: den, g_alb = random.uniform(4.0, 6.0), 0.20
    
    rm = (p["m"] * (5.51 / den))**(1/3) * 6371000.0
    mass_kg = p["m"] * M_EARTH_KG
    
    p_breakup_sec = 2.0 * math.pi * math.sqrt(rm**3 / (G * mass_kg))
    p_breakup_hrs = p_breakup_sec / 3600.0
    
    if p.get("tidally_locked"):
        rot_hrs = p["p"] * 365.25 * 24.0
    else:
        min_spin_hrs = max(2.5 if p["cat"] in ["gas_giant", "hot_jupiter", "brown_dwarf", "super_puff"] else 1.8, p_breakup_hrs * 1.25)
        rot_hrs = max(p.get("rot", 10.0), min_spin_hrs)

    p["rot"] = rot_hrs
    rot_sec = rot_hrs * 3600.0

    r_km_base = rm / 1000.0
    p["max_radius_km"] = r_km_base

    omega = (2.0 * math.pi) / rot_sec
    q_rot = (omega**2 * rm**3) / (G * mass_kg)
    f_rot = min(0.45, 0.5 * q_rot)

    sma_m = p["sma"] * AU_M
    star_m_kg = p["lm"] * M_SUN_KG
    h_tidal = (3.0 * star_m_kg * rm**4) / (mass_kg * sma_m**3) if sma_m > 0 else 0
    f_tidal = min(0.35, h_tidal / rm)

    if f_rot > 0.01 or f_tidal > 0.01:
        a_axis = r_km_base * (1.0 + f_tidal + f_rot * 0.5)
        b_axis = r_km_base * (1.0 + f_rot * 0.25)
        c_axis = max(r_km_base * 0.52, r_km_base * (1.0 - f_rot))
        p["semiaxes"] = [a_axis, b_axis, c_axis]
        p["max_radius_km"] = max(a_axis, b_axis, c_axis)
    
    if p["cat"] == "minor" or p.get("use_mesh"): tex = "asteroid.*"
    elif p["cat"] in ["stretched_dwarf", "ice_planet"]: tex = get_safe_tex("icy_rocky", ["barren"])
    elif p["cat"] in ["vesta_like", "dwarf_planet"]: tex = get_safe_tex("barren", ["icy_rocky", "asteroid"])
    elif p["cat"] == "brown_dwarf": tex = get_safe_tex("hot_gas", ["gas_giant"])
    elif p["cat"] == "super_puff": tex = get_safe_tex("hot_gas", ["gas_giant"])
    elif p["cat"] in ["ice_giant", "mini_neptune"]: tex = get_safe_tex("cold_gas", ["gas_giant", "icy_rocky"])
    elif p["cat"] == "ocean": tex = get_safe_tex("terran", ["icy_rocky", "barren"])
    elif p["cat"] == "hycean": tex = get_safe_tex("terran", ["hot_gas", "gas_giant"])
    elif p["cat"] == "desert": tex = get_safe_tex("barren", ["terran", "hot_rocky"])
    elif p["cat"] in ["carbon", "pulsar_planet"]: tex = get_safe_tex("barren", ["icy_rocky", "asteroid"])
    elif p["cat"] in ["lava", "chthonian", "iron"]: tex = get_safe_tex("hot_rocky", ["barren"])
    elif p["cat"] == "super_earth": tex = get_safe_tex("terran", ["barren", "icy_rocky"]) if 240<=p["t"]<=315 else (get_safe_tex("hot_rocky", ["barren"]) if p["t"]>=811 else get_safe_tex("barren", ["icy_rocky"]))
    elif p["cat"] in ["gas_giant", "hot_jupiter"]: tex = get_safe_tex("hot_gas", ["gas_giant"]) if p["t"]>=811.0 else (get_safe_tex("cold_gas", ["gas_giant"]) if p["t"]<=150 else get_safe_tex("gas_giant", ["cold_gas", "hot_gas"]))
    else: tex = get_safe_tex("hot_rocky", ["barren"]) if p["t"]>=811.0 else (get_safe_tex("icy_rocky", ["barren"]) if p["t"]<=150 else (get_safe_tex("terran", ["barren", "icy_rocky"]) if 240<=p["t"]<=315 else get_safe_tex("barren", ["icy_rocky", "hot_rocky"])))
    
    bt = tex.split('.')[0].lower()
    
    out = f'\n"{p["name_long"]}" "{p["parent_short"]}"\n{{\n    Class "{p["c"]}"\n    Texture "{tex}"\n'
    out += f'    Color [ {random.uniform(0.8, 1.0):.4f} {random.uniform(0.8, 1.0):.4f} {random.uniform(0.8, 1.0):.4f} ]\n'
    
    if learned_traits["albedo"] and p["cat"] not in ["brown_dwarf", "gas_giant", "hot_jupiter", "super_puff"]: out += f'    Albedo {random.choice(learned_traits["albedo"]):.2f}\n'
    out += f'    GeomAlbedo {g_alb:.2f}\n    BondAlbedo {g_alb * 0.8:.2f}\n'
    if p["cat"] in ["rocky", "desert", "minor", "iron", "carbon", "ice_planet", "super_earth", "chthonian", "lava", "pulsar_planet", "vesta_like", "stretched_dwarf"]: out += f'    LunarLambert {random.uniform(0.3, 0.9):.2f}\n'

    if p.get("use_mesh") or p["cat"] in ["minor", "vesta_like"]: out += '    Mesh "roughsphere.cms"\n'
    
    if p.get("semiaxes"):
        sa = p["semiaxes"]
        out += f'    SemiAxes [ {sa[0]:.1f} {sa[1]:.1f} {sa[2]:.1f} ]\n'
    else:
        out += f'    Radius {rm/1000.0:.1f}\n'
        if f_rot > 0.005 and not p.get("tidally_locked"): out += f'    Oblateness {min(0.48, f_rot):.3f}\n'

    out += f'    Mass<kg> {mass_kg:.5e}\n'
    
    if p.get("has_rings"):
        star_t = p.get("star_temp", 5778.0)
        ring_color_vec = calculate_ring_color(p["t"], p["sma"], star_t)
        out += f'    Rings {{\n        Inner {p["ring_inner"]:.1f}\n        Outer {p["ring_outer"]:.1f}\n        Texture "{p["ring_tex"]}"\n        Color {ring_color_vec}\n    }}\n'

    if p["t"] >= 811.0 and p["cat"] in ["rocky", "lava", "iron", "chthonian", "hot_jupiter"]:
        if maps["night"].get(bt): out += f'    NightTexture "{maps["night"][bt]}"\n'
    
    sma_val = p.get("sma_au_real", p["sma"])
    lum_val = p.get("lm", 1.0)
    is_young = p.get("is_young_star", False)
    has_atm, h_km, ray, mie_sh, absrp, c_spd, t_surf = calculate_jeans_atmosphere(mass_kg, rm, max(p["t"], 10.0), p.get("f_atm", 1e-6), sma_au=sma_val, star_lum=lum_val, cat=p["cat"], is_young_star=is_young)
    p["t"] = t_surf

    if has_atm:
        _refract_lines = ''
        _mie_coeff = 0.0
        _mie_hg = 0.76
        _mie_sh_km = 0.0
        _cloud_lines = ''
        if p["cat"] != "moon":
            _surf_g = G * mass_kg / (rm * rm) if rm > 0 else 9.81
            _is_giant = p["cat"] in ["gas_giant", "hot_jupiter", "ice_giant", "mini_neptune", "brown_dwarf", "super_puff"]
            _is_icy = p["cat"] in ["ice_planet", "ocean", "hycean"]
            if _is_giant:
                _mu_amu = 2.2
                _gd = 1.47e-3
                _P_s = 1.0e5
            elif _is_icy:
                _mu_amu = 18.0
                _gd = 3.34e-4
                _P_s = p.get("f_atm", 1e-6) * mass_kg * _surf_g / (4 * math.pi * max(rm, 1)**2)
            else:
                _mu_amu = 28.0
                _gd = 2.3e-4
                _P_s = p.get("f_atm", 1e-6) * mass_kg * _surf_g / (4 * math.pi * max(rm, 1)**2)
            _P_s = max(0.1, min(1e6, _P_s))
            _m_mol = _mu_amu * M_H
            _H_m = K_B * t_surf / (_m_mol * _surf_g) if _surf_g > 0 else 8000.0
            _H_km = _H_m / 1000.0
            _n_s = _P_s / (K_B * t_surf) if t_surf > 0 else 1e25
            _refractivity = max(1e-7, min(0.002, _gd * _n_s * _m_mol))
            _refraction_scale_km = max(1.0, min(2000.0, _H_km * 1.4))
            _rad_km = rm / 1000.0
            _duct_denom = (_rad_km / _refraction_scale_km - 1.0) if _refraction_scale_km > 0 else 0.0
            if _duct_denom > 0 and _refractivity * _duct_denom >= 0.85:
                _refractivity = max(1e-7, 0.85 / _duct_denom)
            _refract_lines = f'        Refractivity {_refractivity:.6f}\n        RefractionScaleHeight {_refraction_scale_km:.2f}\n        RayleighScaleHeight {_H_km:.2f}\n'
            _mie_coeff = max(0.003, min(0.025, 0.01 * math.sqrt(max(0.2, _P_s / 101325.0))))
            _mie_hg = random.uniform(0.7, 0.82)
            _mie_sh_km = _H_km * 0.14
            if maps.get('cloud'):
                _cloud_tex = random.choice(list(maps['cloud'].values()))
                _cloud_height = max(1.0, min(30.0, _H_km * 0.8))
                _cloud_lines = f'        CloudHeight {_cloud_height:.1f}\n        CloudMap "{_cloud_tex}"\n        CloudShadowDepth 1.0\n'
        out += f'    Atmosphere\n    {{\n        Height {h_km:.1f}\n        Rayleigh [ {ray[0]:.5f} {ray[1]:.5f} {ray[2]:.5f} ]\n        Mie {_mie_coeff:.5f}\n        MieHGAnisotropy {_mie_hg:.2f}\n        MieScaleHeight {_mie_sh_km:.2f}\n        Absorption [ {absrp[0]:.5f} {absrp[1]:.5f} {absrp[2]:.5f} ]\n{_refract_lines}{_cloud_lines}    }}\n'
        
    out += f'    OrbitFrame\n    {{\n        EquatorJ2000 {{ Center "{p["parent_short"]}" }}\n    }}\n'
    out += f'    EllipticalOrbit\n    {{\n        Period {p["p"]:.6f}\n        SemiMajorAxis {p["sma"]:.6f}\n        Eccentricity {p["ecc"]:.4f}\n        Inclination {p["inc"]:.4f}\n        AscendingNode {p["asc"]:.4f}\n        ArgOfPericenter {p["arg"]:.4f}\n        MeanAnomaly {p["mean"]:.4f}\n    }}\n'
    out += f'    BodyFrame {{ EquatorJ2000 {{}} }}\n'
    
    tilt_val = 0.0000 if p.get("tidally_locked") else p["axial_tilt"]
    
    out += f'    RotationPeriod {rot_hrs:.6f}\n'
    out += f'    UniformRotation\n    {{\n        Period {rot_hrs:.6f}\n        Inclination {tilt_val:.4f}\n        AscendingNode {random.uniform(0, 360):.2f}\n        MeridianAngle {random.uniform(0, 360):.2f}\n    }}\n}}\n'
    return out
MAX_BINARY_SMA_AU = 1.5 * LY_TO_AU
RESONANT_RATIOS = [2.0/1.0, 3.0/2.0, 5.0/3.0, 4.0/3.0, 5.0/4.0]

STAR_ROTATION_ZONES_HOURS = {
    ("O", "V"): (48.0, 360.0),
    ("B", "V"): (24.0, 240.0),
    ("A", "V"): (12.0, 120.0),
    ("F", "V"): (48.0, 360.0),
    ("G", "V"): (360.0, 840.0),
    ("K", "V"): (480.0, 1200.0),
    ("M", "V"): (720.0, 1920.0),
    ("O", "GIANT"): (120.0, 720.0),
    ("B", "GIANT"): (120.0, 720.0),
    ("A", "GIANT"): (240.0, 1440.0),
    ("F", "GIANT"): (360.0, 2400.0),
    ("G", "GIANT"): (720.0, 4800.0),
    ("K", "GIANT"): (960.0, 9600.0),
    ("M", "GIANT"): (1200.0, 14400.0),
    "Q":          (0.00005, 0.01),
    "BlackDwarf": (24.0, 240.0),
    "DA":         (6.0, 120.0),
    "X":          (24.0, 240.0),
}

def star_rotation_hours(spec_str):
    if spec_str in STAR_ROTATION_ZONES_HOURS:
        lo, hi = STAR_ROTATION_ZONES_HOURS[spec_str]
        return random.uniform(lo, hi)
    letter = spec_str[0] if spec_str else "G"
    if spec_str.endswith("V"):
        lum = "V"
    elif spec_str.endswith("Ia+") or spec_str.endswith("Ia") or spec_str.endswith("III") or spec_str.endswith("I"):
        lum = "GIANT"
    else:
        lum = "V"
    key = (letter, lum)
    if key in STAR_ROTATION_ZONES_HOURS:
        lo, hi = STAR_ROTATION_ZONES_HOURS[key]
        return random.uniform(lo, hi)
    lo, hi = STAR_ROTATION_ZONES_HOURS[("G", "V")]
    return random.uniform(lo, hi)


def write_stc_star(stc, star_name, long_name, parent_bary, ra_s, rb_s, sa, mga, ta, mesh_file, orbit_data, is_single, ra, dec, dist_ly):
    mesh_str = f'    Mesh "{mesh_file}"\n' if mesh_file else ''
    rot_period = star_rotation_hours(sa)
    stc.write(f'"{star_name}:{long_name}"\n{{\n')
    if is_single:
        stc.write(f'    RA {ra:.8f}\n    Dec {dec:.8f}\n    Distance {dist_ly:.4f}\n')
    else:
        stc.write(f'    OrbitBarycenter "{parent_bary}"\n')
    if ra_s < 0.001:
        _rad_line = f'Radius<km> {ra_s * 696340.0:.3f}'
    else:
        _rad_line = f'Radius<rS> {ra_s:.3f}'
    stc.write(f'{mesh_str}    {_rad_line}\n    SpectralType "{sa}"\n    AbsMag {mga:.3f}\n    Temperature {int(ta)}\n')
    if not is_single and orbit_data:
        stc.write(f'    EllipticalOrbit {{\n        Period {orbit_data["p"]:.6f}\n        SemiMajorAxis {orbit_data["sma"]:.6f}\n        Eccentricity {orbit_data["ecc"]:.4f}\n        Inclination {orbit_data["inc"]:.4f}\n        AscendingNode {orbit_data["asc"]:.4f}\n        ArgOfPericenter {orbit_data["arg"]:.4f}\n        MeanAnomaly {orbit_data["mean"]:.4f}\n    }}\n')
    stc.write(f'    UniformRotation {{\n        Period {rot_period:.5f}\n    }}\n}}\n\n')

def sample_bary_sma(m_total, min_sma_au=0.05):
    raw_sma = math.exp(random.uniform(math.log(min_sma_au), math.log(MAX_BINARY_SMA_AU)))
    return min(MAX_BINARY_SMA_AU, max(min_sma_au, raw_sma))

def select_ring_texture_by_temperature(t_ring_k, c_cat):
    if t_ring_k < 170.0: return "saturn-rings.*"
    elif t_ring_k < 350.0: return random.choice(["uranus-rings.*", "neptune-rings.*"])
    else: return random.choice(["quaoar-rings.*", "neptune-rings.*"])

def generate_system_data(i):
    ra, dec, dist_ly = sample_galactic_coords_for_index(i, TOTAL_SYSTEMS)
    
    mult_roll = random.random()
    if mult_roll < 0.55: n_stars = 1
    elif mult_roll < 0.88: n_stars = 2
    elif mult_roll < 0.96: n_stars = 3
    elif mult_roll < 0.99: n_stars = 4
    else: n_stars = 5

    fe_h = random.gauss(0.0, 0.22)
    stars = []
    for s_i in range(n_stars):
        sm = sample_kroupa_mass()
        rad_s, lu_s, t_s, sa_s, mg_s, mesh_s = calc_star(sm, random.random())
        stars.append({"id": chr(65+s_i), "m": sm, "r": rad_s, "lu": lu_s, "t": t_s, "sa": sa_s, "mg": mg_s, "mesh": mesh_s})

    is_giant_star = any(s["mg"] < -2.0 or s["r"] >= 15.0 or "O" in s["sa"] or "B" in s["sa"] for s in stars)
    if is_giant_star and dist_ly < 100.0:
        dist_ly = random.uniform(100.0, 500.0)

    return {"dist": dist_ly, "ra": ra, "dec": dec, "is_rogue": False, "n_stars": n_stars, "stars": stars, "fe_h": fe_h}

all_systems = [generate_system_data(i) for i in range(TOTAL_SYSTEMS)]
all_systems.sort(key=lambda x: x["dist"])
with open(stc_path, "w") as stc, open(ssc_path, "w") as ssc:
    for i, sys_data in enumerate(all_systems):
        sk, sp = f"FKE-{START_SURVEY_ID+i}", f"FKE-S{START_SURVEY_ID+i}"
        sb, sbf = f"{sk} Barycenter", f"{sk} Barycenter:{sp} Barycenter"
        ra, dec, dist = sys_data["ra"], sys_data["dec"], sys_data["dist"]
        fe_h = sys_data.get("fe_h", 0.0)
        raw_planets = []
        is_first_system = (i == 0)

        n_stars, stars = sys_data["n_stars"], sys_data["stars"]
        binary_sma_au, binary_ecc = 50.0, 0.1
        a_crit_p_type = 9999.0
        
        if n_stars > 1:
            stc.write(f'Barycenter "{sbf}"\n{{\n    RA {ra:.8f}\n    Dec {dec:.8f}\n    Distance {dist:.4f}\n}}\n\n')

        star_bodies = []
        if n_stars == 1:
            s0 = stars[0]
            write_stc_star(stc, f"{sk} A", f"{sp} A", "", s0["r"], 0, s0["sa"], s0["mg"], s0["t"], s0["mesh"], None, True, ra, dec, dist)
            star_bodies.append({"name": "A", "m": s0["m"], "lu": s0["lu"], "t": s0["t"], "r": s0["r"], "sa": s0["sa"], "a_crit": 99999.0})
        elif n_stars == 2:
            s0, s1 = stars[0], stars[1]
            binary_ecc = random.uniform(0.05, 0.4)
            _min_sep_au = (s0["r"] + s1["r"]) * RSUN_TO_AU * 1.2 / max(1.0 - binary_ecc, 0.5)
            binary_sma_au = sample_bary_sma(s0["m"] + s1["m"], min_sma_au=_min_sep_au)
            per = math.sqrt(binary_sma_au**3 / (s0["m"] + s1["m"]))
            inc, asc, arg, mean = random.uniform(0, 180), random.uniform(0,360), random.uniform(0,360), random.uniform(0,360)
            o0 = {"p": per, "sma": binary_sma_au * (s1["m"] / (s0["m"] + s1["m"])), "ecc": binary_ecc, "inc": inc, "asc": asc, "arg": arg, "mean": mean}
            o1 = {"p": per, "sma": binary_sma_au * (s0["m"] / (s0["m"] + s1["m"])), "ecc": binary_ecc, "inc": inc, "asc": asc, "arg": (arg + 180)%360, "mean": mean}
            write_stc_star(stc, f"{sk} A", f"{sp} A", sb, s0["r"], 0, s0["sa"], s0["mg"], s0["t"], s0["mesh"], o0, False, ra, dec, dist)
            write_stc_star(stc, f"{sk} B", f"{sp} B", sb, s1["r"], 0, s1["sa"], s1["mg"], s1["t"], s1["mesh"], o1, False, ra, dec, dist)
            
            a_crit_s0 = calculate_holman_wiegert_s_type(s0["m"], s1["m"], binary_sma_au, binary_ecc)
            a_crit_s1 = calculate_holman_wiegert_s_type(s1["m"], s0["m"], binary_sma_au, binary_ecc)
            a_crit_p_type = calculate_holman_wiegert_p_type(s0["m"], s1["m"], binary_sma_au, binary_ecc)
            
            star_bodies.extend([{"name": "A", "m": s0["m"], "lu": s0["lu"], "t": s0["t"], "r": s0["r"], "sa": s0["sa"], "a_crit": a_crit_s0}, {"name": "B", "m": s1["m"], "lu": s1["lu"], "t": s1["t"], "r": s1["r"], "sa": s1["sa"], "a_crit": a_crit_s1}])

            if random.random() < (0.9 if binary_sma_au < 0.1 else (0.7 if binary_sma_au < 1.0 else 0.5)):
                _p_n = random.randint(1, 4)
                _p_lm = s0["m"] + s1["m"]
                _p_lt = max(s0["t"], s1["t"])
                _p_lr = s0["r"] + s1["r"]
                _p_min = a_crit_p_type * 1.5
                _p_max = min(_p_min * 50.0, 10000.0)
                _p_sma = _p_min * random.uniform(1.0, 1.5)
                for _p_i in range(_p_n):
                    if _p_sma > _p_max:
                        break
                    _p_res = random.choice(RESONANT_RATIOS)
                    _p_next = _p_sma * math.pow(_p_res, 2.0/3.0) * random.uniform(0.96, 1.04)
                    if _p_next > _p_max:
                        break
                    _p_sma = _p_next
                    _pr = random.random()
                    if _p_sma > 50.0:
                        if _pr < 0.15: _pc, _pcat, _pm = "gas_giant", "planet", random.uniform(100.0, 1500.0)
                        elif _pr < 0.35: _pc, _pcat, _pm = "ice_giant", "planet", random.uniform(10.0, 40.0)
                        elif _pr < 0.70: _pc, _pcat, _pm = "dwarf_planet", "planet", random.uniform(0.001, 0.5)
                        else: _pc, _pcat, _pm = "ice_planet", "planet", random.uniform(0.1, 5.0)
                    else:
                        if _pr < 0.30: _pc, _pcat, _pm = "ice_giant", "planet", random.uniform(10.0, 50.0)
                        elif _pr < 0.70: _pc, _pcat, _pm = "ice_planet", "planet", random.uniform(0.1, 5.0)
                        else: _pc, _pcat, _pm = "rocky", "planet", random.uniform(0.1, 3.0)
                    _p_f_atm = random.uniform(0.01, 0.2) if _pc in ["gas_giant", "brown_dwarf"] else math.pow(10, random.uniform(-6, -1))
                    _p_orb = math.sqrt(_p_sma**3 / max(0.1, _p_lm))
                    _p_ecc = min(0.5, abs(random.gauss(0.10, 0.08)))
                    _p_locked = (_p_sma <= 0.15 and _p_lm <= 1.0) or (_p_sma <= 0.05)
                    _p_young = ("O" in s0["sa"] or "B" in s0["sa"] or "O" in s1["sa"] or "B" in s1["sa"] or _p_lm > 8.0)
                    raw_planets.append({"h": "Barycenter", "c": _pcat, "cat": _pc, "m": _pm, "sma": _p_sma, "ecc": _p_ecc, "e": False, "p": _p_orb, "lm": _p_lm, "rot": random.uniform(10.0, 48.0), "t": _p_lt * math.sqrt((_p_lr * RSUN_TO_AU) / (2.0 * _p_sma)), "f_atm": _p_f_atm, "is_rogue": False, "inc": abs(random.gauss(0, 5.0)), "asc": random.uniform(0, 360), "arg": random.uniform(0, 360), "mean": random.uniform(0, 360), "axial_tilt": abs(random.gauss(23.5, 25.0)) % 180.0, "tidally_locked": _p_locked, "is_young_star": _p_young, "star_temp": _p_lt})
        elif n_stars >= 3:
            _total_mass = sum(s["m"] for s in stars)
            _a_scale = sample_bary_sma(_total_mass)
            _binary_ecc = random.uniform(0.05, 0.4)
            _inc = random.uniform(0, 180)
            _asc = random.uniform(0, 360)
            _per = math.sqrt(_a_scale**3 / _total_mass)
            for _idx, _s in enumerate(stars):
                _sma_i = _a_scale * (_total_mass - _s["m"]) / _total_mass
                _mean_i = (360.0 * _idx / n_stars + random.uniform(-30, 30)) % 360
                _arg_i = (360.0 * _idx / n_stars + 180.0 * (_idx % 2)) % 360
                _o = {"p": _per, "sma": _sma_i, "ecc": _binary_ecc, "inc": _inc, "asc": _asc, "arg": _arg_i, "mean": _mean_i}
                _letter = chr(65 + _idx)
                write_stc_star(stc, f"{sk} {_letter}", f"{sp} {_letter}", sb, _s["r"], 0, _s["sa"], _s["mg"], _s["t"], _s["mesh"], _o, False, ra, dec, dist)
                _a_crit_i = calculate_holman_wiegert_s_type(_s["m"], _total_mass - _s["m"], _a_scale, _binary_ecc)
                star_bodies.append({"name": _letter, "m": _s["m"], "lu": _s["lu"], "t": _s["t"], "r": _s["r"], "sa": _s["sa"], "a_crit": _a_crit_i})

        for s_host in star_bodies:
            target_planets = random.randint(4, 16) if is_first_system else random.randint(2, 22)
            h, lm, lt, lr, a_crit = s_host["name"], s_host["m"], s_host["t"], s_host["r"], s_host["a_crit"]
            sf = math.sqrt(max(0.1, lm))
            gas_giant_mult = math.pow(10, fe_h)
            is_young_system = ("O" in s_host["sa"] or "B" in s_host["sa"] or s_host["m"] > 8.0)

            star_hill_bound_au = min(a_crit, 100000.0 * math.pow(lm / 1.0, 1.0/3.0))

            current_sma_au = max(lr * RSUN_TO_AU * 2.0, 0.05 * sf)
            for p_i in range(target_planets):
                if current_sma_au >= star_hill_bound_au: break
                
                res_ratio = random.choice(RESONANT_RATIOS)
                next_sma_au = current_sma_au * math.pow(res_ratio, 2.0/3.0) * random.uniform(0.96, 1.04)
                if next_sma_au >= star_hill_bound_au: break
                
                sma = next_sma_au
                current_sma_au = sma
                r = random.random()
                semiaxes_data, use_mesh_flag, is_e = None, False, False
                
                if sma > 50.0:
                    if r < 0.15: c, pc, m = "gas_giant", "planet", random.uniform(100.0, 1500.0)
                    elif r < 0.35: c, pc, m = "ice_giant", "planet", random.uniform(10.0, 40.0)
                    elif r < 0.70: c, pc, m = "dwarf_planet", "planet", random.uniform(0.001, 0.5)
                    elif r < 0.90: c, pc, m = "stretched_dwarf", "planet", random.uniform(0.0005, 0.1)
                    else: c, pc, m = "minor", "asteroid", random.uniform(1e-6, 0.01)
                else:
                    if r < (0.08 * gas_giant_mult) and not is_young_system: c, pc, m = "gas_giant", "planet", random.uniform(300.0, 3000.0)
                    elif r < 0.25: c, pc, m = "rocky", "planet", random.uniform(0.1, 3.0)
                    elif r < 0.45: c, pc, m = "super_earth", "planet", random.uniform(2.0, 10.0)
                    elif r < 0.65: c, pc, m = "mini_neptune", "planet", random.uniform(5.0, 15.0)
                    elif r < 0.85: c, pc, m = "ice_giant", "planet", random.uniform(10.0, 50.0)
                    else: c, pc, m = "ice_planet", "planet", random.uniform(0.1, 5.0)

                f_atm = random.uniform(0.01, 0.2) if c in ["gas_giant", "brown_dwarf"] else math.pow(10, random.uniform(-6, -1))
                orb_period_yr = math.sqrt(sma**3 / max(0.1, lm))
                is_tidally_locked = (sma <= 0.15 and lm <= 0.60) or (sma <= 0.05)
                
                ecc_val = abs(random.gauss(0.25, 0.20)) if sma > 50.0 else abs(random.gauss(0, 0.03))
                ecc_val = min(0.92, ecc_val)
                
                raw_planets.append({"h": h, "c": pc, "cat": c, "m": m, "sma": sma, "ecc": ecc_val, "e": is_e, "p": orb_period_yr, "lm": lm, "rot": random.uniform(10.0, 48.0), "t": lt*math.sqrt((lr*RSUN_TO_AU)/(2.0*sma)), "f_atm": f_atm, "is_rogue": False, "inc": abs(random.gauss(0, 15.0 if sma > 50.0 else 3.0)), "asc": random.uniform(0, 360), "arg": random.uniform(0, 360), "mean": random.uniform(0, 360), "axial_tilt": abs(random.gauss(23.5, 25.0)) % 180.0, "tidally_locked": is_tidally_locked, "is_young_star": is_young_system, "star_temp": lt})

        planets = sorted(raw_planets, key=lambda x: x["sma"])
        _host_letter_index = {}
        for idx, p in enumerate(planets):
            _hi = _host_letter_index.get(p["h"], 0)
            p["id_char"] = chr(98+_hi)
            _host_letter_index[p["h"]] = _hi + 1
            p_short = f"{sk} {p['h']}-{p['id_char']}"
            star_parent = f"{sk} {p['h']}" if not sys_data["is_rogue"] and 'n_stars' in locals() and n_stars > 1 and p["h"] != "Barycenter" else (sb if p["h"] == "Barycenter" else f"{sk} A")
            
            p["name_short"] = p_short
            p["name_long"] = f"{p_short}:{sp} {p['h']}-{p['id_char']}"
            p["parent_short"] = star_parent
            
            p_den = 1.0 if p["cat"] in ["gas_giant", "hot_jupiter"] else 5.0
            rm_km = (p["m"] * (5.51 / p_den))**(1/3) * 6371.0
            rm_au = rm_km * 1000.0 / AU_M
            R_H_au = p["sma"] * ((p["m"] * MEARTH_TO_MSUN) / (3.0 * max(1e-10, p["lm"])))**(1/3) if p["sma"] > 0.001 else 0

            r_min_au = rm_au * 2.5
            r_max_au = R_H_au * 0.49
            
            if r_max_au > r_min_au:
                stable_range_au = r_max_au - r_min_au
                est_m_mass_mearth = p["m"] * 0.0001
                est_hill_m_au = (stable_range_au / 2.0) * ((est_m_mass_mearth / (3.0 * p["m"]))**(1/3))
                min_spacing_au = max(rm_au * 3.0, est_hill_m_au * 10.0)
                max_allowed_moons = max(0, int(stable_range_au / max(1e-6, min_spacing_au)))
            else:
                max_allowed_moons = 0

            moons = []
            if max_allowed_moons > 0 and (is_first_system or random.random() < 0.65):
                n_moons = max_allowed_moons if is_first_system else random.randint(1, max_allowed_moons)
                current_sma_au = r_min_au
                
                for m_idx in range(n_moons):
                    m_sma_au = random.uniform(current_sma_au, min(r_max_au, current_sma_au + (stable_range_au / max(1, n_moons))))
                    if m_sma_au > r_max_au: break
                    
                    m_sma_km = m_sma_au * AU_M / 1000.0
                    m_mass = p["m"] * random.uniform(1e-6, 1e-3)
                    m_cat = "ice_planet" if p["t"] < 150 else "rocky"
                    
                    moon_short = f"{p_short} {m_idx+1}"
                    parent_path = f"{star_parent}/{p_short}"
                    
                    m_orb_period_yr = math.sqrt(m_sma_au**3 / max(1e-10, p["m"] * MEARTH_TO_MSUN))
                    m_orb_period_days = m_orb_period_yr * 365.25
                    is_moon_locked = (m_sma_km <= rm_km * 15.0)
                    
                    m_obj = {
                        "name_short": moon_short,
                        "name_long": f"{moon_short}:{moon_short.replace(sk, sp)}",
                        "parent_short": parent_path,
                        "c": "moon", "cat": m_cat, "m": m_mass, "sma": m_sma_km,
                        "ecc": abs(random.gauss(0, 0.05)),
                        "p": m_orb_period_days,
                        "t": p["t"], "f_atm": math.pow(10, random.uniform(-7, -2)),
                        "sma_au_real": m_sma_au, "lm": p["lm"],
                        "inc": abs(random.gauss(0, 10.0)), "asc": random.uniform(0,360),
                        "arg": random.uniform(0,360), "mean": random.uniform(0,360),
                        "rot": (m_orb_period_days * 24.0) if is_moon_locked else random.uniform(12.0, 60.0),
                        "axial_tilt": 0.0000 if is_moon_locked else random.uniform(0, 30),
                        "tidally_locked": is_moon_locked, "is_young_star": p.get("is_young_star", False),
                        "star_temp": lt
                    }
                    
                    if m_mass >= 0.005 and random.random() < 0.15:
                        m_rm_km = (m_mass * (5.51 / 3.0))**(1/3) * 6371.0
                        m_obj["has_rings"] = True
                        m_obj["ring_inner"] = m_rm_km * random.uniform(1.05, 1.3)
                        m_obj["ring_outer"] = m_rm_km * random.uniform(1.4, 2.5)
                        m_obj["ring_tex"] = "quaoar-rings.*"
                        
                    moons.append(m_obj)
                    current_sma_au = m_sma_au + max(rm_au * 3.0, (m_sma_au * ((m_mass / (3.0 * p["m"]))**(1/3))) * 10.0)

            p["has_rings"] = False
            
            ring_chance = 0.05 if p["cat"] in ["minor", "vesta_like", "dwarf_planet", "stretched_dwarf"] else 0.45
            if p["sma"] > 0.15 and random.random() < ring_chance:
                t_ring_k = p["t"]
                r_hill_km = R_H_au * AU_M / 1000.0
                eff_max_rm_km = p.get("max_radius_km", rm_km)
                
                if p["cat"] in ["minor", "vesta_like", "dwarf_planet", "stretched_dwarf"]:
                    r_in = eff_max_rm_km * random.uniform(1.10, 1.30)
                    r_out = eff_max_rm_km * random.uniform(1.40, 2.60)
                else:
                    ring_roll = random.random()
                    if (p.get("is_young_star") or p["sma"] > 10.0) and p["m"] >= 200.0 and ring_roll < 0.12:
                        r_in = eff_max_rm_km * random.uniform(1.25, 2.0)
                        r_out = min(r_hill_km * 0.35, eff_max_rm_km * random.uniform(15.0, 200.0))
                    elif ring_roll < 0.30:
                        r_in = eff_max_rm_km * random.uniform(1.10, 1.20)
                        r_out = eff_max_rm_km * random.uniform(1.30, 1.70)
                    else:
                        r_in = eff_max_rm_km * random.uniform(1.20, 1.45)
                        r_out = eff_max_rm_km * random.uniform(1.90, 3.80)

                if moons:
                    inner_moons = [m_b["sma"] for m_b in moons if m_b["sma"] < r_out]
                    if inner_moons:
                        closest_moon_sma = min(inner_moons)
                        if closest_moon_sma > r_in * 1.1:
                            r_out = closest_moon_sma * random.uniform(0.85, 0.95)

                if r_out > r_in * 1.05:
                    p["has_rings"] = True
                    p["ring_inner"] = r_in
                    p["ring_outer"] = r_out
                    p["ring_tex"] = select_ring_texture_by_temperature(t_ring_k, p["cat"])

            ssc.write(format_ssc_string(p))
            for m_b in moons:
                ssc.write(format_ssc_string(m_b))
                