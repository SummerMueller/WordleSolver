import random

# Open and load the database of Wordle words
f = open("wordle_db.txt", 'r')
wordle_list = [line.strip() for line in f]
f.close()

class WordleServer:
    def __init__(self, wlist = wordle_list, hidden_word = None):
        self.wordle_list = wlist
        self.n = len(wlist)
        self.hidden_word = hidden_word if hidden_word else self.set_hidden_word()
        self.guess_counter = 0

    def set_hidden_word(self):
        return random.choice(self.wordle_list)

    def score_guess(self, guess_word):
        # Returns a list that provides the feedback for the current guess.
        # The list contains exactly 5 elements.
        # A Y indicates yellow letters, G for green, and _ for blank.
        # You may use this function to determine your next guess.

        self.guess_counter += 1
        hidden_word = self.hidden_word
        
        hidden_letters_used = [False, False, False, False, False]
        guess_letters_used = [False, False, False, False, False]
        colors = ["_", "_", "_", "_", "_"]

        # Go through the guess and make any matches green
        for letter in range(5):
            if guess_word[letter] == hidden_word[letter]:
                hidden_letters_used[letter] = True
                guess_letters_used[letter] = True
                colors[letter] = "G"

        # Then go through the guess and make any remaining matches yellow
        for letter in range(5):
            if guess_letters_used[letter] == False:
                for possible_match in range(5):
                    if guess_letters_used[letter] == False and hidden_word[possible_match] == guess_word[letter] and \
                            hidden_letters_used[possible_match] == False:
                        guess_letters_used[letter] = True
                        hidden_letters_used[possible_match] = True
                        colors[letter] = "Y"
        return (colors)

