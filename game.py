import curses
import time
import random
import json

with open("easy_syllables.json", "r") as f:
    syllables_dict = json.load(f)

with open("words.txt", "r") as file:
    words = file.read().splitlines()

valid_words = set(word.lower() for word in words)

unused_letters = set([chr(i + ord('a')) for i in range(26)])
used_words = set()

failed_words = list()

syllables_list = [k for k,v in syllables_dict.items()]

STARTING_LIVES = 3

# --- You can replace these with your own implementations ---
def get_prompt():
    """Return a random prompt for the user to type."""
    return random.choice(syllables_list)

def check_answer(prompt, answer):
    """Return True if the answer matches the prompt."""
    clean_answer = answer.strip().lower()
    if clean_answer in used_words:
        return False

    if clean_answer not in valid_words:
        return False

    return prompt.strip().lower() in clean_answer

def update_used_letters(answer):
    answer_clean = answer.strip().lower()
    for char in answer_clean:
        if char.isalpha():
            unused_letters.discard(char.lower())
    
    if len(unused_letters) == 0:
        unused_letters.update([chr(i + ord('a')) for i in range(26)])
        return 1
    return 0


def find_acceptable_words(prompt):
    acceptable = []
    for word in valid_words:
        if prompt in word and word not in used_words:
            acceptable.append(word)
    return random.sample(acceptable, min(10, len(acceptable)))

# ------------------------------------------------------------

TIME_LIMIT = 5  # seconds
MIN_TIME = 8
score = 0


def typing_game(stdscr):
    curses.curs_set(1)  # show cursor
    stdscr.nodelay(True)  # non-blocking input
    stdscr.timeout(100)  # refresh every 100ms

    # score = 0
    global score

    lives = 3

    while True:
        stdscr.clear()
        prompt = get_prompt()
        stdscr.addstr(0, 0, f"UNUSED LETTERS: {' '.join(sorted(unused_letters))}")
        stdscr.addstr(2, 0, f"LIVES: {'❤️ ' * lives}")
        stdscr.addstr(4, 0, f"Type this: {prompt}")
        stdscr.addstr(6, 0, f"Score: {score}")
        # stdscr.addstr(8, 0, f"You have {TIME_LIMIT} seconds... Go!")

        answer = ""
        start_time = time.time()

        time_limit = random.randint(MIN_TIME, MIN_TIME * 2)  # Random time limit between 8 and 16 seconds

        while True:
            elapsed = time.time() - start_time
            remaining = time_limit - elapsed

            # stdscr.addstr(6, 0, f"Time left: {remaining:0.1f} sec  ")
            stdscr.addstr(8, 0, f"Your input: {answer}")
            stdscr.refresh()

            if remaining <= 0:
                stdscr.addstr(10, 0, "⏰ Time's up! You lose.")
                failed_words.append(prompt)
                stdscr.refresh()
                time.sleep(2)

                lives -= 1
                if lives <= 0:
                    stdscr.addstr(12, 0, f"💀 Game Over! Final Score: {score}")
                    stdscr.refresh()
                    time.sleep(3)
                    return
                break  # next prompt

            try:
                key = stdscr.getch()
            except KeyboardInterrupt:
                return

            if key == -1:
                continue
            elif key in (10, 13):  # Enter key
                if check_answer(prompt, answer):
                    score += 1
                    used_words.add(answer.strip().lower())
                    update_used_letters(answer)
                    break  # next prompt
                else:
                    # stdscr.addstr(10, 0, "❌ Wrong! Game over.")
                    # stdscr.refresh()
                    # time.sleep(2)
                    # return
                    answer = ""
                    stdscr.move(8, len("Your input: "))
                    stdscr.clrtoeol()
                    stdscr.refresh()
                    
            elif key == 27:  # ESC key to quit early
                return
            elif key in (8, 127, curses.KEY_BACKSPACE, 263):
                if answer:
                    answer = answer[:-1]
                stdscr.move(8, len("Your input: ") + len(answer))
                stdscr.clrtoeol()
                stdscr.refresh()

            elif 32 <= key <= 126:
                answer += chr(key)

def main():
    curses.wrapper(typing_game)
    print(f"Final Score: {score}")
    print(f"Failed Prompts: {failed_words}")

    for prompt in failed_words:
        acceptable_words = find_acceptable_words(prompt)
        print(f"Prompt: '{prompt}' - Acceptable words: {acceptable_words}")

if __name__ == "__main__":
    main()
