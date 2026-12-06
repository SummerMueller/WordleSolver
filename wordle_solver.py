
import random
import math
from wordle_server import WordleServer

# converts capitol letter to num 0-25
def num(letter):
    return ord(letter) - 65

# converts array index to corresponding capitol letter
def ascii(number):
    return chr(number + 65)

def feedback(guess_word, target_word):
    """Return Wordle feedback for words of equal length."""
    if len(guess_word) != len(target_word):
        raise ValueError("Guess and target must have equal lengths")

    word_length = len(guess_word)
    hidden_letters_used = [False] * word_length
    guess_letters_used = [False] * word_length
    colors = ["_"] * word_length

    # Mark exact matches as green.
    for i in range(word_length):
        if guess_word[i] == target_word[i]:
            hidden_letters_used[i] = True
            guess_letters_used[i] = True
            colors[i] = "G"

    # Mark remaining matches as yellow, respecting duplicates.
    for i in range(word_length):
        if not guess_letters_used[i]:
            for j in range(word_length):
                if (
                    not hidden_letters_used[j]
                    and target_word[j] == guess_word[i]
                ):
                    guess_letters_used[i] = True
                    hidden_letters_used[j] = True
                    colors[i] = "Y"
                    break

    return "".join(colors)

class WordleSolver:

    def __init__(self, word_list):
        '''
            This function initializes a WordleSolver object.
            A word list is passed. The hidden word is guaranteed to be 
            one from this list.
        '''
        self.word_list = word_list
        self.available_words = word_list.copy()

        self.word_length = len(word_list[0]) if word_list else 0

        if any(len(word) != self.word_length for word in word_list):
            raise ValueError("All words must have the same length")

        self.knowns = [""] * self.word_length
        self.min_count = [0] * 26
        self.max_count = [self.word_length] * 26
        self.incorrect = [
            [False for _ in range(self.word_length)]
            for _ in range(26)
        ]
        self.first_guess = True


    def guess_word(self):
        '''
            This function returns a guess for the hidden word.

            Originally, my algorithm implemented one of the solutions described in the 
            assignment document. So after eliminating unavailable words from the main list, 
            the idea was, for each remaining word, calculate the expected number of words 
            that remain by placing them in groups based on their outcome. The code for this
            solution remains commented out.

            The current algorithm I'm using swaps the minimization of expected value for the
            maximization of entropy using a similar formula.
        '''
        if self.first_guess == True and len(self.word_list) == 2344:
            self.first_guess = False
            return "RAISE"
        
        valued_guesses = []
        for word in self.available_words:
            
            # partitions the remaining words into groups with the same feedback results
            feedback_groups = {}
            for remaining_word in self.available_words:
                feedback_string = feedback(word, remaining_word)
                if feedback_string in feedback_groups:
                    feedback_groups[feedback_string] += 1
                else: 
                    feedback_groups[feedback_string] = 1

            # uses the number of remaining words in each group to generate the average if "word" was selected
            #average = 0
            #for key, value in feedback_groups.items():
                #average += (value*value) / len(self.available_words)
            #valued_guesses.append((average, word))

            # calculates the entropy
            entropy = 0
            for key, value in feedback_groups.items():
                entropy -= (value/len(self.available_words)) * math.log((value/len(self.available_words)), 2)
            valued_guesses.append((entropy, word))

        #guess_num, guess = min(valued_guesses)
        guess_num, guess = max(valued_guesses)
        return guess
        

    def update(self, guess, outcome):
        '''
            You may use this function to update your state variables.
            This may help you improve the next guess.

            The input is the guess that was used. The outcome is the feedback received. This is
            a list of length 5, with letters 'Y', 'G' or '_' to indicate that the 
            corresponding letters in guess are colored yellow, green, or blank resp.
        '''

        if len(guess) != self.word_length or len(outcome) != self.word_length:
            raise ValueError("Guess and outcome must match the configured word length")

        # handles the positional data from the outcome
        guess_letters = set()
        for i in range(self.word_length):
            guess_letters.add(guess[i])
            if outcome[i] == 'G':
                self.knowns[i] = guess[i]
            elif outcome[i] == 'Y':
                self.incorrect[num(guess[i])][i] = True
            elif outcome[i] == '_':
                self.incorrect[num(guess[i])][i] = True
            else: 
                print("outcome incorrect")

        # handles the letter-based data from the outcome to update counts
        for l in guess_letters:
            gray_count = 0
            color_count = 0
            for i in range(5):
                if guess[i] == l:
                    if outcome[i] == 'G' or outcome[i] == 'Y':
                        color_count += 1
                    elif outcome[i] == '_':
                        gray_count += 1
            # updates min count
            self.min_count[num(l)] = max(self.min_count[num(l)], color_count)
            # updates max count
            if gray_count > 0:
                if color_count == 0:
                    self.max_count[num(l)] = 0
                else:
                    self.max_count[num(l)] = min(self.max_count[num(l)], color_count)

        # eliminates the words that are no longer available
        still_available_words = []
        for word in self.available_words:
            bad_word = False

            # checks if known letters match
            for i in range(self.word_length):
                if self.knowns[i] != "" and self.knowns[i] != word[i]:
                    bad_word = True
                    break
            if bad_word: 
                continue
            
            # checks if min counts are handled
            for i in range(26):
                if self.min_count[i] > 0:
                    if word.count(ascii(i)) < self.min_count[i]:
                        bad_word = True
                        break
            if bad_word:
                continue

            # checks if incorrect letters are present
            for i in range(self.word_length):
                if self.incorrect[num(word[i])][i]:
                    bad_word = True
                    break
            if bad_word:
                continue

            # checks if max counts are exceeded
            for i in range(self.word_length):
                if word.count(word[i]) > self.max_count[num(word[i])]:
                    bad_word = True
                    break
            if bad_word:
                continue

            still_available_words.append(word)

        #print(f"\nnumber of available words: {len(still_available_words)}")
        #print(still_available_words)
        self.available_words = still_available_words

    
    def score_guess(self, guess_word, hidden_word):
        '''
            Accepts two words. The first is the guess word,
            and the second is a possible hidden word.
            Note that you don't know what the hidden word is.
            But you can use this to analyze the feedback of 
            a guess word with another possible hidden word.

            Returns a list that provides the feedback for the current guess.
            The list contains exactly 5 elements.
            A Y indicates yellow letters, G for green, and _ for blank.
            You may use this function to determine your next guess.

            This function exists in the WordleServer class.
            When called on the guess, it returns the feedback
            with the actual hidden word.

            You are not to change this function.
        '''
        hidden_letters_used = [False, False, False, False, False]
        guess_letters_used = [False, False, False, False, False]
        colors = ["_", "_", "_", "_", "_"]

        # Go through the guess and make any matches green
        for i in range(self.word_length):
            if guess_word[letter] == hidden_word[letter]:
                hidden_letters_used[letter] = True
                guess_letters_used[letter] = True
                colors[letter] = "G"

        # Then go through the guess and make any remaining matches yellow
        for i in range(self.word_length):
            if guess_letters_used[letter] == False:
                for possible_match in range(5):
                    if guess_letters_used[letter] == False and hidden_word[possible_match] == guess_word[letter] and \
                            hidden_letters_used[possible_match] == False:
                        guess_letters_used[letter] = True
                        hidden_letters_used[possible_match] = True
                        colors[letter] = "Y"

        return (colors)

