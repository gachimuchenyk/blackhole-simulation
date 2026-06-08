# Sci-Fi Black Hole Simulation: Director's Cut 🌌

An interactive, real-time 3D simulation of a black hole built with Python and OpenGL (`moderngl`). This project uses advanced **Raymarching** techniques to render gravitational lensing, the Kerr metric (frame-dragging), and a volumetric accretion disk. 

A unique feature of this project is the **built-in local web server** that allows you to control the simulation in real-time using a smartphone or a browser like a sci-fi dashboard!

## ✨ Key Features

* **Advanced Graphics:** Real-time Raymarching using GLSL shaders.
* **Physics-based Rendering:** Simulates Kerr metric, relativistic jets, and gravitational space distortion (grid).
* **Interactive Accretion Disk:** Multiple rendering modes (2D, Smooth 3D, Cinematic 3D, Extreme 3D) and color palettes (EHT M87*, Cinematic, Copper).
* **Spaghettification:** Drop a test object into the singularity and watch it get torn apart by tidal forces.
* **Web Remote Control:** Hosts a local web UI (`http://localhost:8000`) to tweak parameters, camera angles, and triggers on the fly.
* **Immersive Audio:** Integrated `pygame` audio support with background themes and sound effects (e.g., audio ducking during singularity fall).

## 🛠️ Requirements

Make sure you have a dedicated GPU for hardware acceleration. Install the required dependencies:

```bash
pip install -r requirements.txt

Expected dependencies (requirements.txt):

    numpy

    moderngl

    moderngl-window

    pygame (for audio)

    Pillow (for HD background textures)

Note: You will also need your audio assets (death3.wav, interstellar.ogg) and a background image (bg.png) in the root directory.
🚀 How to Run

    Clone the repository and navigate to the folder.

    Run the main Python script:
    python BlackHole.py
Look at the terminal output. It will start a local web server.

    Open your browser and go to http://localhost:8000 to access the Sci-Fi Controller Panel.

🎮 Controls
Web Interface (Recommended)

Use the web dashboard to control:

    Camera tilt and distance.

    Visual toggles (Jets, Gravity Grid, Stars, Kerr Metric).

    Cinematic auto-orbit and random tilt generation.

    Dropping test objects and camera falling sequence.

Keyboard Shortcuts

    Arrows - Rotate camera (Theta/Phi)

    W / S - Zoom In/Out

    1 - Toggle Stars / HD Background

    4 - Toggle Gravity Grid

    5 - Spawn a falling object (Spaghettification)

    7 - Trigger Singularity Fall Sequence

    9 / 0 / - - Switch Accretion Disk modes

    M / B - Switch Color Palettes

    I - Toggle Music

Created as an interactive physics & computer vision visualization project.
