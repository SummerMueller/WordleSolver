I created several arrays for keeping track of known letter positions, min/max counts 
of letters, and unavailable letter positions. After each guess revealed new information
about the target, these structures were updated and used to eliminate impossible words 
from the remaining list. Originally, my algorithm for selecting a guess
implemented one of the solutions described in the assignment document. 
Essentially, for each candidate word, calculate the expected number of words that remain 
by placing them in groups that yield the same feedback array. Then, pick the word with the 
minimum expected value. When tested in the analyzer, the average number of guesses was about
2.5 for the small database and 3.64 for the large set. So, instead of minimizing expected 
value I swapped the formula for the one that maximizes entropy. The results after the switch 
yeilded 2.4 for the small database and 3.60 for the other. Also to reduce the time for the
analyzer, I precomputed the best starting word which in both cases was "RAISE" and preset
the first guess as this.