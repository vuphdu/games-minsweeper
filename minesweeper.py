import random
from dataclasses import dataclass

import pygame


@dataclass
class Cell:
    is_mine: bool = False
    is_revealed: bool = False
    is_flagged: bool = False
    neighbor_mines: int = 0


class MinesweeperGame:
    def __init__(self, rows: int = 16, cols: int = 16, mines: int = 40) -> None:
        if mines >= rows * cols:
            raise ValueError("The number of mines must be smaller than the number of cells.")

        self.rows = rows
        self.cols = cols
        self.total_mines = mines
        self.cell_size = 32
        self.header_height = 96
        self.width = self.cols * self.cell_size
        self.height = self.rows * self.cell_size + self.header_height

        pygame.init()
        pygame.display.set_caption("Minesweeper")
        self.screen = pygame.display.set_mode((self.width, self.height))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 24)
        self.large_font = pygame.font.SysFont("consolas", 32, bold=True)

        self.hidden_color = (70, 80, 90)
        self.revealed_color = (200, 205, 210)
        self.grid_color = (40, 45, 50)
        self.flag_color = (190, 50, 60)

        self.number_colors = {
            1: (25, 118, 210),
            2: (56, 142, 60),
            3: (211, 47, 47),
            4: (123, 31, 162),
            5: (255, 111, 0),
            6: (0, 151, 167),
            7: (85, 85, 85),
            8: (0, 0, 0),
        }

        self.reset()

    def reset(self) -> None:
        self.board = [[Cell() for _ in range(self.cols)] for _ in range(self.rows)]
        self.place_mines()
        self.calculate_neighbor_counts()
        self.state = "playing"  # playing, won, lost
        self.flags_left = self.total_mines
        self.first_click = True
        self.timer_started = False
        self.start_ticks = 0
        self.elapsed_time = 0

    def place_mines(self) -> None:
        positions = [(r, c) for r in range(self.rows) for c in range(self.cols)]
        for row, col in random.sample(positions, self.total_mines):
            self.board[row][col].is_mine = True

    def calculate_neighbor_counts(self) -> None:
        for row in range(self.rows):
            for col in range(self.cols):
                if self.board[row][col].is_mine:
                    self.board[row][col].neighbor_mines = -1
                else:
                    self.board[row][col].neighbor_mines = self.count_adjacent_mines(row, col)

    def count_adjacent_mines(self, row: int, col: int) -> int:
        return sum(
            1
            for r, c in self.adjacent_cells(row, col)
            if self.board[r][c].is_mine
        )

    def adjacent_cells(self, row: int, col: int):
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    yield nr, nc

    def reveal_cell(self, row: int, col: int) -> None:
        if self.state != "playing":
            return

        cell = self.board[row][col]
        if cell.is_flagged or cell.is_revealed:
            return

        if self.first_click:
            self.ensure_safe_start(row, col)
            self.first_click = False
            self.timer_started = True
            self.start_ticks = pygame.time.get_ticks()

        cell.is_revealed = True

        if cell.is_mine:
            self.state = "lost"
            self.reveal_all_mines()
            return

        if cell.neighbor_mines == 0:
            self.flood_reveal(row, col)

        if self.check_for_win():
            self.state = "won"
            self.reveal_all_mines()

    def ensure_safe_start(self, row: int, col: int) -> None:
        if not self.board[row][col].is_mine:
            return

        for r in range(self.rows):
            for c in range(self.cols):
                if not self.board[r][c].is_mine and (r, c) != (row, col):
                    self.board[row][col].is_mine = False
                    self.board[r][c].is_mine = True
                    self.calculate_neighbor_counts()
                    return

    def flood_reveal(self, row: int, col: int) -> None:
        stack = [(row, col)]
        while stack:
            r, c = stack.pop()
            for nr, nc in self.adjacent_cells(r, c):
                neighbor = self.board[nr][nc]
                if neighbor.is_revealed or neighbor.is_flagged:
                    continue
                if neighbor.is_mine:
                    continue
                neighbor.is_revealed = True
                if neighbor.neighbor_mines == 0:
                    stack.append((nr, nc))

    def reveal_all_mines(self) -> None:
        for row in range(self.rows):
            for col in range(self.cols):
                cell = self.board[row][col]
                if cell.is_mine:
                    cell.is_revealed = True

    def check_for_win(self) -> bool:
        for row in range(self.rows):
            for col in range(self.cols):
                cell = self.board[row][col]
                if not cell.is_mine and not cell.is_revealed:
                    return False
        return True

    def toggle_flag(self, row: int, col: int) -> None:
        if self.state != "playing":
            return

        cell = self.board[row][col]
        if cell.is_revealed:
            return

        if cell.is_flagged:
            cell.is_flagged = False
            self.flags_left += 1
        elif self.flags_left > 0:
            cell.is_flagged = True
            self.flags_left -= 1

    def handle_click(self, pos, button: int) -> None:
        x, y = pos

        if y < self.header_height:
            return

        col = x // self.cell_size
        row = (y - self.header_height) // self.cell_size

        if not (0 <= row < self.rows and 0 <= col < self.cols):
            return

        if button == 1:
            self.reveal_cell(row, col)
        elif button == 3:
            self.toggle_flag(row, col)

    def update_timer(self) -> None:
        if self.timer_started and self.state == "playing":
            ticks = pygame.time.get_ticks()
            self.elapsed_time = (ticks - self.start_ticks) // 1000

    def draw(self) -> None:
        self.screen.fill((25, 28, 34))
        self.draw_header()
        self.draw_board()
        pygame.display.flip()

    def draw_header(self) -> None:
        pygame.draw.rect(self.screen, (15, 18, 24), (0, 0, self.width, self.header_height))
        mines_text = self.font.render(f"Mines: {self.flags_left}", True, (255, 255, 255))
        time_text = self.font.render(f"Time: {self.elapsed_time:03d}s", True, (255, 255, 255))
        status_message = {
            "playing": "Left click reveal, Right click flag, R to restart",
            "won": "You cleared the field! Press R to play again.",
            "lost": "Boom! Press R to try again.",
        }[self.state]
        status_text = self.font.render(status_message, True, (255, 215, 0) if self.state == "won" else (255, 120, 120) if self.state == "lost" else (200, 200, 200))

        self.screen.blit(mines_text, (12, 12))
        self.screen.blit(time_text, (self.width - time_text.get_width() - 12, 12))
        self.screen.blit(status_text, (12, self.header_height - 36))

    def draw_board(self) -> None:
        for row in range(self.rows):
            for col in range(self.cols):
                cell = self.board[row][col]
                rect = pygame.Rect(
                    col * self.cell_size,
                    self.header_height + row * self.cell_size,
                    self.cell_size,
                    self.cell_size,
                )
                pygame.draw.rect(
                    self.screen,
                    self.revealed_color if cell.is_revealed else self.hidden_color,
                    rect,
                )
                pygame.draw.rect(self.screen, self.grid_color, rect, 1)

                if cell.is_revealed:
                    if cell.is_mine:
                        pygame.draw.circle(self.screen, (0, 0, 0), rect.center, self.cell_size // 4)
                    elif cell.neighbor_mines > 0:
                        color = self.number_colors[cell.neighbor_mines]
                        text = self.large_font.render(str(cell.neighbor_mines), True, color)
                        text_rect = text.get_rect(center=rect.center)
                        self.screen.blit(text, text_rect)
                elif cell.is_flagged:
                    self.draw_flag(rect)

    def draw_flag(self, rect: pygame.Rect) -> None:
        pole_rect = pygame.Rect(rect.centerx - 2, rect.top + 6, 4, rect.height - 12)
        pygame.draw.rect(self.screen, (30, 30, 30), pole_rect)
        flag_points = [
            (rect.centerx + 2, rect.top + 6),
            (rect.centerx + 2, rect.top + self.cell_size // 2),
            (rect.left + 6, rect.top + self.cell_size // 2 - self.cell_size // 4),
        ]
        pygame.draw.polygon(self.screen, self.flag_color, flag_points)

    def run(self) -> None:
        running = True
        while running:
            self.clock.tick(60)
            self.update_timer()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos, event.button)
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.reset()

            self.draw()

        pygame.quit()


if __name__ == "__main__":
    game = MinesweeperGame()
    game.run()
