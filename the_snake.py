"""Игра «Змейка»."""

from random import choice, randint

import pygame

# Константы игрового поля.
SCREEN_WIDTH: int = 640
SCREEN_HEIGHT: int = 480
GRID_SIZE: int = 20
GRID_WIDTH: int = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT: int = SCREEN_HEIGHT // GRID_SIZE
SCREEN_CENTER: tuple[int, int] = (
    (GRID_WIDTH // 2) * GRID_SIZE,
    (GRID_HEIGHT // 2) * GRID_SIZE,
)

# Направления движения.
UP: tuple[int, int] = (0, -1)
DOWN: tuple[int, int] = (0, 1)
LEFT: tuple[int, int] = (-1, 0)
RIGHT: tuple[int, int] = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR: tuple[int, int, int] = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR: tuple[int, int, int] = (93, 216, 228)

# Цвет яблока
APPLE_COLOR: tuple[int, int, int] = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR: tuple[int, int, int] = (0, 255, 0)

# Скорость движения змейки:
SPEED: int = 10

# Настройки игрового окна.
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс игровых объектов."""

    def __init__(
        self,
        position: tuple[int, int] = (0, 0),
        body_color: tuple[int, int, int] = BOARD_BACKGROUND_COLOR
    ) -> None:
        self.position = position
        self.body_color = body_color

    def draw_cell(
            self,
            position: tuple[int, int],
            color: tuple[int, int, int] | None = None,
            border: bool = True
    ) -> None:
        """Вспомогательный метод для отрисовки одной клетки."""
        cell_color = color or self.body_color
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, cell_color, rect)
        if border:
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

    def draw(self) -> None:
        """Отрисовывает игровой объект."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Игровой объект «Змейка».

    Отвечает за перемещение по игровому полю, рост при поедании яблок,
    сброс состояния при столкновении с собой и отрисовку на экране.
    """

    def __init__(
        self,
        position: tuple[int, int] = SCREEN_CENTER,
        body_color: tuple[int, int, int] = SNAKE_COLOR,
    ) -> None:
        super().__init__(position, body_color)
        self.reset()

    def get_head_position(self) -> tuple[int, int]:
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def update_direction(self, new_direction: tuple[int, int]) -> None:
        """Обновляет направление движения змейки."""
        if (
            new_direction[0] == -self.direction[0]
            and new_direction[1] == -self.direction[1]
        ):
            return

        self.new_direction = new_direction

    def move(self) -> None:
        """Перемещает змейку на одну клетку."""
        self.direction = self.new_direction

        head_x, head_y = self.get_head_position()
        offset_x, offset_y = self.direction

        new_head = (
            (head_x + offset_x * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + offset_y * GRID_SIZE) % SCREEN_HEIGHT,
        )

        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

        self.position = new_head

    def reset(self) -> None:
        """Сбрасывает змейку в начальное состояние."""
        self.length = 1
        self.positions = [SCREEN_CENTER]
        self.position = SCREEN_CENTER
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.new_direction = self.direction
        self.last = None

    def draw(self) -> None:
        """Отрисовывает змейку на игровом поле."""
        if self.last is not None:
            self.draw_cell(self.last, BOARD_BACKGROUND_COLOR, border=False)
        for position in self.positions:
            self.draw_cell(position)


class Apple(GameObject):
    """Игровой объект «Яблоко».
    Управляет отрисовкой яблока и генерацией его случайных координат.
    """

    def __init__(
        self,
        position: tuple[int, int] = (0, 0),
        body_color: tuple[int, int, int] = APPLE_COLOR,
    ) -> None:
        super().__init__(position, body_color)

    def randomize_position(
        self,
        occupied_positions: list[tuple[int, int]] | None = None,
    ) -> None:
        """Размещает яблоко в случайной свободной клетке."""
        if occupied_positions is None:
            occupied_positions = [SCREEN_CENTER]

        total_cells = GRID_WIDTH * GRID_HEIGHT
        if len(occupied_positions) >= total_cells:
            return

        while True:
            new_position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )

            if new_position not in occupied_positions:
                self.position = new_position
                return


def handle_keys(game_object) -> None:
    """Обрабатывает нажатия клавиш."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            directions = {
                pygame.K_UP: UP,
                pygame.K_DOWN: DOWN,
                pygame.K_LEFT: LEFT,
                pygame.K_RIGHT: RIGHT,
            }
            if event.key in directions:
                game_object.update_direction(directions[event.key])


def main() -> None:
    """Запускает основной игровой цикл."""
    snake = Snake()
    apple = Apple()
    apple.randomize_position(snake.positions)
    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.move()
        head = snake.get_head_position()

        if head == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)

        if head in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
            screen.fill(BOARD_BACKGROUND_COLOR)

        snake.draw()
        apple.draw()

        pygame.display.update()


if __name__ == '__main__':
    main()
