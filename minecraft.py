from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random
import math

app = Ursina()

# -------------------------
# Textures
# -------------------------
textures = {
    'grass': 'grass.png',
    'dirt': 'dirt.png',
    'stone': 'stone.png'
}

# -------------------------
# Store blocks
# -------------------------
blocks = []

# -------------------------
# Create a block
# -------------------------
def make_block(position=(0,0,0), type='grass'):
    block = Entity(
        model='cube',
        position=position,
        texture=textures[type],
        collider='box'
    )
    blocks.append(block)
    return block

# -------------------------
# Generate world with 3 hills
# -------------------------
def generate_world(world_size=20, max_hill_height=3):
    """
    Creates terrain with at most 3 hills
    """
    # Random hill centers
    hill_centers = [
        (random.randint(3, world_size-4), random.randint(3, world_size-4))
        for _ in range(3)
    ]

    for x in range(world_size):
        for z in range(world_size):
            # Base ground height
            y = 1

            # Check if near a hill center
            for hx, hz in hill_centers:
                dist = math.sqrt((x - hx)**2 + (z - hz)**2)
                if dist < 5:  # radius of hill
                    hill_height = int((5 - dist) * max_hill_height / 5)
                    y += hill_height

            # Place top grass block
            make_block(position=(x, y, z), type='grass')

            # Place dirt below grass
            for i in range(y-1, 0, -1):
                make_block(position=(x, i, z), type='dirt')

            # Place stone under dirt (optional for deep layers)
            for i in range(0, -3, -1):
                make_block(position=(x, i, z), type='stone')

# -------------------------
# Generate the world
# -------------------------
generate_world(world_size=20, max_hill_height=3)

# -------------------------
# Player spawn
# -------------------------
# Spawn on highest block at (0,0)
highest_y = max([b.position.y for b in blocks if b.position.x == 0 and b.position.z == 0])
player = FirstPersonController()
player.position = Vec3(0, highest_y + 2, 0)
player.gravity = 0.5
player.speed = 5

# -------------------------
# Block selection
# -------------------------
selected_block_type = 'grass'
hovered_block = None

# -------------------------
# Instructions GUI
# -------------------------
instructions = Text(
    text='1: Grass  2: Dirt  3: Stone  |  Left Click: Place  Right Click: Remove',
    origin=(0,0),
    position=window.top_left + Vec2(0.02, -0.05),  # top-left corner with margin
    scale=1.2,
    background=True,
    color=color.white
)

# -------------------------
# Show FPS counter
# -------------------------
window.fps_counter.enabled = True

# -------------------------
# Handle input
# -------------------------
def input(key):
    global selected_block_type

    # Change block type
    if key == '1':
        selected_block_type = 'grass'
    elif key == '2':
        selected_block_type = 'dirt'
    elif key == '3':
        selected_block_type = 'stone'

    # Place block
    if key == 'left mouse down' and hovered_block:
        new_pos = hovered_block.position + mouse.normal
        make_block(position=new_pos, type=selected_block_type)

    # Remove block
    if key == 'right mouse down' and hovered_block:
        if hovered_block in blocks:
            destroy(hovered_block)
            blocks.remove(hovered_block)

# -------------------------
# Update hovered block
# -------------------------
def update():
    global hovered_block
    hovered_block = None
    for b in blocks:
        if b.hovered:
            hovered_block = b
            break

# -------------------------
# Run the app
# -------------------------
app.run()
