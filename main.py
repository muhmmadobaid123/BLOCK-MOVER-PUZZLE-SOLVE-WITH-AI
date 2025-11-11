import tkinter as tk
from tkinter import ttk, messagebox
import heapq
import time
import random
from collections import deque

class BlockMoverPuzzle:
    def __init__(self, initial_state, goal_state):
        self.initial_state = initial_state
        self.goal_state = goal_state
        self.size = int(len(initial_state) ** 0.5)  # Calculate grid size (3 for 9 tiles)
    
    def get_neighbors(self, state):
        """Generate all possible next states from current state"""
        neighbors = []
        state_list = list(state)
        empty_index = state_list.index(0)
        
        # Convert 1D index to 2D coordinates
        row, col = empty_index // self.size, empty_index % self.size
        
        # Possible moves: up, down, left, right
        moves = []
        if row > 0: moves.append(-self.size)  # up
        if row < self.size - 1: moves.append(self.size)  # down
        if col > 0: moves.append(-1)  # left
        if col < self.size - 1: moves.append(1)  # right
        
        for move in moves:
            new_state = state_list.copy()
            swap_index = empty_index + move
            
            # Validate swap index
            if 0 <= swap_index < len(state_list):
                new_state[empty_index], new_state[swap_index] = new_state[swap_index], new_state[empty_index]
                neighbors.append(tuple(new_state))
        
        return neighbors
    
    def is_goal(self, state):
        return state == self.goal_state
    
    def manhattan_distance(self, state):
        """Calculate Manhattan distance heuristic for A* algorithm"""
        distance = 0
        for i in range(len(state)):
            if state[i] != 0:  # Skip the empty tile
                current_row, current_col = i // self.size, i % self.size
                goal_index = self.goal_state.index(state[i])
                goal_row, goal_col = goal_index // self.size, goal_index % self.size
                distance += abs(current_row - goal_row) + abs(current_col - goal_col)
        return distance

class PuzzleSolverGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Bock Mover Puzzle Solver")
        self.root.geometry("800x700")
        self.root.configure(bg="#f0f0f0")
        
        # Initialize puzzle with a random solvable state
        self.goal_state = (1, 2, 3, 4, 5, 6, 7, 8, 0)
        self.initial_state = self.generate_solvable_puzzle()
        self.puzzle = BlockMoverPuzzle(self.initial_state, self.goal_state)
        
        self.create_widgets()
        self.update_state_display()
    
    def is_solvable(self, state):
        """Check if a puzzle state is solvable"""
        inversion_count = 0
        state_list = [x for x in state if x != 0]  # Remove empty tile for inversion count
        
        for i in range(len(state_list)):
            for j in range(i + 1, len(state_list)):
                if state_list[i] > state_list[j]:
                    inversion_count += 1
        
        # For a 3x3 puzzle, it's solvable if inversion count is even
        return inversion_count % 2 == 0
    
    def generate_solvable_puzzle(self):
        """Generate a random solvable puzzle state"""
        while True:
            numbers = list(range(9))
            random.shuffle(numbers)
            state = tuple(numbers)
            
            if self.is_solvable(state) and state != self.goal_state:
                return state
    
    def create_widgets(self):
        # Title
        title_label = tk.Label(self.root, text="Bock Mover Puzzle Solver", 
                              font=("Arial", 18, "bold"), bg="#f0f0f0", fg="#333")
        title_label.pack(pady=10)
        
        # Puzzle display frame
        puzzle_frame = tk.Frame(self.root, bg="#f0f0f0")
        puzzle_frame.pack(pady=10)
        
        # Initial state display
        initial_label = tk.Label(puzzle_frame, text="Initial State:", font=("Arial", 12, "bold"), bg="#f0f0f0")
        initial_label.grid(row=0, column=0, padx=10, pady=5)
        
        self.initial_display = tk.Frame(puzzle_frame, bg="#ddd", relief="solid", bd=1)
        self.initial_display.grid(row=1, column=0, padx=10, pady=5)
        
        # Goal state display
        goal_label = tk.Label(puzzle_frame, text="Goal State:", font=("Arial", 12, "bold"), bg="#f0f0f0")
        goal_label.grid(row=0, column=1, padx=10, pady=5)
        
        self.goal_display = tk.Frame(puzzle_frame, bg="#ddd", relief="solid", bd=1)
        self.goal_display.grid(row=1, column=1, padx=10, pady=5)
        
        # Control buttons frame
        button_frame = tk.Frame(self.root, bg="#f0f0f0")
        button_frame.pack(pady=10)
        
        # BFS Button
        self.bfs_button = tk.Button(button_frame, text="Solve with BFS", font=("Arial", 12), 
                                   bg="#4CAF50", fg="white", width=15, command=self.solve_bfs)
        self.bfs_button.pack(side=tk.LEFT, padx=10)
        
        # A* Button
        self.astar_button = tk.Button(button_frame, text="Solve with A*", font=("Arial", 12), 
                                     bg="#2196F3", fg="white", width=15, command=self.solve_astar)
        self.astar_button.pack(side=tk.LEFT, padx=10)
        
        # Reset Button
        self.reset_button = tk.Button(button_frame, text="Reset Puzzle", font=("Arial", 12), 
                                     bg="#FF9800", fg="white", width=15, command=self.reset_puzzle)
        self.reset_button.pack(side=tk.LEFT, padx=10)
        
        # Results frame
        results_frame = tk.Frame(self.root, bg="#f0f0f0")
        results_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(results_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Solution tab
        self.solution_tab = tk.Frame(self.notebook, bg="#f0f0f0")
        self.notebook.add(self.solution_tab, text="Solution Steps")
        
        # Solution text area with scrollbar
        solution_frame = tk.Frame(self.solution_tab, bg="#f0f0f0")
        solution_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.solution_text = tk.Text(solution_frame, height=15, width=80, font=("Courier", 10))
        scrollbar = tk.Scrollbar(solution_frame, command=self.solution_text.yview)
        self.solution_text.configure(yscrollcommand=scrollbar.set)
        
        self.solution_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Statistics tab
        self.stats_tab = tk.Frame(self.notebook, bg="#f0f0f0")
        self.notebook.add(self.stats_tab, text="Algorithm Statistics")
        
        # Statistics text area
        stats_frame = tk.Frame(self.stats_tab, bg="#f0f0f0")
        stats_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.stats_text = tk.Text(stats_frame, height=15, width=80, font=("Courier", 10))
        stats_scrollbar = tk.Scrollbar(stats_frame, command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=stats_scrollbar.set)
        
        self.stats_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        stats_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Click Solve with BFS or A* to start")
        status_bar = tk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, 
                             anchor=tk.W, bg="#f0f0f0", fg="#333")
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def update_state_display(self):
        # Clear previous displays
        for widget in self.initial_display.winfo_children():
            widget.destroy()
        for widget in self.goal_display.winfo_children():
            widget.destroy()
        
        # Create 3x3 grid for initial state
        for i in range(9):
            row, col = i // 3, i % 3
            value = self.initial_state[i]
            color = "#e8f4f8" if value != 0 else "#ffeb3b"  # Different colors for tiles and empty space
            text = str(value) if value != 0 else ""
            label = tk.Label(self.initial_display, text=text, font=("Arial", 16, "bold"), 
                            width=4, height=2, bg=color, relief="solid", bd=1)
            label.grid(row=row, column=col, padx=2, pady=2)
        
        # Create 3x3 grid for goal state
        for i in range(9):
            row, col = i // 3, i % 3
            value = self.goal_state[i]
            color = "#e8f4f8" if value != 0 else "#ffeb3b"
            text = str(value) if value != 0 else ""
            label = tk.Label(self.goal_display, text=text, font=("Arial", 16, "bold"), 
                            width=4, height=2, bg=color, relief="solid", bd=1)
            label.grid(row=row, column=col, padx=2, pady=2)
    
    def solve_bfs(self):
        self.solution_text.delete(1.0, tk.END)
        self.stats_text.delete(1.0, tk.END)
        self.status_var.set("Solving with BFS... Please wait")
        self.root.update()
        
        try:
            start_time = time.time()
            solution_path, nodes_explored = self.bfs_solve()
            end_time = time.time()
            
            if solution_path:
                self.display_solution(solution_path, "BFS")
                self.display_stats("BFS", len(solution_path) - 1, nodes_explored, end_time - start_time, solution_path)
                self.status_var.set(f"BFS Solution found! Steps: {len(solution_path)-1}, Time: {end_time-start_time:.4f}s")
            else:
                self.solution_text.insert(tk.END, "No solution found using BFS!")
                self.status_var.set("No solution found using BFS!")
                messagebox.showinfo("Result", "No solution found using BFS!")
        except Exception as e:
            self.status_var.set(f"Error in BFS: {str(e)}")
            messagebox.showerror("Error", f"An error occurred in BFS: {str(e)}")
    
    def solve_astar(self):
        self.solution_text.delete(1.0, tk.END)
        self.stats_text.delete(1.0, tk.END)
        self.status_var.set("Solving with A*... Please wait")
        self.root.update()
        
        try:
            start_time = time.time()
            solution_path, nodes_explored = self.astar_solve()
            end_time = time.time()
            
            if solution_path:
                self.display_solution(solution_path, "A*")
                self.display_stats("A*", len(solution_path) - 1, nodes_explored, end_time - start_time, solution_path)
                self.status_var.set(f"A* Solution found! Steps: {len(solution_path)-1}, Time: {end_time-start_time:.4f}s")
            else:
                self.solution_text.insert(tk.END, "No solution found using A*!")
                self.status_var.set("No solution found using A*!")
                messagebox.showinfo("Result", "No solution found using A*!")
        except Exception as e:
            self.status_var.set(f"Error in A*: {str(e)}")
            messagebox.showerror("Error", f"An error occurred in A*: {str(e)}")
    
    def bfs_solve(self):
        queue = deque([(self.initial_state, [])])
        visited = set()
        nodes_explored = 0
        
        while queue:
            current_state, path = queue.popleft()
            nodes_explored += 1
            
            if self.puzzle.is_goal(current_state):
                return path + [current_state], nodes_explored
            
            if current_state in visited:
                continue
                
            visited.add(current_state)
            
            for neighbor in self.puzzle.get_neighbors(current_state):
                if neighbor not in visited:
                    queue.append((neighbor, path + [current_state]))
        
        return None, nodes_explored
    
    def astar_solve(self):
        open_set = []
        heapq.heappush(open_set, (0, 0, self.initial_state, []))  # Added tie-breaker
        g_score = {self.initial_state: 0}
        visited = set()
        nodes_explored = 0
        tie_breaker = 1  # To handle equal f-scores
        
        while open_set:
            _, _, current_state, path = heapq.heappop(open_set)
            nodes_explored += 1
            
            if self.puzzle.is_goal(current_state):
                return path + [current_state], nodes_explored
            
            if current_state in visited:
                continue
                
            visited.add(current_state)
            
            for neighbor in self.puzzle.get_neighbors(current_state):
                if neighbor in visited:
                    continue
                    
                tentative_g_score = g_score[current_state] + 1
                
                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    g_score[neighbor] = tentative_g_score
                    f_score = tentative_g_score + self.puzzle.manhattan_distance(neighbor)
                    tie_breaker += 1
                    heapq.heappush(open_set, (f_score, tie_breaker, neighbor, path + [current_state]))
        
        return None, nodes_explored
    
    def display_solution(self, solution_path, algorithm):
        self.solution_text.insert(tk.END, f"Solution found using {algorithm}:\n")
        self.solution_text.insert(tk.END, f"Total steps: {len(solution_path)-1}\n\n")
        
        for i, state in enumerate(solution_path):
            self.solution_text.insert(tk.END, f"Step {i}:\n")
            self.solution_text.insert(tk.END, self.format_state(state))
            self.solution_text.insert(tk.END, "\n")
            
            if i < len(solution_path) - 1:
                self.solution_text.insert(tk.END, "  ↓\n\n")
    
    def format_state(self, state):
        formatted = ""
        for i in range(3):
            row = state[i*3:(i+1)*3]
            formatted += "  ".join(f"[{x}]" if x != 0 else "[ ]" for x in row) + "\n"
        return formatted
    
    def display_stats(self, algorithm, steps, nodes_explored, time_taken, solution_path):
        self.stats_text.insert(tk.END, f"=== {algorithm} Algorithm Statistics ===\n\n")
        self.stats_text.insert(tk.END, f"Steps to solution: {steps}\n")
        self.stats_text.insert(tk.END, f"Nodes explored: {nodes_explored}\n")
        self.stats_text.insert(tk.END, f"Time taken: {time_taken:.4f} seconds\n")
        self.stats_text.insert(tk.END, f"Solution path length: {len(solution_path)}\n")
        self.stats_text.insert(tk.END, f"Initial state: {self.initial_state}\n")
        self.stats_text.insert(tk.END, f"Goal state: {self.goal_state}\n")
        
        # Calculate branching factor
        if steps > 0:
            branching_factor = nodes_explored ** (1/steps)
            self.stats_text.insert(tk.END, f"Effective branching factor: {branching_factor:.2f}\n")
        
        # Additional A* specific stats
        if algorithm == "A*":
            initial_heuristic = self.puzzle.manhattan_distance(self.initial_state)
            self.stats_text.insert(tk.END, f"Initial heuristic (h): {initial_heuristic}\n")
            self.stats_text.insert(tk.END, f"Optimal solution cost (g): {steps}\n")
    
    def reset_puzzle(self):
        """Generate a new random solvable puzzle when reset button is clicked"""
        self.initial_state = self.generate_solvable_puzzle()
        self.puzzle = BlockMoverPuzzle(self.initial_state, self.goal_state)
        self.update_state_display()
        self.solution_text.delete(1.0, tk.END)
        self.stats_text.delete(1.0, tk.END)
        self.status_var.set("Puzzle reset - Ready to solve")
        
        # Show the new initial state in message
        messagebox.showinfo("Puzzle Reset", 
                           f"New puzzle generated!\nInitial state: {self.initial_state}")

if __name__ == "__main__":
    root = tk.Tk()
    app = PuzzleSolverGUI(root)
    root.mainloop()