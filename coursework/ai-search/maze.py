import matplotlib.pyplot as plt
import numpy as np
import random

# makes a maze using dfs carving. size is the room size not the final grid size
def create_maze(size):
    # start with everything as walls (1)
    maze = np.ones((size*2+1, size*2+1))
    x,y = (0,0)
    maze[2*x+1, 2*y+1] = 0 # open the first room at (1,1)

    stack = [(x, y)] # stack keeps track of where we been for backtracking
    while len(stack) > 0:
        x, y = stack[-1] # current room is the last one on the stack
        directions = [(0,1), (1,0), (0,-1), (-1,0)]
        random.shuffle(directions) # random so the maze looks different each time

        carved = False
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            # next room has to be inside the maze
            if 0 <= nx < size and 0 <= ny < size:
                # only carve if that room is still a wall
                if maze[2*nx+1, 2*ny+1] == 1:
                    maze[2*nx+1, 2*ny+1] = 0 # open the next room
                    maze[2*x+1+dx, 2*y+1+dy] = 0 # also open the wall inbetween
                    stack.append((nx, ny)) # go deeper into this room
                    carved = True
                    break
        
        if not carved:
            # no where to go so pop and step back
            stack.pop()

    # open a little entrance and exit on the edges
    maze[1,0] = 0
    maze[-2, -1] = 0

    return maze

# breaks some walls so theres more then one path to the goal
def add_loops(maze, loops=20):
    
    rows, cols = maze.shape
    candidates = []

    # find walls that have free cells on both sides
    for r in range(1, rows - 1):
        for c in range(1, cols - 1):
            if maze[r, c] != 1:
                continue
           
            if maze[r, c - 1] == 0 and maze[r, c + 1] == 0:
                candidates.append((r, c))
            elif maze[r - 1, c] == 0 and maze[r + 1, c] == 0:
                candidates.append((r, c))

    random.shuffle(candidates)
    # only break the first "loops" amount of them
    for r, c in candidates[:loops]:
        maze[r, c] = 0

    return maze

# saves maze start and goal into a npz file so we can load it later
def save_maze(path, maze, start, goal):
    np.savez(path, maze=maze, start=np.array(start), goal=np.array(goal))
    print(f"Maze saved to {path}")

if __name__ == "__main__":
    m = create_maze(500)
    m = add_loops(m, loops=0) # 0 loops means only one path
    start = (1, 1)
    goal = (m.shape[0] - 2, m.shape[1] - 2) # goal near bottom right
    save_maze("hard_maze.npz", m, start, goal)
    plt.imshow(m, cmap="gray_r")
    plt.show()