if __name__ == "__main__":
    # Make a list of all the words the computer knows. These are candidates for our hidden word.
    # This list is only for testing. We will replace this with the actual database of 2314 words.
    #word_list = ["ADEPT", "AFTER", "AGENT", "AVERT", "CATER", "EATEN", "EATER", "EXTRA", "HATER", "TAKEN", "TAKER", "WATER",
                #"GREAT", "TREAT", "WHEAT", "TAPER", "TREAD", "TWEAK"]

    # The actual Worlde is played with a database of 2314 words.
    # We will be using this database to test your programs. So, after
    # you have implemented your strategy for the small set of words,
    # uncomment the following lines of code, and test with a much
    # longer set of words.

    f = open("wordle_db.txt", 'r')
    word_list = [line.strip() for line in f]
    f.close()

    # Initialize all of your state variables. These are data structures that help you in
    # determining a better guess based on the outcomes of the guesses.
    
    # The WordleServer already chooses a hidden word
    wordle = WordleServer(word_list)
    solver = WordleSolver(word_list)
    count = 0

    while True:
        guess = solver.guess_word()
        print(f"Your guess: {guess}")
        outcome = wordle.score_guess(guess)
        print(f"Outcome:    {outcome}") 
        count += 1

        if outcome.count("G") == 5:
            # We found the guess, and can quit.
            break

        else:
            solver.update(guess, outcome)

        # Failsafe to stop infinite loops
        if count > 2 * len(word_list):
            print("Your algorithm took too many guesses!")
            break
