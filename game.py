import pygame
import random
import sys
import string
import math

# 초기화
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("typocalypse")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 32)  # 기존 20 → 32
word_spawn_delay = 1000  # 밀리초 단위 (1초)
last_spawn_time = pygame.time.get_ticks()

# 색상
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

EFFECT_DURATION = 500

# 랜덤 텍스트 생성 함수
def generate_random_text():
    length = random.randint(4, 6)
    chars = (
        string.ascii_letters + string.digits + string.punctuation + "·»→←↑↓"
    )
    return ''.join(random.choice(chars) for _ in range(length))

def create_word():
    text = generate_random_text()
    x = random.randint(50, WIDTH - 150)
    y = 0
    return {"text": text, "x": x, "y": y}

# 게임 초기화 함수
def reset_game():
    return {
        "active_words": [],
        "score": 0,
        "lives": 3,
        "typed_text": "",
        "word_speed": 1,
        "last_spawn_time": pygame.time.get_ticks()-2000,
        "word_spawn_delay": 3000,
        "effects": {}
    }

# 대기 화면
def draw_start_screen():
    screen.fill(WHITE)
    msg = font.render("press space to start", True, BLACK)
    screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
    pygame.display.flip()


# 게임 오버 화면
def draw_game_over_screen(score):
    screen.fill(BLACK)
    msg1 = font.render("Game Over", True, WHITE)
    msg2 = font.render(f"Score: {score}", True, WHITE)
    msg3 = font.render("press space to restart", True, WHITE)

    screen.blit(msg1, msg1.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))
    screen.blit(msg2, msg2.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
    screen.blit(msg3, msg3.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 60)))
    pygame.display.flip()


# 시작 대기
waiting_to_start = True
game_state = None

while True:
    if waiting_to_start:
        draw_start_screen()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                game_state = reset_game()
                waiting_to_start = False
        continue

    # 게임 실행 중
    screen.fill(WHITE)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                game_state["typed_text"] = game_state["typed_text"][:-1]
            elif event.key == pygame.K_RETURN:
                matched = None
                for word in game_state["active_words"]:
                    if game_state["typed_text"] == word["text"]:
                        matched = word
                        break
                if matched:
                    game_state["effects"][matched["text"]] = pygame.time.get_ticks()
                    # game_state["active_words"].remove(matched)
                    game_state["score"] += 1
                game_state["typed_text"] = ""
            elif event.key == pygame.K_SPACE:
                game_state["typed_text"] += '·'
            elif event.key == pygame.K_TAB:
                game_state["typed_text"] += '»'
            elif event.key == pygame.K_UP:
                game_state["typed_text"] += '↑'
            elif event.key == pygame.K_DOWN:
                game_state["typed_text"] += '↓'
            elif event.key == pygame.K_LEFT:
                game_state["typed_text"] += '←'
            elif event.key == pygame.K_RIGHT:
                game_state["typed_text"] += '→'

            else:
                game_state["typed_text"] += event.unicode

    # 단어 이동
    for word in game_state["active_words"]:
        if word["text"] in list(game_state["effects"].keys()):
            continue
        word["y"] += game_state["word_speed"]
        if word["y"] > HEIGHT:
            game_state["active_words"].remove(word)
            game_state["lives"] -= 1

    # 시간 간격에 따라 새로운 단어 생성
    current_time = pygame.time.get_ticks()
    if current_time - game_state["last_spawn_time"] >= game_state["word_spawn_delay"]:
        game_state["active_words"].append(create_word())
        game_state["last_spawn_time"] = current_time

    # 게임 오버 처리
    if game_state["lives"] <= 0:
        draw_game_over_screen(game_state["score"])
        # 다시 시작 대기
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    game_state = reset_game()
                    waiting_to_start = False
                    break
            else:
                continue
            break
        continue

    # 단어 출력
    for word in game_state["active_words"]:
        # word_surface = font.render(word["text"], True, BLACK)
        # screen.blit(word_surface, (word["x"], word["y"]))
        alpha = max(50, 255 - int(word["y"] / HEIGHT * 255))

        # 배경 사각형 크기 계산 (글자 크기 + 여백)
        text_surface = font.render(word["text"], True, (0, 0, 0))
        text_rect = text_surface.get_rect(topleft=(word["x"], word["y"]))
        padding_x, padding_y = 6, 4
        bg_rect = pygame.Rect(
            text_rect.left - padding_x,
            text_rect.top - padding_y,
            text_rect.width + padding_x * 2,
            text_rect.height + padding_y * 2,
        )

        #효과
        if word["text"] in game_state["effects"]:
            elapsed = current_time - game_state["effects"][word["text"]]
            if elapsed > EFFECT_DURATION:
                # 효과 끝났으면 단어 제거 및 효과 삭제
                game_state["active_words"].remove(word)
                del game_state["effects"][word["text"]]
                continue
            else:
                # 깜빡임 효과: 시간에 따라 알파 조절 (0~255 사이를 왕복)
                alpha = 255 if (elapsed // 100) % 2 == 0 else 100

        # 배경 사각형 (반투명 색상)
        bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
        bg_surface.fill((200, 200, 255, alpha))  # 연한 파랑 배경 + 투명도

        screen.blit(bg_surface, (bg_rect.left, bg_rect.top))

        # 글자 본체 출력
        text_surface.set_alpha(alpha)
        screen.blit(text_surface, (word["x"], word["y"]))

    # 타이핑한 글자 출력 (배경 박스 포함)
    input_box_rect = pygame.Rect(15, HEIGHT - 70, 400, 50)
    pygame.draw.rect(screen, (230, 230, 230), input_box_rect, border_radius=8)
    pygame.draw.rect(screen, BLACK, input_box_rect, 2, border_radius=8)

    input_surface = font.render(game_state["typed_text"], True, BLACK)
    screen.blit(input_surface, (input_box_rect.x + 10, input_box_rect.y + 10))

    # 점수, 생명 출력
    score_surface = font.render(f"Score: {game_state['score']}", True, BLACK)
    lives_surface = font.render(f"Lives: {game_state['lives']}", True, BLACK)
    screen.blit(score_surface, (20, 20))
    screen.blit(lives_surface, (WIDTH - lives_surface.get_width() - 20, 20))

    pygame.display.flip()
    clock.tick(60)
