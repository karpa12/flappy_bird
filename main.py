from pygame import *
from random import randint
import sounddevice as sd
import numpy as np

# --- НАЛАШТУВАННЯ ---
W, H = 1200, 800
FPS = 60

C_BG = 'sky blue'
C_PLAYER = 'orange'
C_PIPE = 'green'
C_TEXT = 'white'
C_LOSE = 'red'

GRAVITY = 0.5
JUMP_FORCE = -10
PIPE_SPEED = 5
PIPE_GAP = 220
PIPE_DIST = 400

VOICE_SENSITIVITY = 15
voice_jump_triggered = False


def audio_callback(indata, frames, time, status):
    global voice_jump_triggered
    volume = np.linalg.norm(indata) * 10
    if volume > VOICE_SENSITIVITY:
        voice_jump_triggered = True


init()
window = display.set_mode((W, H))
display.set_caption("Voice Flappy Bird (Knockback Mode)")
clock = time.Clock()
font_score = font.Font(None, 100)
font_ui = font.Font(None, 50)


def create_pipe(x):
    h = randint(100, H - PIPE_GAP - 100)
    top = Rect(x, 0, 80, h)
    bottom = Rect(x, h + PIPE_GAP, 80, H - (h + PIPE_GAP))
    return [top, bottom]


def reset_game():
    # Повертаємо пташку на стартову позицію (x=150)
    player = Rect(150, H // 2 - 30, 60, 60)
    pipes = []
    score = 0
    for i in range(4):
        pipes.extend(create_pipe(W + i * PIPE_DIST))
    return player, 0, pipes, score, True


player, velocity, pipes, score, active = reset_game()
running = True
is_hit = False  # Змінна, щоб знати, чи нас зараз б'ють

# --- ЗАПУСК МІКРОФОНА ---
try:
    stream = sd.InputStream(callback=audio_callback)
    stream.start()
    print("Мікрофон працює!")
except Exception as e:
    print("Помилка мікрофона (але гра працюватиме на Space):", e)

# --- ГОЛОВНИЙ ЦИКЛ ---
while running:
    for e in event.get():
        if e.type == QUIT:
            running = False

        if e.type == KEYDOWN:
            if e.key == K_SPACE:
                if active:
                    velocity = JUMP_FORCE
                else:
                    player, velocity, pipes, score, active = reset_game()

        if e.type == MOUSEBUTTONDOWN:
            if active:
                velocity = JUMP_FORCE
            else:
                player, velocity, pipes, score, active = reset_game()

    # Обробка стрибка голосом
    if voice_jump_triggered:
        if active:
            velocity = JUMP_FORCE
        voice_jump_triggered = False

    window.fill(C_BG)

    if active:
        velocity += GRAVITY
        player.y += int(velocity)

        # Генерація нових труб
        if pipes and pipes[-1].x < W - PIPE_DIST:
            pipes.extend(create_pipe(pipes[-1].x + PIPE_DIST))

        is_hit = False  # Скидаємо статус удару перед перевіркою

        for pipe in pipes[:]:
            pipe.x -= PIPE_SPEED
            draw.rect(window, C_PIPE, pipe)

            # Видалення старих труб і нарахування балів
            if pipe.right < 0:
                pipes.remove(pipe)
                score += 0.5

            # --- НОВА ЛОГІКА УДАРУ ---
            if player.colliderect(pipe):
                player.x -= 10  # Відкидуємо назад!
                is_hit = True  # Запам'ятовуємо, що нас б'ють (для зміни кольору)
                if score > 0:
                    score -= 0.1  # Трохи знімаємо очки за помилку
            # -------------------------

        # --- НОВА ЛОГІКА ПРОГРАШУ ---
        # Програємо, якщо впали, злетіли високо АБО нас виштовхали за лівий край
        if player.top < 0 or player.bottom >= H or player.right < 0:
            active = False
        # ----------------------------

        # Малюємо пташку (Червона, якщо б'ють, Помаранчева - якщо все ок)
        if is_hit:
            draw.rect(window, C_LOSE, player)
        else:
            draw.rect(window, C_PLAYER, player)

        # Малюємо рахунок
        score_surf = font_score.render(str(int(score)), True, C_TEXT)
        window.blit(score_surf, (W // 2 - score_surf.get_width() // 2, 50))

        # Підказка про мікрофон
        mic_text = font_ui.render("MIC ON", True, (255, 255, 255))
        window.blit(mic_text, (10, 10))

    else:
        # Екран програшу
        for pipe in pipes:
            draw.rect(window, C_PIPE, pipe)
        draw.rect(window, C_LOSE, player)

        t_over = font_score.render("GAME OVER", True, C_LOSE)
        t_info = font_ui.render("Крикни або натисни SPACE", True, 'black')
        t_score = font_ui.render(f"Score: {int(score)}", True, 'black')

        window.blit(t_over, (W // 2 - t_over.get_width() // 2, H // 2 - 80))
        window.blit(t_score, (W // 2 - t_score.get_width() // 2, H // 2 + 10))
        window.blit(t_info, (W // 2 - t_info.get_width() // 2, H // 2 + 60))

    display.update()
    clock.tick(FPS)

stream.stop()
stream.close()
quit()