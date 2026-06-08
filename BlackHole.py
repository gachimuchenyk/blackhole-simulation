import sys
import numpy as np
import moderngl_window as mglw
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
import json

HTML_CONTENT = """<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Black Hole Controller</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@500;700&display=swap');
        
        body {
            margin: 0;
            padding: 0;
            background: #06070a;
            color: #d1f4ff;
            font-family: 'Rajdhani', sans-serif;
            overflow-x: hidden;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
        }

        /* Ambient background glow */
        .ambient {
            position: absolute;
            width: 400px;
            height: 400px;
            background: radial-gradient(circle, rgba(0, 168, 255, 0.15) 0%, rgba(0, 0, 0, 0) 70%);
            z-index: 0;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            pointer-events: none;
        }

        .container {
            position: relative;
            z-index: 10;
            width: 90%;
            max-width: 600px;
            background: rgba(10, 15, 25, 0.7);
            border: 1px solid rgba(0, 168, 255, 0.25);
            border-radius: 16px;
            padding: 30px;
            box-shadow: 0 0 30px rgba(0, 168, 255, 0.1), inset 0 0 15px rgba(0, 168, 255, 0.05);
            backdrop-filter: blur(10px);
        }

        h1 {
            font-family: 'Orbitron', sans-serif;
            text-align: center;
            margin-top: 0;
            font-size: 24px;
            letter-spacing: 3px;
            text-transform: uppercase;
            color: #00e5ff;
            text-shadow: 0 0 10px rgba(0, 229, 255, 0.5);
            border-bottom: 1px solid rgba(0, 168, 255, 0.2);
            padding-bottom: 15px;
            margin-bottom: 25px;
        }

        .section {
            margin-bottom: 20px;
            border-bottom: 1px solid rgba(0, 168, 255, 0.1);
            padding-bottom: 15px;
        }

        .section:last-child {
            border-bottom: none;
            margin-bottom: 0;
            padding-bottom: 0;
        }

        .section-title {
            font-family: 'Orbitron', sans-serif;
            font-size: 14px;
            letter-spacing: 2px;
            text-transform: uppercase;
            color: #00e5ff;
            margin-bottom: 15px;
            text-shadow: 0 0 5px rgba(0, 229, 255, 0.3);
        }

        .control-group {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }

        .row {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        label {
            font-weight: 700;
            font-size: 16px;
            letter-spacing: 1px;
        }

        /* Custom Toggle Switch */
        .switch {
            position: relative;
            display: inline-block;
            width: 44px;
            height: 22px;
        }

        .switch input {
            opacity: 0;
            width: 0;
            height: 0;
        }

        .slider-switch {
            position: absolute;
            cursor: pointer;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background-color: #1e272e;
            transition: .3s;
            border-radius: 22px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }

        .slider-switch:before {
            position: absolute;
            content: "";
            height: 14px;
            width: 14px;
            left: 3px;
            bottom: 3px;
            background-color: #8854d0;
            transition: .3s;
            border-radius: 50%;
        }

        input:checked + .slider-switch {
            background-color: rgba(0, 229, 255, 0.2);
            border-color: #00e5ff;
        }

        input:checked + .slider-switch:before {
            transform: translateX(22px);
            background-color: #00e5ff;
            box-shadow: 0 0 8px #00e5ff;
        }

        /* Custom range slider */
        .slider-container {
            display: flex;
            flex-direction: column;
            gap: 5px;
            width: 100%;
        }

        .slider-header {
            display: flex;
            justify-content: space-between;
            font-size: 14px;
        }

        input[type="range"] {
            -webkit-appearance: none;
            width: 100%;
            height: 6px;
            background: #1e272e;
            border-radius: 3px;
            outline: none;
            border: 1px solid rgba(0, 168, 255, 0.1);
        }

        input[type="range"]::-webkit-slider-thumb {
            -webkit-appearance: none;
            width: 16px;
            height: 16px;
            background: #00e5ff;
            border-radius: 50%;
            cursor: pointer;
            box-shadow: 0 0 8px #00e5ff;
            transition: transform 0.1s;
        }

        input[type="range"]::-webkit-slider-thumb:hover {
            transform: scale(1.2);
        }

        /* Select styling */
        select {
            background: #121924;
            border: 1px solid rgba(0, 168, 255, 0.3);
            color: #d1f4ff;
            padding: 8px 12px;
            border-radius: 6px;
            font-family: 'Rajdhani', sans-serif;
            font-size: 15px;
            font-weight: 700;
            outline: none;
            cursor: pointer;
        }

        select:focus {
            border-color: #00e5ff;
            box-shadow: 0 0 5px rgba(0, 229, 255, 0.3);
        }

        /* Button styling */
        .btn {
            font-family: 'Orbitron', sans-serif;
            font-size: 14px;
            font-weight: bold;
            color: #06070a;
            background: #00e5ff;
            border: none;
            padding: 12px 20px;
            border-radius: 8px;
            cursor: pointer;
            text-transform: uppercase;
            letter-spacing: 2px;
            transition: all 0.3s;
            box-shadow: 0 0 15px rgba(0, 229, 255, 0.2);
            width: 100%;
            margin-top: 10px;
        }

        .btn:hover {
            background: #ff007f;
            box-shadow: 0 0 15px rgba(255, 0, 127, 0.4);
            transform: translateY(-2px);
            color: #fff;
        }

        .btn:active {
            transform: translateY(1px);
        }
    </style>
</head>
<body>
    <div class="ambient"></div>
    <div class="container">
        <h1>Sci-Fi Panel Controller</h1>
        
        <!-- Controls for Accretion Disk & Stars -->
        <div class="section">
            <div class="section-title">Акреційній диск та зорі</div>
            <div class="control-group">
                <div class="row">
                    <label for="disk_mode">Форма диска</label>
                    <select id="disk_mode" onchange="sendParam('disk_mode', this.value)">
                        <option value="0">2D диск</option>
                        <option value="1">Гладкий 3D</option>
                        <option value="2">Cinematic 3D</option>
                        <option value="3">Extreme 3D</option>
                    </select>
                </div>
                <div class="row">
                    <label for="palette">Палітра диска</label>
                    <select id="palette" onchange="sendParam('palette', this.value)">
                        <option value="0">Cinematic (помаранчево-блакитний)</option>
                        <option value="1">EHT M87* (темно-червоний)</option>
                        <option value="2">Сріблясто-мідна палітра</option>
                    </select>
                </div>
                <div class="row">
                    <label for="stars">Зоряне небо</label>
                    <select id="stars" onchange="sendParam('stars', this.value)">
                        <option value="0">Вимкнено</option>
                        <option value="1">Крапки</option>
                        <option value="2">HD Картинка (bg.png)</option>
                    </select>
                </div>
                <div class="slider-container" style="margin-top: 10px;">
                    <div class="slider-header">
                        <label for="disk_r_out">Радіус акреційного диска</label>
                        <span id="disk_r_out_val">15.0</span>
                    </div>
                    <input type="range" id="disk_r_out" min="10.0" max="80.0" step="1.0" value="15.0" oninput="updateVal('disk_r_out', this.value); sendParam('disk_r_out', this.value)">
                </div>
            </div>
        </div>

        <!-- Sliders for Camera and Rotation -->
        <div class="section">
            <div class="section-title">Камера та орієнтація</div>
            <div class="control-group">
                <div class="slider-container">
                    <div class="slider-header">
                        <label for="cam_dist">Дистанція камери</label>
                        <span id="cam_dist_val">22.0</span>
                    </div>
                    <input type="range" id="cam_dist" min="6.0" max="150.0" step="0.5" value="22.0" oninput="updateVal('cam_dist', this.value); sendParam('cam_dist', this.value)">
                </div>
                <div class="slider-container">
                    <div class="slider-header">
                        <label for="tilt_x">Нахил X (радіани)</label>
                        <span id="tilt_x_val">0.00</span>
                    </div>
                    <input type="range" id="tilt_x" min="-1.25" max="1.25" step="0.05" value="0.00" oninput="updateVal('tilt_x', this.value); sendParam('tilt_x', this.value)">
                </div>
                <div class="slider-container">
                    <div class="slider-header">
                        <label for="tilt_z">Нахил Z (радіани)</label>
                        <span id="tilt_z_val">0.00</span>
                    </div>
                    <input type="range" id="tilt_z" min="-1.25" max="1.25" step="0.05" value="0.00" oninput="updateVal('tilt_z', this.value); sendParam('tilt_z', this.value)">
                </div>
                
                <button class="btn" style="margin-top: 10px;" onclick="sendParam('random_tilt', 1)">Згенерувати випадковий нахил</button>
            </div>
        </div>

        <!-- Toggles section -->
        <div class="section">
            <div class="section-title">Ефекти та об'єкти</div>
            <div class="control-group">
                <div class="row">
                    <label for="jets">Релятивістські джети</label>
                    <label class="switch">
                        <input type="checkbox" id="jets" onchange="sendParam('jets', this.checked ? 1 : 0)">
                        <span class="slider-switch"></span>
                    </label>
                </div>
                <div class="row">
                    <label for="gravity_grid">Гравітаційна сітка</label>
                    <label class="switch">
                        <input type="checkbox" id="gravity_grid" onchange="sendParam('gravity_grid', this.checked ? 1 : 0)">
                        <span class="slider-switch"></span>
                    </label>
                </div>
                <div class="row">
                    <label for="kerr">Метрика Керра ( Frame-dragging )</label>
                    <label class="switch">
                        <input type="checkbox" id="kerr" onchange="sendParam('kerr', this.checked ? 1 : 0)">
                        <span class="slider-switch"></span>
                    </label>
                </div>
                <div class="row">
                    <label for="blue_planet">Синя планета (Ближня орбіта)</label>
                    <label class="switch">
                        <input type="checkbox" id="blue_planet" onchange="sendParam('blue_planet', this.checked ? 1 : 0)">
                        <span class="slider-switch"></span>
                    </label>
                </div>
                <div class="row">
                    <label for="red_star">Червона зірка (Дальня орбіта)</label>
                    <label class="switch">
                        <input type="checkbox" id="red_star" onchange="sendParam('red_star', this.checked ? 1 : 0)">
                        <span class="slider-switch"></span>
                    </label>
                </div>
                <div class="row">
                    <label for="auto_orbit">Кінематографічний обліт камери</label>
                    <label class="switch">
                        <input type="checkbox" id="auto_orbit" onchange="sendParam('auto_orbit', this.checked ? 1 : 0)">
                        <span class="slider-switch"></span>
                    </label>
                </div>
            </div>
        </div>

        <!-- Dangerous section (Singularity / Audio) -->
        <div class="section">
            <div class="section-title">Сингулярність та звук</div>
            <div class="control-group">
                <div class="row">
                    <label for="camera_falling">Падіння в сингулярність</label>
                    <label class="switch">
                        <input type="checkbox" id="camera_falling" onchange="sendParam('camera_falling', this.checked ? 1 : 0)">
                        <span class="slider-switch"></span>
                    </label>
                </div>
                <div class="row">
                    <label for="music">Музика Interstellar (Theme)</label>
                    <label class="switch">
                        <input type="checkbox" id="music" onchange="sendParam('music', this.checked ? 1 : 0)">
                        <span class="slider-switch"></span>
                    </label>
                </div>
                <div class="slider-container">
                    <div class="slider-header">
                        <label for="volume">Гучність музики</label>
                        <span id="volume_val">80%</span>
                    </div>
                    <input type="range" id="volume" min="0.0" max="1.0" step="0.05" value="0.8" oninput="updateVal('volume', this.value); sendParam('volume', this.value)">
                </div>
                
                <button class="btn" onclick="sendParam('spawn_object', 1)">Запустити тестовий об'єкт (Спагеттизація)</button>
            </div>
        </div>
    </div>

    <script>
        function updateVal(id, val) {
            let displayVal = val;
            if (id === 'volume') {
                displayVal = Math.round(val * 100) + '%';
            } else if (id === 'tilt_x' || id === 'tilt_z') {
                displayVal = parseFloat(val).toFixed(2);
            } else if (id === 'cam_dist' || id === 'disk_r_out') {
                displayVal = parseFloat(val).toFixed(1);
            }
            document.getElementById(id + '_val').innerText = displayVal;
        }

        // Throttle parameter sending
        let lastSendTime = 0;
        let pendingParams = {};
        let timeoutId = null;

        function sendParam(param, val) {
            pendingParams[param] = val;
            const now = Date.now();
            if (now - lastSendTime > 50) { // Limit to 20 requests per second
                flushParams();
            } else {
                if (timeoutId === null) {
                    timeoutId = setTimeout(flushParams, 50 - (now - lastSendTime));
                }
            }
        }

        function flushParams() {
            timeoutId = null;
            lastSendTime = Date.now();
            const query = new URLSearchParams(pendingParams).toString();
            pendingParams = {};
            fetch('/api/control?' + query)
                .then(res => res.json())
                .then(data => {
                    syncUI(data);
                })
                .catch(err => console.error("Error sending control:", err));
        }

        function syncUI(data) {
            if (data.tilt_x !== undefined) {
                document.getElementById('tilt_x').value = data.tilt_x;
                updateVal('tilt_x', data.tilt_x);
            }
            if (data.tilt_z !== undefined) {
                document.getElementById('tilt_z').value = data.tilt_z;
                updateVal('tilt_z', data.tilt_z);
            }
            if (data.cam_dist !== undefined) {
                document.getElementById('cam_dist').value = data.cam_dist;
                updateVal('cam_dist', data.cam_dist);
            }
            if (data.disk_r_out !== undefined) {
                document.getElementById('disk_r_out').value = data.disk_r_out;
                updateVal('disk_r_out', data.disk_r_out);
            }
            if (data.is_music_playing !== undefined) {
                document.getElementById('music').checked = data.is_music_playing;
            }
            if (data.show_jets !== undefined) document.getElementById('jets').checked = data.show_jets > 0.5;
            if (data.show_gravity_grid !== undefined) document.getElementById('gravity_grid').checked = data.show_gravity_grid > 0.5;
            if (data.kerr_metric !== undefined) document.getElementById('kerr').checked = data.kerr_metric > 0.5;
            if (data.show_blue !== undefined) document.getElementById('blue_planet').checked = data.show_blue > 0.5;
            if (data.show_red !== undefined) document.getElementById('red_star').checked = data.show_red > 0.5;
            if (data.auto_orbit !== undefined) document.getElementById('auto_orbit').checked = data.auto_orbit > 0.5;
            if (data.camera_falling !== undefined) document.getElementById('camera_falling').checked = data.camera_falling > 0.5;
            if (data.disk_mode !== undefined) document.getElementById('disk_mode').value = data.disk_mode;
            if (data.palette_mode !== undefined) document.getElementById('palette').value = data.palette_mode;
            if (data.show_stars !== undefined) document.getElementById('stars').value = data.show_stars;
        }

        // Periodically sync UI state from python (every 500ms)
        setInterval(() => {
            if (Object.keys(pendingParams).length === 0 && timeoutId === null) {
                fetch('/api/control')
                    .then(res => res.json())
                    .then(data => syncUI(data))
                    .catch(err => console.error("Error syncing state:", err));
            }
        }, 500);
    </script>
</body>
</html>"""

