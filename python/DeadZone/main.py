import pygame
import random

pygame.init()

# Screen
WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("DEAD ZONE - Zombie Survival")
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
GREEN = (0, 200, 100)
RED = (220, 40, 40)
YELLOW = (255, 220, 0)
BLACK = (25, 25, 25)
PURPLE = (150, 50, 200)
BLUE = (30, 100, 200)
GRAY = (80, 80, 80)

# Fonts
font = pygame.font.SysFont(None, 40)
title_font = pygame.font.SysFont(None, 85)
small_font = pygame.font.SysFont(None, 30)

# Game state
state = "menu"


# Button function
def draw_button(text, rect, mouse_pos):

    color = BLUE if rect.collidepoint(mouse_pos) else GRAY

    pygame.draw.rect(screen, color, rect, border_radius=10)

    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)

    text_surface = font.render(text, True, WHITE)

    screen.blit(
        text_surface,
        text_surface.get_rect(center=rect.center)
    )


# Text function
def draw_text(text, selected_font, color, x, y):

    surface = selected_font.render(text, True, color)
    rect = surface.get_rect(center=(x, y))

    screen.blit(surface, rect)


# Spawn zombie
def spawn_zombie():

    side = random.randint(0, 3)

    if side == 0:
        pos = pygame.Vector2(random.randint(0, WIDTH), 0)

    elif side == 1:
        pos = pygame.Vector2(random.randint(0, WIDTH), HEIGHT)

    elif side == 2:
        pos = pygame.Vector2(0, random.randint(0, HEIGHT))

    else:
        pos = pygame.Vector2(WIDTH, random.randint(0, HEIGHT))

    zombie_type = random.choice(["normal", "runner", "tank"])

    if zombie_type == "normal":
        color = RED
        speed = 180
        health = 3
        radius = 20

    elif zombie_type == "runner":
        color = YELLOW
        speed = 100
        health = 1
        radius = 15

    else:
        color = PURPLE
        speed = 55
        health = 3
        radius = 25

    zombies.append({
        "pos": pos,
        "health": health,
        "speed": speed,
        "color": color,
        "radius": radius
    })


# Reset game
def reset_game():

    global player_pos, player_health
    global bullets, zombies, score
    global ammo, is_reloading, reload_timer
    global shoot_timer, spawn_timer, attack_timer

    player_pos = pygame.Vector2(450, 300)
    player_health = 100

    bullets = []
    zombies = []

    score = 0
    ammo = 30

    is_reloading = False
    reload_timer = 0

    shoot_timer = 0
    spawn_timer = 0
    attack_timer = 0

    for i in range(3):
        spawn_zombie()


# Initialize game
player_speed = 300
bullet_speed = 600

shoot_delay = 0.3

spawn_delay = 2

attack_range = 35
attack_delay = 1

magazine_size = 30
reload_duration = 2

reset_game()


# Buttons
start_button = pygame.Rect(325, 250, 250, 55)
instructions_button = pygame.Rect(325, 330, 250, 55)
exit_button = pygame.Rect(325, 410, 250, 55)

back_button = pygame.Rect(325, 480, 250, 55)

restart_button = pygame.Rect(325, 360, 250, 55)
menu_button = pygame.Rect(325, 430, 250, 55)


# Main game loop
running = True

