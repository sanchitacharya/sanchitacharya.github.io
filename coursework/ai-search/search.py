# Running this program will create a maze of size m then you can choose loops to add that will knock down walls to create more paths to the goal.
# You can edit the size of the maze and numebr if loops in the main fucntion.
# Then it will use BFS and A* to find the path to the goal and matplolib will disply the path and terminal will print
# path length, nodes explored, time taken and if it reached the goal.
# Matploblib will open 2 windows one for BFS and A* that will show the path on the maze.
# bfs_moves and astar_moves are the moves to get to the goal in text form(left, right, up, down) which is store and not printed.
# Printing the moves to the terminal makes it too long so its just printed.

import numpy as np
import time
import random
import matplotlib.pyplot as plt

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

# This function will reutn the neighbours of current cell that are free to move to.
def neighbors(position, maze):
    x, y = position
    rows, cols = maze.shape
    result = []

    # only 4 directions, no diagonals
    for a, b in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        new_x, new_y = x + a, y + b
        # check its inside the maze and the cell is empty (0)
        if 0 <= new_x < rows and 0 <= new_y < cols and maze[new_x, new_y] == 0:
            result.append((new_x, new_y))
    return result

# This function will return the quickest path to the goal considereing there are no walls in the way.
def heuristic(position, goal):
    # manhattan distance, just how far on x and y
    return abs(position[0] - goal[0]) + abs(position[1] - goal[1])

# This function will use BFS to find the path to the goal.
def bfs(maze, start, goal):
    start_time = time.perf_counter()

    queue = [start] # list of cells that are needed to visit
    came_from = {start: None} # storing the parent of the current cell so we know how to backtrack to the start.
    explored = {start} # storing the cells that we visited to use it to find the path and to avoid revisitng

    while queue:
        # take from the front of the list (oldest cell)
        current = queue.pop(0)

        if current == goal:
            break

        for nxt in neighbors(current, maze):
            if nxt not in explored:
                explored.add(nxt)
                came_from[nxt] = current # remember we came from current to get here
                queue.append(nxt) # put new cells at the end

    # rebuild the path from goal back to start
    path = []
    if goal not in came_from:
        # didnt find the goal somehow
        elapsed_time = time.perf_counter() - start_time
        return None, len(explored), elapsed_time

    cur = goal
    while cur is not None:
        path.append(cur)
        cur = came_from[cur]
    path.reverse() # reverse so it goes start -> goal

    elapsed_time = time.perf_counter() - start_time
    return path, len(explored), elapsed_time

# This function will use A* to find the path to the goal.
def astar(maze, start, goal):
    start_time = time.perf_counter()

    g = {start: 0} # how many steps we already took to reach this cell
    came_from = {start: None}
    # queue stores (f, count, cell). f = g + h. count is just so when f is same it has something to compare
    queue = [(heuristic(start, goal), 0, start)]
    count = 0
    explored = set()

    while queue:
        queue.sort() # sort so smallest f is at the front
        _, _, current = queue.pop(0)
        # same cell can be in the queue more then once, skip if we already did it
        if current in explored:
            continue
        explored.add(current)

        if current == goal:
            break

        for nxt in neighbors(current, maze):
            nxt_cell_g = g[current] + 1 # one more step from current
            # if we never saw this cell or we found a cheaper way to get there
            if nxt not in g or nxt_cell_g < g[nxt]:
                g[nxt] = nxt_cell_g
                came_from[nxt] = current
                count += 1
                f_new = nxt_cell_g + heuristic(nxt, goal) # total estimate
                queue.append((f_new, count, nxt))

    # same backtrack as bfs
    path = []
    if goal not in came_from:
        elapsed_time = time.perf_counter() - start_time
        return None, len(explored), elapsed_time

    cur = goal
    while cur is not None:
        path.append(cur)
        cur = came_from[cur]
    path.reverse()

    elapsed_time = time.perf_counter() - start_time
    return path, len(explored), elapsed_time

#This functions uses matplotlib to display the path on the maze
def show_path(maze, path, start, goal, title="Path"):
    display = maze.copy().astype(float)

    # paint the path cells a bit grey so we can see them
    for (r, c) in path:
        display[r, c] = 0.35

    plt.figure(title, figsize=(10, 10)) 
    plt.imshow(display, cmap="gray_r", vmin=0, vmax=1)
    plt.title(title)                  
    plt.axis("off")

# This function will convert the path to a list of moves.
def path_to_moves(path):
    moves =[]
    # look at each pair of cells and see which way we moved
    for i in range(len(path) - 1):
        r1 , c1 = path[i]
        r2 , c2 = path[i + 1]
        if r1 == r2:
            # same row so its left or right
            moves.append("left" if c1 > c2 else "right")
        elif c1 == c2:
            # same column so its up or down
            moves.append("up" if r1 > r2 else "down")
    return moves

if __name__ == "__main__":
    maze = create_maze(45)
    maze = add_loops(maze, loops=0) # 0 loops means only one path
    start = (1, 1)
    goal = (maze.shape[0] - 2, maze.shape[1] - 2) # goal near bottom right

    bfs_path, bfs_nodes, bfs_t = bfs(maze, start, goal)
    astar_path, astar_nodes, astar_t = astar(maze, start, goal)

    print("BFS  steps:", len(bfs_path) - 1, "nodes:", bfs_nodes, "time:", bfs_t)
    print("A*   steps:", len(astar_path) - 1, "nodes:", astar_nodes, "time:", astar_t)
    print("BFS reached goal:", bfs_path[-1] == goal)
    print("A*  reached goal:", astar_path[-1] == goal)

    # Task 3 plans stored for report/viva. I didnot print it as it gets too long on the terminal.
    bfs_moves = path_to_moves(bfs_path)
    astar_moves = path_to_moves(astar_path)

    show_path(maze, bfs_path, start, goal, "BFS path")
    show_path(maze, astar_path, start, goal, "A* path")
    plt.show()