# Намагаємося підключити pygame для роботи зі звуком
try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    print("\n[!] Увага: Бібліотека pygame не встановлена. Звуки не працюватимуть.")
    print("[!] Встанови її командою: pip install pygame\n")


class BlackHoleShader(mglw.WindowConfig):
    gl_version = (3, 3)
    title = "Чорна Діра: Director's Cut (Нахили, Звук та HD Фон)"
    window_size = (1000, 750)
    resizable = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.vertices = np.array([
            -1.0, -1.0, 0.0,
            1.0, -1.0, 0.0,
            -1.0, 1.0, 0.0,
            -1.0, 1.0, 0.0,
            1.0, -1.0, 0.0,
            1.0, 1.0, 0.0,
        ], dtype='f4')

        self.program = self.ctx.program(
            vertex_shader='''
                #version 330
                in vec3 in_position;
                void main() {
                    gl_Position = vec4(in_position, 1.0);
                }
            ''',
            fragment_shader='''
                #version 330
                out vec4 fragColor;

                uniform vec2 u_resolution;
                uniform float u_time;
                uniform vec3 u_camera_params;

                uniform vec3 u_toggles; 
                uniform vec3 u_toggles2; 
                uniform float u_show_gravity_grid;
                uniform float u_falling_object_active;
                uniform vec3 u_falling_object_pos;
                uniform float u_show_jets;
                uniform float u_death_time; 

                // --- РЕЖИМИ ТА ПАЛІТРИ ---
                uniform int u_disk_mode; 
                uniform int u_palette_mode; 

                // --- HD ФОН ТА РЕЖИМ ЗІРОК ---
                uniform int u_stars_mode; 
                uniform float u_has_bg_image;
                uniform sampler2D u_bg_texture;

                // --- МАТРИЦЯ НАХИЛУ ТА РОЗМІРИ ---
                uniform mat3 u_bh_rotation;
                uniform float u_disk_r_out;

                #define MAX_STEPS 1800 
                #define RS 2.0
                #define DISK_R_IN 4.5
                #define DISK_THICKNESS 0.6

                float hash(float n) { 
                    return fract(sin(n) * 43758.5453123); 
                }

                float hash31(vec3 p) {
                    p = fract(p * vec3(123.34, 456.21, 876.54));
                    p += dot(p, p + 45.32);
                    return fract(p.x * p.y * p.z);
                }

                float noise(in vec2 x) {
                    vec2 p = floor(x);
                    vec2 f = fract(x);
                    f = f*f*(3.0-2.0*f);
                    float n = p.x + p.y*57.0;
                    return mix(mix(hash(n+0.0), hash(n+1.0), f.x),
                               mix(hash(n+57.0), hash(n+58.0), f.x), f.y);
                }

                float fbm(in vec2 p) {
                    float f = 0.0;
                    f += 0.5000*noise(p); 
                    p = p*2.02;
                    f += 0.2500*noise(p); 
                    p = p*2.03;
                    f += 0.1250*noise(p);
                    return f;
                }

                float fbm3d(vec3 p) {
                    float f = 0.0;
                    f += 0.5000*noise(p.xz + p.y); 
                    p = p*2.02;
                    f += 0.2500*noise(p.xz - p.y); 
                    p = p*2.03;
                    f += 0.1250*noise(p.zx);
                    return f;
                }

                vec3 get_stars_minimalist(vec3 ray_dir) {
                    float h1 = hash31(floor(ray_dir * 400.0));
                    return vec3(smoothstep(0.995, 1.0, h1));
                }

                vec3 calc_acc(vec3 p, vec3 v, float r2, float r) {
                    if (r <= RS) {
                        return vec3(0.0);
                    }
                    vec3 acc = -1.5 * (RS * dot(cross(p, v), cross(p, v))) * p / (r2 * r2 * r);

                    if (u_toggles2.y > 0.5) {
                        vec3 J = vec3(0.0, 2.5, 0.0); 
                        vec3 frame_drag = cross(J, p) * dot(v, p) / (r2 * r2);
                        acc += frame_drag;
                    }
                    return acc;
                }

                void rk4_step(inout vec3 pos, inout vec3 vel, float dt) {
                    float r2 = dot(pos, pos); 
                    float r = sqrt(r2);
                    vec3 k1_v = calc_acc(pos, vel, r2, r); 
                    vec3 k1_x = vel;

                    vec3 p2 = pos + k1_x * (dt * 0.5); 
                    vec3 v2 = vel + k1_v * (dt * 0.5);
                    r2 = dot(p2, p2); 
                    r = sqrt(r2); 
                    vec3 k2_v = calc_acc(p2, v2, r2, r); 
                    vec3 k2_x = v2;

                    vec3 p3 = pos + k2_x * (dt * 0.5); 
                    vec3 v3 = vel + k2_v * (dt * 0.5);
                    r2 = dot(p3, p3); 
                    r = sqrt(r2); 
                    vec3 k3_v = calc_acc(p3, v3, r2, r); 
                    vec3 k3_x = v3;

                    vec3 p4 = pos + k3_x * dt; 
                    vec3 v4 = vel + k3_v * dt;
                    r2 = dot(p4, p4); 
                    r = sqrt(r2); 
                    vec3 k4_v = calc_acc(p4, v4, r2, r); 
                    vec3 k4_x = v4;

                    pos += (k1_x + 2.0*k2_x + 2.0*k3_x + k4_x) * (dt / 6.0);
                    vel += (k1_v + 2.0*k2_v + 2.0*k3_v + k4_v) * (dt / 6.0); 
                    vel = normalize(vel);
                }

                float checkSphere(vec3 pos, vec3 center, float radius) {
                    if (length(pos - center) < radius) {
                        return 1.0;
                    } else {
                        return 0.0;
                    }
                }

                float sdLine(vec2 p, vec2 a, vec2 b) {
                    vec2 pa = p-a, ba = b-a;
                    float h = clamp(dot(pa,ba)/dot(ba,ba), 0.0, 1.0);
                    return length(pa - ba*h);
                }

                float youDiedText(vec2 p) {
                    float d = 1e5; 
                    p *= 15.0; 
                    p.x += 1.0; 

                    vec2 pY = p - vec2(-7.5, 0.0);
                    d = min(d, sdLine(pY, vec2(0.,0.), vec2(0.,-1.)));
                    d = min(d, sdLine(pY, vec2(0.,0.), vec2(-.6,1.)));
                    d = min(d, sdLine(pY, vec2(0.,0.), vec2(.6,1.)));

                    vec2 pO = p - vec2(-4.5, 0.0);
                    d = min(d, abs(length(vec2(pO.x, pO.y*0.8)) - 0.9));

                    vec2 pU = p - vec2(-1.5, 0.0);
                    d = min(d, sdLine(pU, vec2(-.7,1.), vec2(-.7,-.3)));
                    d = min(d, sdLine(pU, vec2(.7,1.), vec2(.7,-.3)));
                    if (pU.y < -0.3) {
                        d = min(d, abs(length(pU - vec2(0.,-.3)) - 0.7));
                    }

                    vec2 pD = p - vec2(2.5, 0.0);
                    d = min(d, sdLine(pD, vec2(-.5,1.25), vec2(-.5,-1.25)));
                    if (pD.x > -0.5) {
                        d = min(d, abs(length(vec2(pD.x + 0.5, pD.y*0.8)) - 1.0));
                    }

                    vec2 pI = p - vec2(5.0, 0.0); 
                    d = min(d, sdLine(pI, vec2(0.,1.), vec2(0.,-1.)));

                    vec2 pE = p - vec2(7.0, 0.0);
                    d = min(d, sdLine(pE, vec2(-.5,1.), vec2(-.5,-1.)));
                    d = min(d, sdLine(pE, vec2(-.5,1.), vec2(.5,1.)));
                    d = min(d, sdLine(pE, vec2(-.5,0.), vec2(.4,0.)));
                    d = min(d, sdLine(pE, vec2(-.5,-1.), vec2(.5,-1.)));

                    vec2 pD2 = p - vec2(9.5, 0.0);
                    d = min(d, sdLine(pD2, vec2(-.5,1.25), vec2(-.5,-1.25)));
                    if (pD2.x > -0.5) {
                        d = min(d, abs(length(vec2(pD2.x + 0.5, pD2.y*0.8)) - 1.0));
                    }

                    return d;
                }

                void main() {
                    vec2 uv = (gl_FragCoord.xy - u_resolution * 0.5) / u_resolution.y;

                    float theta = u_camera_params.x; 
                    float phi = u_camera_params.y; 
                    float cam_dist = u_camera_params.z; 

                    float cam_fall_factor = clamp((15.0 - cam_dist) / 13.0, 0.0, 1.0);
                    if (u_toggles2.x > 0.5) {
                        uv *= 1.0 + cam_fall_factor * 2.0; 
                    }

                    vec3 cam_pos = vec3(
                        cam_dist * sin(phi) * sin(theta), 
                        cam_dist * cos(phi), 
                        cam_dist * sin(phi) * cos(theta)
                    );

                    vec3 cam_dir = normalize(-cam_pos); 
                    vec3 world_up = vec3(0.0, 1.0, 0.0); 
                    if (abs(cam_dir.y) > 0.99) {
                        world_up = vec3(0.0, 0.0, 1.0);
                    }

                    vec3 cam_right = normalize(cross(world_up, cam_dir)); 
                    vec3 cam_up = cross(cam_dir, cam_right);

                    // Напрямок променя ВІДНОСНО КАМЕРИ
                    vec3 ray_dir = normalize(cam_dir + cam_right * uv.x + cam_up * uv.y);

                    // ЗБЕРІГАЄМО ОРИГІНАЛЬНИЙ НАПРЯМОК ДЛЯ ЗІРОК
                    vec3 original_ray_dir = ray_dir; 

                    // ЗАСТОСОВУЄМО МАТРИЦЮ НАХИЛУ ДО ЧОРНОЇ ДІРИ ТА ДИСКА
                    vec3 pos = u_bh_rotation * cam_pos; 
                    vec3 vel = u_bh_rotation * ray_dir;

                    vec3 planet_blue = vec3(-9.0, -3.5, 8.0); 
                    float planet_radius = 2.0; 
                    vec3 star_red = vec3(14.0, 6.0, -16.0); 
                    float star_radius = 3.2;

                    int hit_type = 0; 
                    bool hit_disk_2d = false; 
                    vec3 acc_color = vec3(0.0); 
                    float acc_alpha = 0.0; 
                    float dist_final = 0.0; 

                    for(int i = 0; i < MAX_STEPS; i++) {
                        float r = length(pos);

                        float dt = 0.15; 
                        if (u_disk_mode >= 2) {
                            dt = clamp(r * 0.04, 0.01, 0.2); 
                        }

                        vec3 old_pos = pos; 
                        rk4_step(pos, vel, dt); 
                        r = length(pos);

                        if (r < RS) { 
                            hit_type = 1; 
                            break; 
                        }

                        if (u_toggles.y > 0.5 && checkSphere(pos, planet_blue, planet_radius) > 0.5) { 
                            hit_type = 2; 
                            break; 
                        }

                        if (u_toggles.z > 0.5 && checkSphere(pos, star_red, star_radius) > 0.5) { 
                            hit_type = 3; 
                            break; 
                        }

                        if (u_falling_object_active > 0.5) {
                            float r_bh = length(u_falling_object_pos); 
                            float stretch = 1.0 + (45.0 / pow(max(r_bh, RS + 0.1), 3.0)); 
                            float squeeze = 1.0 / sqrt(stretch);     
                            vec3 g_axis = normalize(u_falling_object_pos); 
                            vec3 rel_pos = pos - u_falling_object_pos; 
                            float proj = dot(rel_pos, g_axis); 
                            vec3 perp = rel_pos - g_axis * proj;

                            if (length(g_axis * (proj / stretch) + (perp / squeeze)) < 0.8) { 
                                hit_type = 5; 
                                break; 
                            }
                        }

                        if (u_disk_mode >= 2) {
                            float pr_dist = abs(r - RS * 1.5);
                            if (pr_dist < 0.05) {
                                float pr_intensity = smoothstep(0.15, 0.0, pr_dist);
                                float bright_mult = 1.2;
                                if (u_disk_mode == 3) {
                                    bright_mult = 2.5;
                                }

                                vec3 pr_color = vec3(1.0, 0.95, 0.8);
                                if (u_palette_mode == 1) {
                                    pr_color = vec3(1.0, 0.5, 0.1); 
                                }
                                if (u_palette_mode == 2) {
                                    pr_color = vec3(0.6, 0.4, 0.2); 
                                }

                                acc_color += pr_color * pow(pr_intensity, 3.0) * bright_mult * dt * (1.0 - acc_alpha);
                            }
                        }

                        if (u_disk_mode >= 1) { 
                            float d_xz = length(pos.xz);
                            if (abs(pos.y) < DISK_THICKNESS && d_xz > DISK_R_IN && d_xz < u_disk_r_out) {
                                float angle = atan(pos.z, pos.x);
                                vec3 p_noise;

                                if (u_disk_mode >= 2) { 
                                    float kepler = u_time * (12.0 / sqrt(d_xz));
                                    float spiral = sin(d_xz * 3.0 - u_time * 4.0) * 0.5;
                                    p_noise = vec3(d_xz * 1.5 + spiral, pos.y * 3.0, angle * 2.5 + kepler);
                                } else { 
                                    p_noise = vec3(d_xz * 1.5, pos.y * 3.0, angle * 3.0 + u_time);
                                }

                                float density = fbm3d(p_noise) * 0.45; 
                                float fade_y = 1.0 - (abs(pos.y) / DISK_THICKNESS);
                                float edge_fade = smoothstep(DISK_R_IN, DISK_R_IN + 1.5, d_xz) * (1.0 - smoothstep(u_disk_r_out - 3.0, u_disk_r_out, d_xz));
                                density *= fade_y * edge_fade;

                                if (density > 0.0) {
                                    float doppler = dot(vel, cross(vec3(0.0, 1.0, 0.0), normalize(pos)));
                                    vec3 base_col;

                                    if (u_palette_mode == 1) {
                                        float intensity_m87 = clamp(doppler * 1.2 + density * 0.7, 0.0, 1.0); 
                                        base_col = mix(vec3(0.2, 0.0, 0.0), vec3(0.9, 0.3, 0.0), intensity_m87); 
                                        base_col = mix(base_col, vec3(1.0, 0.9, 0.6), pow(intensity_m87, 3.0)); 
                                    } else if (u_palette_mode == 2) {
                                        float d_factor = clamp(doppler * 2.0, -1.0, 1.0); 
                                        vec3 col_left = vec3(0.85, 0.9, 0.95);  
                                        vec3 col_center = vec3(0.6, 0.3, 0.1);  
                                        vec3 col_right = vec3(0.25, 0.05, 0.0); 
                                        if (d_factor > 0.0) {
                                            base_col = mix(col_center, col_left, d_factor); 
                                        } else {
                                            base_col = mix(col_center, col_right, -d_factor); 
                                        }
                                        base_col *= (0.6 + density * 0.4); 
                                    } else {
                                        if (u_disk_mode == 1) { 
                                            base_col = mix(vec3(1.0, 0.4, 0.1), vec3(0.8, 0.9, 1.0), clamp(doppler * 1.5, 0.0, 1.0));
                                        } else { 
                                            base_col = mix(vec3(1.0, 0.35, 0.05), vec3(0.9, 0.95, 1.0), clamp(doppler * 1.5, 0.0, 1.0)); 
                                            if (u_disk_mode == 3) {
                                                base_col *= 1.5; 
                                            }
                                        }
                                    }

                                    float dt_mult = 1.0;
                                    if (u_disk_mode >= 2) { 
                                        dt_mult = dt * 2.5; 
                                        if (u_disk_mode == 3) {
                                            dt_mult *= 1.8; 
                                        }
                                    }

                                    acc_color += base_col * density * 2.5 * dt_mult * (1.0 - acc_alpha); 
                                    acc_alpha += density * 1.5 * dt_mult * (1.0 - acc_alpha);
                                    if (acc_alpha > 0.99) {
                                        break; 
                                    }
                                }
                            }
                        } else {
                            if (!hit_disk_2d && ((old_pos.y > 0.0 && pos.y < 0.0) || (old_pos.y < 0.0 && pos.y > 0.0))) {
                                float t = -old_pos.y / (pos.y - old_pos.y); 
                                vec3 intersect = old_pos + (pos - old_pos) * t; 
                                float d = length(intersect);

                                if (d >= DISK_R_IN && d <= u_disk_r_out) {
                                    float angle = atan(intersect.z, intersect.x); 
                                    vec2 uv_disk = vec2(d * 1.5, angle * 3.0 + u_time * 1.5);
                                    float gas_noise = fbm(uv_disk); 
                                    float edge_fade = smoothstep(DISK_R_IN, DISK_R_IN + 1.0, d) * (1.0 - smoothstep(u_disk_r_out - 3.0, u_disk_r_out, d));
                                    float final_intensity = gas_noise * edge_fade; 
                                    vec3 col;

                                    if (u_palette_mode == 1) {
                                        col = mix(vec3(0.2, 0.0, 0.0), vec3(0.9, 0.4, 0.0), clamp(final_intensity * 1.2, 0.0, 1.0)); 
                                    } else if (u_palette_mode == 2) {
                                        col = mix(vec3(0.15, 0.05, 0.0), vec3(0.5, 0.3, 0.1), clamp(final_intensity * 1.2, 0.0, 1.0)); 
                                    } else {
                                        col = mix(vec3(0.9, 0.3, 0.05), vec3(1.0, 0.8, 0.4), final_intensity);
                                    }

                                    float local_alpha = clamp(final_intensity * 1.8, 0.0, 1.0); 
                                    acc_color += col * local_alpha * (1.0 - acc_alpha); 
                                    acc_alpha += local_alpha * (1.0 - acc_alpha); 
                                    hit_disk_2d = true; 
                                }
                            }
                        }

                        if (u_show_jets > 0.5) {
                            float d_axis = length(pos.xz); 
                            float max_r = 0.8 + abs(pos.y) * 0.08; 

                            if (d_axis < max_r && abs(pos.y) > RS + 0.2) {
                                float core = 1.0 - smoothstep(0.0, max_r, d_axis); 
                                float n = fbm(vec2(pos.y * 2.0 - sign(pos.y) * u_time * 15.0, d_axis * 4.0));
                                float fade = smoothstep(RS + 0.2, RS + 2.0, abs(pos.y)) * (1.0 - smoothstep(15.0, 40.0, abs(pos.y))); 
                                float density = core * n * fade * 0.12; 

                                float dt_mult = 1.0; 
                                if (u_disk_mode >= 2) {
                                    dt_mult = dt * 2.5;
                                }

                                acc_color += vec3(0.3, 0.6, 1.0) * density * 2.5 * dt_mult * (1.0 - acc_alpha); 
                                acc_alpha += density * dt_mult * (1.0 - acc_alpha);
                            }
                        }

                        if (u_show_gravity_grid > 0.5) {
                            float base_y = -8.0; 
                            float r_xz = length(pos.xz); 
                            float old_r_xz = length(old_pos.xz); 
                            float grid_y_new = base_y - 12.0 / (r_xz * r_xz + 1.0); 
                            float grid_y_old = base_y - 12.0 / (old_r_xz * old_r_xz + 1.0);

                            if ((old_pos.y > grid_y_old && pos.y <= grid_y_new) || (old_pos.y < grid_y_old && pos.y >= grid_y_new)) {
                                float denom = (pos.y - old_pos.y) - (grid_y_new - grid_y_old);
                                if (abs(denom) > 0.0001) { 
                                    vec3 intersect_g = old_pos + (pos - old_pos) * clamp((grid_y_old - old_pos.y) / denom, 0.0, 1.0); 
                                    vec2 g = fract(intersect_g.xz * 1.5); 
                                    if (g.x < 0.05 || g.y < 0.05) { 
                                        hit_type = 4; 
                                        dist_final = length(pos); 
                                        break; 
                                    }
                                }
                            }
                        }

                        if (u_disk_mode >= 2) { 
                            if (r > 160.0) {
                                break; 
                            } 
                        } else { 
                            if (r > 158.0) {
                                break; 
                            } 
                        }
                    }

                    vec3 final_color; 
                    if (hit_type == 1) {
                        final_color = vec3(0.0); 
                    } else if (hit_type == 2) {
                        final_color = vec3(0.1, 0.4, 1.0); 
                    } else if (hit_type == 3) {
                        final_color = vec3(1.0, 0.15, 0.15); 
                    } else if (hit_type == 4) {
                        final_color = vec3(1.0, 0.35, 0.1) * (1.0 - smoothstep(30.0, 80.0, dist_final));
                    } else if (hit_type == 5) { 
                        float redshift = clamp(1.0 - (length(u_falling_object_pos) - RS) / 8.0, 0.0, 1.0); 
                        final_color = mix(vec3(0.1, 1.0, 0.2), vec3(1.0, 0.1, 0.0), redshift); 
                    } else { 
                        // --- ЛОГІКА ВІДОБРАЖЕННЯ ФОНУ ---
                        if (u_stars_mode == 1) {
                            final_color = get_stars_minimalist(original_ray_dir); 
                        } else if (u_stars_mode == 2 && u_has_bg_image > 0.5) {
                            vec3 dir = normalize(vel); 
                            
                            // Сферичні координати для панорами (Equirectangular)
                            vec2 uv_map = vec2(
                                atan(dir.z, dir.x) / (2.0 * 3.14159) + 0.5,
                                acos(dir.y) / 3.14159
                            );
  
                            // Вибірка з текстури + корекція яскравості
                            vec3 tex_col = texture(u_bg_texture, uv_map).rgb;
                            final_color = pow(tex_col, vec3(2.2))*1.5; 
                        } else {
                            final_color = vec3(0.01, 0.01, 0.03); 
                        }
                    }

                    final_color = mix(final_color, acc_color, acc_alpha);

                    if (u_toggles2.x > 0.5 && cam_fall_factor > 0.0) { 
                        final_color = mix(final_color, vec3(dot(final_color, vec3(0.33)) * vec3(1.5, 0.1, 0.05)), cam_fall_factor); 
                        final_color *= (1.0 - cam_fall_factor); 
                    }

                    if (u_death_time > 0.0) {
                        vec2 screen_uv = (gl_FragCoord.xy - u_resolution * 0.5) / u_resolution.y; 
                        float banner = exp(-abs(screen_uv.y) * 12.0); 
                        vec3 death_bg = vec3(0.15, 0.0, 0.0) * banner; 

                        vec2 text_uv = screen_uv; 
                        text_uv *= 1.0 - (u_death_time * 0.02); 

                        float d_text = youDiedText(text_uv); 
                        float text_glow = exp(-d_text * 8.0); 
                        float text_solid = smoothstep(0.08, 0.0, d_text); 
                        vec3 text_color = vec3(0.8, 0.0, 0.0) * text_solid + vec3(1.0, 0.0, 0.0) * text_glow * 0.5; 

                        float fade = smoothstep(0.0, 1.5, u_death_time); 
                        final_color = mix(final_color, death_bg + text_color, fade);
                    }

                    fragColor = vec4(pow(final_color, vec3(0.9)), 1.0);
                }
            '''
        )

        self.vbo = self.ctx.buffer(self.vertices.tobytes())
        self.vao = self.ctx.vertex_array(self.program, [(self.vbo, '3f', 'in_position')])

        self.program['u_resolution'].value = self.window_size
        self.time = 0.0
        self.RS = 2.0
        self.theta = 0.0
        self.phi = 1.4
        self.cam_dist = 22.0
        self.disk_r_out = 15.0

        self.show_stars = 1  # 0: Off, 1: Dots, 2: HD Image
        self.show_blue = 0.0
        self.show_red = 0.0
        self.show_gravity_grid = 0.0
        self.show_jets = 0.0
        self.camera_falling = 0.0
        self.kerr_metric = 0.0

        self.disk_mode = 0
        self.palette_mode = 0
        self.auto_orbit = 0.0

        # --- ЗАВАНТАЖЕННЯ КАРТИНКИ ФОНУ ---
        self.has_bg_image = 0.0
        try:
            from PIL import Image
            # Шукаємо картинку bg.jpg у папці
            img = Image.open("bg.png").convert('RGB')
            # Перевертаємо картинку, бо OpenGL читає текстури знизу вгору
            img = img.transpose(Image.FLIP_TOP_BOTTOM)
            self.bg_texture = self.ctx.texture(img.size, 3, img.tobytes())
            self.bg_texture.use(location=0)  # Прив'язуємо до 0 слота
            self.program['u_bg_texture'].value = 0
            self.has_bg_image = 1.0
            print("[+] Картинка фону bg.jpg успішно завантажена!")
        except Exception as e:
            print(f"[!] Картинку bg.jpg не знайдено або виникла помилка: {e}")
            print("[!] Звичайні зорі залишаються за замовчуванням.")

        # --- СТАН НАХИЛУ ---
        self.is_tilted = False
        self.bh_tilt_matrix = np.eye(3, dtype='f4')

        self.falling_object_active = False
        self.falling_object_pos = np.array([0.0, 1.0e10, 0.0], dtype='f4')
        self.falling_object_vel = np.array([0.0, 0.0, 0.0], dtype='f4')

        self.respawn_key_pressed = False
        self.is_falling_complete = True
        self.is_dead = False
        self.death_time_start = 0.0
        self.last_toggle_time = 0.0

        # --- ІНІЦІАЛІЗАЦІЯ ЗВУКІВ ---
        self.death_sound = None
        self.interstellar_music = None
        self.is_music_playing = False

        if PYGAME_AVAILABLE:
            try:
                pygame.mixer.init()

                # Звук смерті
                try:
                    self.death_sound = pygame.mixer.Sound("death3.wav")
                except Exception as e:
                    print(f"\n[!] Не вдалося завантажити звук смерті. Помилка: {e}")
                    print("[!] Порада: конвертуй .m4a у формат .wav або .ogg для надійності.\n")

                # Музика фонова (через "трубочку")
                try:
                    pygame.mixer.music.load("interstellar.ogg")
                    pygame.mixer.music.set_volume(0.8)  # Встановлюємо початкову гучність 80%
                    self.interstellar_music = "loaded"
                except Exception as e:
                    print(f"\n[!] Не вдалося завантажити музику interstellar.ogg. Помилка: {e}\n")

            except Exception as e:
                print(f"[!] Помилка ініціалізації аудіосистеми: {e}")

        self.tilt_x = 0.0
        self.tilt_z = 0.0
        self.music_volume = 0.8
        self.start_web_server()
        self.print_menu()

    def print_menu(self):
        print("\n" + "=" * 55)
        print("🚀 ПАНЕЛЬ КЕРУВАННЯ СИМУЛЯЦІЄЮ ЧОРНОЇ ДІРИ 🚀")
        print("=" * 55)
        print("[1] - Зорі (0: Вимк, 1: Крапки, 2: HD Картинка bg.jpg)")
        print("[2] - Синя планета (Ближня орбіта)")
        print("[3] - Червона зірка (Дальня орбіта)")
        print("[4] - Гравітаційна сітка (Викривлення простору)")
        print("[5] - Падіння тестового об'єкта (Спагеттизація)")
        print("[6] - Релятивістські джети (Полярні струмені)")
        print("[7] - ПАДІННЯ КАМЕРИ В СИНГУЛЯРНІСТЬ")
        print("[8] - Метрика Керра (Обертання чорної діри)")
        print("--- РЕЖИМИ ДИСКА (Shape) ---")
        print("[9] - ГЛАДКИЙ 3D ДИСК")
        print("[0] - CINEMATIC ДИСК (Адаптивний крок)")
        print("[-] - EXTREME ДИСК")
        print("--- ВІЗУАЛЬНІ ФІЛЬТРИ ДИСКА (Palette) ---")
        print("[M] - НАУКОВА ПАЛІТРА EHT M87* (Темно-червона)")
        print("[B] - ТУСКЛА СРІБЛЯСТО-МІДНА ПАЛІТРА")
        print("--- АВТОМАТИЗАЦІЯ ТА ФОН ---")
        print("[C] - КІНЕМАТОГРАФІЧНИЙ ОБЛІТ КАМЕРИ")
        print("[T] - РАНДОМНИЙ НАХИЛ ЧОРНОЇ ДІРИ (Tilt)")
        print("[I] - УВІМКНУТИ МУЗИКУ (Interstellar Theme)")
        print("=" * 55)
        print("Керування камерою: Стрілочки (Обертання), W/S (Зум)\n")

    def update_tilt_matrix(self):
        cx, sx = np.cos(self.tilt_x), np.sin(self.tilt_x)
        cz, sz = np.cos(self.tilt_z), np.sin(self.tilt_z)
        Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
        Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
        self.bh_tilt_matrix = (Rz @ Rx).astype('f4')

    def start_web_server(self):
        class GUIHandler(BaseHTTPRequestHandler):
            shader_inst = self

            def log_message(self, format, *args):
                pass

            def do_GET(self):
                parsed_path = urllib.parse.urlparse(self.path)
                if parsed_path.path == '/':
                    self.send_response(200)
                    self.send_header('Content-type', 'text/html; charset=utf-8')
                    self.end_headers()
                    self.wfile.write(HTML_CONTENT.encode('utf-8'))
                elif parsed_path.path == '/api/control':
                    query = urllib.parse.parse_qs(parsed_path.query)
                    for key, vals in query.items():
                        val = vals[0]
                        if key == 'stars':
                            GUIHandler.shader_inst.show_stars = int(val)
                        elif key == 'blue_planet':
                            GUIHandler.shader_inst.show_blue = float(val)
                        elif key == 'red_star':
                            GUIHandler.shader_inst.show_red = float(val)
                        elif key == 'gravity_grid':
                            GUIHandler.shader_inst.show_gravity_grid = float(val)
                        elif key == 'jets':
                            GUIHandler.shader_inst.show_jets = float(val)
                        elif key == 'kerr':
                            GUIHandler.shader_inst.kerr_metric = float(val)
                        elif key == 'disk_mode':
                            GUIHandler.shader_inst.disk_mode = int(val)
                        elif key == 'palette':
                            GUIHandler.shader_inst.palette_mode = int(val)
                        elif key == 'auto_orbit':
                            GUIHandler.shader_inst.auto_orbit = float(val)
                        elif key == 'cam_dist':
                            GUIHandler.shader_inst.cam_dist = float(val)
                        elif key == 'tilt_x':
                            GUIHandler.shader_inst.tilt_x = float(val)
                            GUIHandler.shader_inst.update_tilt_matrix()
                        elif key == 'tilt_z':
                            GUIHandler.shader_inst.tilt_z = float(val)
                            GUIHandler.shader_inst.update_tilt_matrix()
                        elif key == 'disk_r_out':
                            GUIHandler.shader_inst.disk_r_out = float(val)
                        elif key == 'volume':
                            GUIHandler.shader_inst.music_volume = float(val)
                            if PYGAME_AVAILABLE and GUIHandler.shader_inst.is_music_playing:
                                pygame.mixer.music.set_volume(GUIHandler.shader_inst.music_volume)
                        elif key == 'music':
                            val_bool = float(val) > 0.5
                            GUIHandler.shader_inst.is_music_playing = val_bool
                            if PYGAME_AVAILABLE and GUIHandler.shader_inst.interstellar_music == "loaded":
                                if val_bool:
                                    pygame.mixer.music.play(loops=-1)
                                    pygame.mixer.music.set_volume(GUIHandler.shader_inst.music_volume)
                                else:
                                    pygame.mixer.music.stop()
                        elif key == 'random_tilt':
                            GUIHandler.shader_inst.is_tilted = True
                            GUIHandler.shader_inst.tilt_x = np.random.uniform(-np.pi / 2.5, np.pi / 2.5)
                            GUIHandler.shader_inst.tilt_z = np.random.uniform(-np.pi / 2.5, np.pi / 2.5)
                            GUIHandler.shader_inst.update_tilt_matrix()
                        elif key == 'camera_falling':
                            GUIHandler.shader_inst.camera_falling = float(val)
                            if float(val) <= 0.5:
                                GUIHandler.shader_inst.cam_dist = 22.0
                                GUIHandler.shader_inst.is_dead = False
                                if PYGAME_AVAILABLE and GUIHandler.shader_inst.is_music_playing and GUIHandler.shader_inst.interstellar_music == "loaded":
                                    pygame.mixer.music.set_volume(GUIHandler.shader_inst.music_volume)
                        elif key == 'spawn_object':
                            if GUIHandler.shader_inst.is_falling_complete:
                                GUIHandler.shader_inst.respawn_object()

                    response_data = {
                        "tilt_x": float(GUIHandler.shader_inst.tilt_x),
                        "tilt_z": float(GUIHandler.shader_inst.tilt_z),
                        "cam_dist": float(GUIHandler.shader_inst.cam_dist),
                        "disk_r_out": float(GUIHandler.shader_inst.disk_r_out),
                        "is_music_playing": bool(GUIHandler.shader_inst.is_music_playing),
                        "disk_mode": int(GUIHandler.shader_inst.disk_mode),
                        "palette_mode": int(GUIHandler.shader_inst.palette_mode),
                        "show_stars": int(GUIHandler.shader_inst.show_stars),
                        "show_blue": float(GUIHandler.shader_inst.show_blue),
                        "show_red": float(GUIHandler.shader_inst.show_red),
                        "show_gravity_grid": float(GUIHandler.shader_inst.show_gravity_grid),
                        "show_jets": float(GUIHandler.shader_inst.show_jets),
                        "kerr_metric": float(GUIHandler.shader_inst.kerr_metric),
                        "auto_orbit": float(GUIHandler.shader_inst.auto_orbit),
                        "camera_falling": float(GUIHandler.shader_inst.camera_falling),
                    }
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps(response_data).encode('utf-8'))
                else:
                    self.send_response(404)
                    self.end_headers()

        def run_server():
            server_address = ('', 8000)
            try:
                httpd = HTTPServer(server_address, GUIHandler)
                print("\n" + "=" * 55)
                print("🌐 Sci-Fi ПУЛЬТ КЕРУВАННЯ ЗАПУЩЕНО! 🌐")
                print("👉 Відкрий у браузері (або на телефоні): http://localhost:8000")
                print("=" * 55 + "\n")
                httpd.serve_forever()
            except Exception as e:
                print(f"[!] Не вдалося запустити веб-сервер керування: {e}")

        t = threading.Thread(target=run_server, daemon=True)
        t.start()

    def respawn_object(self):
        angle = np.random.uniform(0, 2 * np.pi)
        radius = np.random.uniform(12.0, 18.0)
        y_pos = np.random.uniform(-3.0, 3.0)

        self.falling_object_pos = np.array([
            radius * np.cos(angle),
            y_pos,
            radius * np.sin(angle)
        ], dtype='f4')

        self.falling_object_vel = np.array([
            -np.sin(angle) * np.random.uniform(0.1, 0.8),
            np.random.uniform(-0.2, 0.2),
            np.cos(angle) * np.random.uniform(0.1, 0.8)
        ], dtype='f4')

        self.is_falling_complete = False
        self.falling_object_active = True
        print("Зелений об'єкт з'явився! Спостерігайте за спагеттизацією.")

    def on_render(self, time, frame_time):
        self.ctx.clear(0.0, 0.0, 0.0)
        self.time = time
        rotation_speed = 1.5 * frame_time
        zoom_speed = 15.0 * frame_time

        if self.falling_object_active and not self.is_falling_complete:
            k_grav = 80.0
            pos = self.falling_object_pos
            r_sq = np.dot(pos, pos)
            r = np.sqrt(r_sq)
            if r > self.RS * 0.85:
                self.falling_object_vel += (-k_grav * pos / (r_sq * r)) * frame_time
                self.falling_object_pos += self.falling_object_vel * frame_time
            else:
                self.is_falling_complete = True
                print("Об'єкт остаточно розірвало гравітацією.")
                self.falling_object_pos = np.array([0.0, 1.0e10, 0.0], dtype='f4')

        current_death_time = -1.0
        if self.camera_falling > 0.5:
            if not self.is_dead:
                self.cam_dist -= 4.0 * frame_time
                if self.cam_dist <= 2.05:
                    self.cam_dist = 2.05
                    self.is_dead = True
                    self.death_time_start = time
                    print("\n" + "!" * 45)
                    print("               Y O U   D I E D               ")
                    print("!" * 45 + "\n")

                    if PYGAME_AVAILABLE:
                        # Програємо звук смерті
                        if self.death_sound is not None:
                            self.death_sound.play()

                        # Робимо аудіо-дакінг (глушимо музику до 10%)
                        if self.is_music_playing and self.interstellar_music == "loaded":
                            pygame.mixer.music.set_volume(0.1)

            else:
                current_death_time = time - self.death_time_start
                if current_death_time > 5.0:
                    self.is_dead = False
                    self.camera_falling = 0.0
                    self.cam_dist = 22.0
                    print("Відродження... Камера повернулась на безпечну орбіту.\n")

                    # Повертаємо гучність музики після відродження
                    if PYGAME_AVAILABLE and self.is_music_playing and self.interstellar_music == "loaded":
                        pygame.mixer.music.set_volume(self.music_volume)

        # Керування камерою
        if not self.camera_falling and not self.is_dead:
            if self.auto_orbit > 0.5:
                self.theta -= 0.15 * frame_time
                self.phi = 1.4 + np.sin(self.time * 0.2) * 0.3
            else:
                if self.wnd.is_key_pressed(self.wnd.keys.LEFT):
                    self.theta -= rotation_speed
                if self.wnd.is_key_pressed(self.wnd.keys.RIGHT):
                    self.theta += rotation_speed
                if self.wnd.is_key_pressed(self.wnd.keys.UP):
                    self.phi -= rotation_speed
                if self.wnd.is_key_pressed(self.wnd.keys.DOWN):
                    self.phi += rotation_speed

            if self.wnd.is_key_pressed(self.wnd.keys.W):
                self.cam_dist -= zoom_speed
            if self.wnd.is_key_pressed(self.wnd.keys.S):
                self.cam_dist += zoom_speed

        self.phi = max(0.05, min(3.09, self.phi))
        if not self.camera_falling and not self.is_dead:
            self.cam_dist = max(6.0, min(150.0, self.cam_dist))

        # Передача змінних у шейдер
        self.program['u_time'].value = self.time
        self.program['u_camera_params'].value = (self.theta, self.phi, self.cam_dist)
        self.program['u_toggles'].value = (float(self.show_stars), float(self.show_blue), float(self.show_red))
        # Передаємо u_toggles2 та інші
        self.program['u_toggles2'].value = (self.camera_falling, self.kerr_metric, 0.0)
        self.program['u_show_gravity_grid'].value = self.show_gravity_grid
        self.program['u_falling_object_active'].value = 1.0 if self.falling_object_active else 0.0
        self.program['u_falling_object_pos'].value = tuple(self.falling_object_pos)
        self.program['u_show_jets'].value = self.show_jets
        self.program['u_death_time'].value = float(current_death_time)
        self.program['u_disk_mode'].value = int(self.disk_mode)
        self.program['u_palette_mode'].value = int(self.palette_mode)
        self.program['u_disk_r_out'].value = float(self.disk_r_out)

        # ПЕРЕДАЧА СТАНУ ЗІРОК ТА HD ФОНУ
        self.program['u_stars_mode'].value = int(self.show_stars)
        self.program['u_has_bg_image'].value = float(self.has_bg_image)

        # Передаємо матрицю нахилу (Транспоновану для GLSL)
        self.program['u_bh_rotation'].write(self.bh_tilt_matrix.T.tobytes())

        self.vao.render()

    def on_key_event(self, key, action, modifiers):
        if action == self.wnd.keys.ACTION_PRESS:
            # --- СТАНДАРТНІ КЛАВІШІ (1-8) ---
            if key == self.wnd.keys.NUMBER_1:
                self.show_stars = (self.show_stars + 1) % 3
                if self.show_stars == 0:
                    print("Фон [1]: ВИМКНЕНО")
                elif self.show_stars == 1:
                    print("Фон [1]: МІНІМАЛІСТИЧНІ КРАПКИ")
                elif self.show_stars == 2:
                    if self.has_bg_image > 0.5:
                        print("Фон [1]: HD КАРТИНКА (bg.jpg)")
                    else:
                        print("Фон [1]: HD КАРТИНКА (Не знайдено bg.jpg, показую чорний фон)")

            elif key == self.wnd.keys.NUMBER_2:
                self.show_blue = 1.0 - self.show_blue
                if self.show_blue > 0.5:
                    print("Синя планета: УВІМКНЕНО")
                else:
                    print("Синя планета: ВИМКНЕНО")

            elif key == self.wnd.keys.NUMBER_3:
                self.show_red = 1.0 - self.show_red
                if self.show_red > 0.5:
                    print("Червона зірка: УВІМКНЕНО")
                else:
                    print("Червона зірка: ВИМКНЕНО")

            elif key == self.wnd.keys.NUMBER_4:
                self.show_gravity_grid = 1.0 - self.show_gravity_grid
                if self.show_gravity_grid > 0.5:
                    print("Гравітаційна сітка: УВІМКНЕНО")
                else:
                    print("Гравітаційна сітка: ВИМКНЕНО")

            elif key == self.wnd.keys.NUMBER_5:
                if self.is_falling_complete:
                    self.respawn_object()
                else:
                    self.falling_object_active = not self.falling_object_active

            elif key == self.wnd.keys.NUMBER_6:
                self.show_jets = 1.0 - self.show_jets
                if self.show_jets > 0.5:
                    print("Релятивістські джети: УВІМКНЕНО")
                else:
                    print("Релятивістські джети: ВИМКНЕНО")

            elif key == self.wnd.keys.NUMBER_7:
                self.camera_falling = 1.0 - self.camera_falling
                if self.camera_falling > 0.5:
                    print("Падіння камери: УВІМКНЕНО")
                else:
                    print("Падіння камери: ВИМКНЕНО")
                    self.cam_dist = 22.0
                    self.is_dead = False
                    if PYGAME_AVAILABLE and self.is_music_playing and self.interstellar_music == "loaded":
                        pygame.mixer.music.set_volume(self.music_volume)

            elif key == self.wnd.keys.NUMBER_8:
                self.kerr_metric = 1.0 - self.kerr_metric
                if self.kerr_metric > 0.5:
                    print("Метрика Керра: УВІМКНЕНО")
                else:
                    print("Метрика Керра: ВИМКНЕНО")

            elif key == self.wnd.keys.NUMBER_9:
                self.disk_mode = 1 if self.disk_mode != 1 else 0
                if self.disk_mode == 1:
                    print("Форма диска: [9] ГЛАДКИЙ 3D")
                else:
                    print("Форма диска: [Вимкнено] 2D")

            elif key == self.wnd.keys.NUMBER_0:
                self.disk_mode = 2 if self.disk_mode != 2 else 0
                if self.disk_mode == 2:
                    print("Форма диска: [0] CINEMATIC 3D")
                else:
                    print("Форма диска: [Вимкнено] 2D")

            elif key == self.wnd.keys.MINUS:
                self.disk_mode = 3 if self.disk_mode != 3 else 0
                if self.disk_mode == 3:
                    print("Форма диска: [-] EXTREME 3D")
                else:
                    print("Форма диска: [Вимкнено] 2D")

            elif key == self.wnd.keys.M:
                self.palette_mode = 1 if self.palette_mode != 1 else 0
                if self.palette_mode == 1:
                    print("Фільтр диска: [M] EHT M87* (Темно-червона)")
                else:
                    print("Фільтр диска: [0 Замовч.] Cinematic")

            elif key == self.wnd.keys.B:
                self.palette_mode = 2 if self.palette_mode != 2 else 0
                if self.palette_mode == 2:
                    print("Фільтр диска: [B] ТУСКЛА СРІБЛЯСТО-МІДНА")
                else:
                    print("Фільтр диска: [0 Замовч.] Cinematic")

            elif key == self.wnd.keys.C:
                self.auto_orbit = 1.0 - self.auto_orbit
                if self.auto_orbit > 0.5:
                    print("Кінематографічний обліт [C]: УВІМКНЕНО")
                else:
                    print("Кінематографічний обліт [C]: ВИМКНЕНО")

            elif key == self.wnd.keys.T:
                self.is_tilted = not self.is_tilted
                if self.is_tilted:
                    self.tilt_x = np.random.uniform(-np.pi / 2.5, np.pi / 2.5)
                    self.tilt_z = np.random.uniform(-np.pi / 2.5, np.pi / 2.5)
                    self.update_tilt_matrix()
                    print("Нахил системи [T]: УВІМКНЕНО (Рандомна генерація)")
                else:
                    self.tilt_x = 0.0
                    self.tilt_z = 0.0
                    self.bh_tilt_matrix = np.eye(3, dtype='f4')
                    print("Нахил системи [T]: ВИМКНЕНО (Оригінальна площина)")

            elif key == self.wnd.keys.I:
                self.is_music_playing = not self.is_music_playing
                if self.is_music_playing:
                    if self.interstellar_music == "loaded":
                        pygame.mixer.music.play(loops=-1)
                        pygame.mixer.music.set_volume(self.music_volume)
                    print("Музика Interstellar [I]: УВІМКНЕНО")
                else:
                    if self.interstellar_music == "loaded":
                        pygame.mixer.music.stop()
                    print("Музика Interstellar [I]: ВИМКНЕНО")


if __name__ == '__main__':
    mglw.run_window_config(BlackHoleShader)