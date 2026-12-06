import random
random.seed(21)

import sys

from wordle_server import WordleServer
from wordle_solver import WordleSolver
# from wordle_solver_better_random_guess import WordleSolver
# from wordle_solver_eliminate_worst_case import WordleSolver

def play(wordle_server):
    global analyze_list
    word_list = [x for x in analyze_list]
    wordle_solver = WordleSolver(word_list)

    # Play one game of wordle
    count = 0 
    while True:
        guess = wordle_solver.guess_word() # Calls the guess_word function to get a guess
        outcome = wordle_server.score_guess(guess)
        count += 1

        if outcome.count("G") == 5:
            # We found the guess, and can quit.
            break

        else:
            wordle_solver.update(guess, outcome) # Passes the feedback to wordle solver. Can use to update internal data structures.
            
        # Failsafe to stop infinite loops
        if count > 2 * len(analyze_list):
            print("Your algorithm takes too many guesses!")
            sys.exit(1)
    
    del wordle_solver
    return count

def analyze(analyze_list):
    guesses_dict = dict()
    for hidden_word in analyze_list:
        total_guesses = 0
        num_trials = 1
        for _ in range(num_trials):
            wordle_server = WordleServer(analyze_list, hidden_word)
            guess_count = play(wordle_server)
            total_guesses += guess_count
            del wordle_server
        guesses_dict[hidden_word] = total_guesses / num_trials
    return sum(guesses_dict.values()) / len(guesses_dict)

# Sample analyzer, with the sample set of 18
analyze_list = ["ADEPT", "AFTER", "AGENT", "AVERT", "CATER", "EATEN", "EATER", "EXTRA", "HATER", "TAKEN", "TAKER", "WATER",
            "GREAT", "TREAT", "WHEAT", "TAPER", "TREAD", "TWEAK"]
random.shuffle(analyze_list)
avg_sample = analyze(analyze_list)
print(f"Sample analyzer: Average number of guesses needed is {avg_sample}")

# Analyze the actual db of words
f = open("wordle_db.txt", 'r')
analyze_list = [line.strip() for line in f]
f.close()

print()

random.shuffle(analyze_list)
avg_sample = analyze(analyze_list)
print(f"Full wordle database analyzer: Average number of guesses needed is {avg_sample}")
