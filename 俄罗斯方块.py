import pygame
import random

# 初始化Pygame
pygame.init()

# 游戏基础设置
BLOCK_SIZE = 30
BOARD_WIDTH = 10
BOARD_HEIGHT = 20
SIDE_WIDTH = 160
SCREEN_WIDTH = BLOCK_SIZE * BOARD_WIDTH + SIDE_WIDTH
SCREEN_HEIGHT = BLOCK_SIZE * BOARD_HEIGHT

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (35, 35, 35)
LINE_COLOR = (70, 70, 70)

COLORS = [
    (0, 255, 255),    # 青色 I
    (255, 0, 255),    # 紫色 T
    (0, 255, 0),      # 绿色 L
    (255, 255, 0),    # 黄色 O
    (255, 165, 0),    # 橙色 J
    (0, 0, 255),      # 蓝色 Z
    (255, 0, 0)       # 红色 S
]

# 7种方块形状
SHAPES = [
    [[1, 1, 1, 1]],
    [[0, 1, 0], [1, 1, 1]],
    [[0, 0, 1], [1, 1, 1]],
    [[1, 1], [1, 1]],
    [[1, 0, 0], [1, 1, 1]],
    [[1, 1, 0], [0, 1, 1]],
    [[0, 1, 1], [1, 1, 0]]
]

class Tetromino:
    def __init__(self):
        self.shape = random.choice(SHAPES)
        self.color = random.choice(COLORS)
        self.x = BOARD_WIDTH // 2 - len(self.shape[0]) // 2
        self.y = 0

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("俄罗斯方块")
        self.clock = pygame.time.Clock()
        self.board = [[BLACK for _ in range(BOARD_WIDTH)] for _ in range(BOARD_HEIGHT)]
        self.current_piece = Tetromino()
        self.game_over = False
        self.score = 0
        self.fall_time = 0
        self.base_speed = 0.5    # 初始下落间隔
        self.min_speed = 0.12    # 最快速度上限
        self.total_lines = 0     # 累计消行数

    def draw_board(self):
        # 左侧游戏区域
        for y in range(BOARD_HEIGHT):
            for x in range(BOARD_WIDTH):
                pygame.draw.rect(self.screen, self.board[y][x],
                                (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE - 1, BLOCK_SIZE - 1))
        # 中间分割线
        split_x = BOARD_WIDTH * BLOCK_SIZE
        pygame.draw.rect(self.screen, LINE_COLOR, (split_x, 0, 3, SCREEN_HEIGHT))
        # 右侧积分区背景
        pygame.draw.rect(self.screen, GRAY, (split_x + 3, 0, SIDE_WIDTH - 3, SCREEN_HEIGHT))

    def draw_piece(self):
        for y, row in enumerate(self.current_piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    px = self.current_piece.x + x
                    py = self.current_piece.y + y
                    pygame.draw.rect(self.screen, self.current_piece.color,
                                    (px * BLOCK_SIZE, py * BLOCK_SIZE, BLOCK_SIZE - 1, BLOCK_SIZE - 1))

    def check_collision(self, dx=0, dy=0, shape=None):
        shape = shape or self.current_piece.shape
        for y, row in enumerate(shape):
            for x, cell in enumerate(row):
                if cell:
                    nx = self.current_piece.x + x + dx
                    ny = self.current_piece.y + y + dy
                    if nx < 0 or nx >= BOARD_WIDTH or ny >= BOARD_HEIGHT:
                        return True
                    if ny >= 0 and self.board[ny][nx] != BLACK:
                        return True
        return False

    def rotate_piece(self):
        rotated = list(zip(*self.current_piece.shape[::-1]))
        if not self.check_collision(shape=rotated):
            self.current_piece.shape = rotated

    def lock_piece(self):
        for y, row in enumerate(self.current_piece.shape):
            for x, cell in enumerate(row):
                if cell:
                    px = self.current_piece.x + x
                    py = self.current_piece.y + y
                    self.board[py][px] = self.current_piece.color
        self.clear_lines()
        self.current_piece = Tetromino()
        if self.check_collision():
            self.game_over = True

    def clear_lines(self):
        lines_cleared = 0
        for y in range(BOARD_HEIGHT):
            if all(c != BLACK for c in self.board[y]):
                lines_cleared += 1
                del self.board[y]
                self.board.insert(0, [BLACK] * BOARD_WIDTH)
        # 计分
        if lines_cleared == 1:
            self.score += 100
        elif lines_cleared == 2:
            self.score += 300
        elif lines_cleared == 3:
            self.score += 500
        elif lines_cleared >= 4:
            self.score += 800
        # 累计消行 + 提速
        if lines_cleared > 0:
            self.total_lines += lines_cleared
            # 每消10行加速一次
            add_speed = self.total_lines / 10 * 0.03
            self.fall_speed = max(self.min_speed, self.base_speed - add_speed)

    def draw_score(self):
        # 右侧只显示积分
        font = pygame.font.SysFont(None, 50)
        side_x = BOARD_WIDTH * BLOCK_SIZE + 25
        score_text = font.render(f"分数：{self.score}", True, WHITE)
        self.screen.blit(score_text, (side_x, 60))

    def draw_game_over(self):
        font = pygame.font.SysFont(None, 60)
        text = font.render("游戏结束!", True, WHITE)
        self.screen.blit(text, (BOARD_WIDTH * BLOCK_SIZE // 2 - 70, SCREEN_HEIGHT // 2 - 30))

    def run(self):
        self.fall_speed = self.base_speed
        while True:
            current_time = pygame.time.get_ticks() / 1000
            self.screen.fill(BLACK)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.KEYDOWN and not self.game_over:
                    if event.key == pygame.K_LEFT and not self.check_collision(dx=-1):
                        self.current_piece.x -= 1
                    if event.key == pygame.K_RIGHT and not self.check_collision(dx=1):
                        self.current_piece.x += 1
                    if event.key == pygame.K_DOWN and not self.check_collision(dy=1):
                        self.current_piece.y += 1
                    if event.key == pygame.K_UP:
                        self.rotate_piece()

            if not self.game_over:
                if current_time - self.fall_time >= self.fall_speed:
                    if not self.check_collision(dy=1):
                        self.current_piece.y += 1
                    else:
                        self.lock_piece()
                    self.fall_time = current_time

            self.draw_board()
            self.draw_piece()
            self.draw_score()
            if self.game_over:
                self.draw_game_over()

            pygame.display.update()
            self.clock.tick(60)

if __name__ == "__main__":
    game = Game()
    game.run()