while running:

    dt = clock.tick(60) / 1000

    mouse_pos = pygame.mouse.get_pos()

    # EVENTS
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Main menu events
        if state == "menu":

            if event.type == pygame.MOUSEBUTTONDOWN:

                if start_button.collidepoint(event.pos):

                    reset_game()
                    state = "game"

                elif instructions_button.collidepoint(event.pos):

                    state = "instructions"

                elif exit_button.collidepoint(event.pos):

                    running = False

        # Instructions events
        elif state == "instructions":

            if event.type == pygame.MOUSEBUTTONDOWN:

                if back_button.collidepoint(event.pos):

                    state = "menu"

        # Game events
        elif state == "game":

            if event.type == pygame.MOUSEBUTTONDOWN:

                # Shooting
                if (
                    event.button == 1
                    and shoot_timer >= shoot_delay
                    and ammo > 0
                    and not is_reloading
                ):

                    direction = (
                        pygame.Vector2(event.pos) - player_pos
                    )

                    if direction.length_squared() > 0:

                        direction = direction.normalize()

                        bullets.append({
                            "pos": pygame.Vector2(player_pos),
                            "dir": direction
                        })

                        ammo -= 1
                        shoot_timer = 0

            # Reload
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_r:

                    if ammo < magazine_size and not is_reloading:

                        is_reloading = True
                        reload_timer = 0

        # Game over events
        elif state == "game_over":

            if event.type == pygame.MOUSEBUTTONDOWN:

                if restart_button.collidepoint(event.pos):

                    reset_game()
                    state = "game"

                elif menu_button.collidepoint(event.pos):

                    state = "menu"

    # GAME UPDATE
    if state == "game":

        shoot_timer += dt
        spawn_timer += dt

        # Player movement
        keys = pygame.key.get_pressed()

        direction = pygame.Vector2(0, 0)

        if keys[pygame.K_w]:
            direction.y -= 1

        if keys[pygame.K_s]:
            direction.y += 1

        if keys[pygame.K_a]:
            direction.x -= 1

        if keys[pygame.K_d]:
            direction.x += 1

        if direction.length_squared() > 0:

            direction = direction.normalize()

        player_pos += direction * player_speed * dt

        player_pos.x = max(20, min(WIDTH - 20, player_pos.x))
        player_pos.y = max(20, min(HEIGHT - 20, player_pos.y))

        # Reload system
        if is_reloading:

            reload_timer += dt

            if reload_timer >= reload_duration:

                ammo = magazine_size
                is_reloading = False
                reload_timer = 0

        # Zombie spawning
        if spawn_timer >= spawn_delay:

            spawn_zombie()
            spawn_timer = 0

        # Zombie movement
        player_attacked = False

        for zombie in zombies:

            zombie_direction = player_pos - zombie["pos"]
            distance = zombie_direction.length()

            if distance <= attack_range:

                player_attacked = True

            elif distance > 0:

                zombie_direction = zombie_direction.normalize()

                zombie["pos"] += (
                    zombie_direction * zombie["speed"] * dt
                )

        # Player damage
        if player_attacked:

            attack_timer += dt

            if attack_timer >= attack_delay:

                player_health -= 10
                attack_timer = 0

        else:

            attack_timer = 0

        # Bullet movement and collision
        for bullet in bullets[:]:

            bullet["pos"] += bullet["dir"] * bullet_speed * dt

            if not (
                0 <= bullet["pos"].x <= WIDTH
                and 0 <= bullet["pos"].y <= HEIGHT
            ):

                bullets.remove(bullet)
                continue

            for zombie in zombies[:]:

                distance = bullet["pos"].distance_to(zombie["pos"])

                if distance < zombie["radius"] + 5:

                    zombie["health"] -= 1
                    bullets.remove(bullet)

                    if zombie["health"] <= 0:

                        zombies.remove(zombie)
                        score += 10

                    break

        # Game over
        if player_health <= 0:

            player_health = 0
            state = "game_over"

    # DRAWING
    screen.fill(BLACK)

    # MAIN MENU
    if state == "menu":

        draw_text(
            "DEAD ZONE",
            title_font,
            RED,
            WIDTH // 2,
            130
        )

        draw_text(
            "ZOMBIE SURVIVAL",
            font,
            WHITE,
            WIDTH // 2,
            190
        )

        draw_button("START GAME", start_button, mouse_pos)

        draw_button("INSTRUCTIONS", instructions_button, mouse_pos)

        draw_button("EXIT", exit_button, mouse_pos)

    # INSTRUCTIONS
    elif state == "instructions":

        draw_text(
            "HOW TO PLAY",
            title_font,
            RED,
            WIDTH // 2,
            100
        )

        instructions = [
            "W - Move Up",
            "S - Move Down",
            "A - Move Left",
            "D - Move Right",
            "Mouse Click - Shoot",
            "R - Reload",
            "Kill Zombies to Earn Points",
            "Survive as Long as Possible!"
        ]

        for i, instruction in enumerate(instructions):

            draw_text(
                instruction,
                font,
                WHITE,
                WIDTH // 2,
                190 + i * 38
            )

        draw_button("BACK", back_button, mouse_pos)

    # GAME SCREEN
    elif state in ("game", "game_over"):

        # Player
        pygame.draw.rect(
            screen,
            GREEN,
            (
                int(player_pos.x - 20),
                int(player_pos.y - 20),
                40,
                40
            )
        )

        # Zombies
        for zombie in zombies:

            pygame.draw.circle(
                screen,
                zombie["color"],
                (
                    int(zombie["pos"].x),
                    int(zombie["pos"].y)
                ),
                zombie["radius"]
            )

            if zombie["health"] > 1:

                pygame.draw.rect(
                    screen,
                    WHITE,
                    (
                        int(zombie["pos"].x - 20),
                        int(zombie["pos"].y - zombie["radius"] - 10),
                        40,
                        5
                    )
                )

                pygame.draw.rect(
                    screen,
                    GREEN,
                    (
                        int(zombie["pos"].x - 20),
                        int(zombie["pos"].y - zombie["radius"] - 10),
                        int(40 * zombie["health"] / 3),
                        5
                    )
                )

        # Bullets
        for bullet in bullets:

            pygame.draw.circle(
                screen,
                YELLOW,
                (
                    int(bullet["pos"].x),
                    int(bullet["pos"].y)
                ),
                5
            )

        # Health bar
        pygame.draw.rect(screen, WHITE, (20, 20, 200, 25))

        pygame.draw.rect(
            screen,
            GREEN,
            (20, 20, player_health * 2, 25)
        )

        # Information
        screen.blit(
            font.render(f"HP: {player_health}", True, WHITE),
            (240, 15)
        )

        screen.blit(
            font.render(f"Score: {score}", True, WHITE),
            (700, 15)
        )

        screen.blit(
            font.render(f"Zombies: {len(zombies)}", True, WHITE),
            (20, 60)
        )

        screen.blit(
            font.render(f"Ammo: {ammo}/{magazine_size}", True, YELLOW),
            (700, 60)
        )

        if is_reloading:

            draw_text(
                "RELOADING...",
                font,
                YELLOW,
                WIDTH // 2,
                60
            )

        # GAME OVER SCREEN
        if state == "game_over":

            pygame.draw.rect(
                screen,
                BLACK,
                (200, 150, 500, 360),
                border_radius=15
            )

            draw_text(
                "GAME OVER",
                title_font,
                RED,
                WIDTH // 2,
                220
            )

            draw_text(
                f"Final Score: {score}",
                font,
                WHITE,
                WIDTH // 2,
                300
            )

            draw_button("PLAY AGAIN", restart_button, mouse_pos)

            draw_button("MAIN MENU", menu_button, mouse_pos)

    pygame.display.flip()

pygame.quit()