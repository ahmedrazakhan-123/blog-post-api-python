import json
import csv

# --- HELPER FUNCTIONS ---

def load_vocab_from_json(file_path):
    with open(file_path, 'r') as f:
        data = json.load(f)
    
    result = {}
    for word, definition in data.items():
        result[word] = VocabCard(word, definition)
    return result

def write_list_to_csv(word_list, output_file):
    with open(output_file, mode="w", newline="", encoding='utf-8') as file:
        writer = csv.writer(file) # You forgot to define the writer!
        for word in word_list:
            writer.writerow([word])

# --- THE CLASS ---

class VocabCard:
    def __init__(self, word, definition, repetitions=0, interval=1, ease_factor=2.5, review_counter=0, is_new=True):
        self.word = word
        self.definition = definition 
        self.repetitions = repetitions
        self.interval = interval
        self.ease_factor = ease_factor
        self.review_counter = review_counter
        self.is_new = is_new

    def update_card(self):
        # 1. Update the Interval (How long until we see it again)
        if self.repetitions == 0:
            self.interval = 1
        elif self.repetitions == 1:
            self.interval = 6
        else: 
            self.interval = round(self.interval * self.ease_factor)

        # 2. Update Stats
        self.repetitions += 1
        self.is_new = False
        self.ease_factor = max(1.3, self.ease_factor + 0.1) # Slightly increase ease
        
        # 3. Reset the countdown timer
        self.review_counter = self.interval

    def is_learned(self, max_repetitions=5):
        return self.repetitions >= max_repetitions

# --- THE ALGORITHM (SIMULATION) ---

def review_session(vocab_cards, max_repetitions=5):
    history = []
    total_words_reviewed = 0
    
    print("Starting review session...")

    while True:
        # Step 1: Check if we are done
        all_cards_learned = True
        for card in vocab_cards.values():
            if not card.is_learned(max_repetitions):
                all_cards_learned = False
                break
        
        if all_cards_learned:
            print(f"Congrats! All words learned. Total steps: {total_words_reviewed}")
            break

        # Step 2: Find a card to study
        # We look for a card that is either NEW or has a review_counter of 0 (Ready to review)
        card_to_study = None
        
        # Priority A: Check for due words (old words we forgot)
        for card in vocab_cards.values():
            if not card.is_learned() and not card.is_new and card.review_counter <= 0:
                card_to_study = card
                break
        
        # Priority B: If no due words, pick a new word
        if not card_to_study:
            for card in vocab_cards.values():
                if card.is_new:
                    card_to_study = card
                    break
        
        # Step 3: Study the card (if we found one)
        if card_to_study:
            if card_to_study.is_new:
                print(f'Introducing new word: {card_to_study.word}')
            else:
                print(f'Reviewing: {card_to_study.word}')
            
            # Record it
            history.append(card_to_study.word)
            total_words_reviewed += 1
            
            # Update the card's math
            card_to_study.update_card()

        # Step 4: Time Passing (Crucial Step!)
        # We must lower the counter for ALL other cards so they eventually become due
        for card in vocab_cards.values():
            if not card.is_new and card != card_to_study:
                card.review_counter -= 1

    # Save results
    output_file = 'words_history.csv'
    write_list_to_csv(history, output_file)
    print(f"History saved to {output_file}")

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    # Ensure you have a definitions.json file in the same folder!
    try:
        my_cards = load_vocab_from_json('definitions.json')
        review_session(my_cards)
    except FileNotFoundError:
        print("Error: Could not find definitions.json file.")
