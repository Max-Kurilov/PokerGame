# I used AI assistance (ChatGPT) to help debug, comments and improve parts of the program.
# All final code was reviewed and understood by me.

import random
import turtle


# Screen / UI setup

screen = turtle.Screen()
screen.setup(1000, 600)          # window size
screen.bgcolor("grey")           # background color

# Ask the user how many players will play (only 2 to 4)
while True:
    try:
        num_players = int(screen.textinput("Players", "How many players? (2-4) "))
        if 2 <= num_players <= 4:
            break
        else:
            print("Enter a number between 2 and 4.")
    except ValueError:
        print("Enter a valid integer.")


# Game data (players / deck / states)

players = []

# Create player objects (simple dictionaries)
for i in range(num_players):
    players.append({
        "name": "Player " + str(i + 1),
        "bet": 0,           # current bet amount this round
        "folded": False,    # did the player fold?
        "pot": 100          # starting money
    })

# Ranks are strings, where 11=J, 12=Q, 13=K, 14=A
rank = ("2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14")
suits = ("♠", "♥", "♦", "♣")

# Simple button hitboxes for mouse clicks
buttons = {
    "Fold": {"x": -200, "y": -200, "w": 100, "h": 50},
    "Bet": {"x": -50, "y": -200, "w": 100, "h": 50},
}

# Central game state that tracks the current round
game_state = {
    "big_blind": 20,
    "stage": 1,                 # 1=preflop, 2=flop, 3=turn, 4=river/showdown
    "current_bet": 20,          # amount to call
    "bank": 0,                  # total money in the middle
    "players": players,
    "current_player": 0,        # whose turn it is
    "waiting_for_action": True  # blocks clicks when round is advancing
}

# Ranking values for comparing poker hands
combo = {
    "high_card": 1,
    "pair": 2,
    "two_pairs": 3,
    "three": 4,
    "straight": 5,
    "flush": 6,
    "full_house": 7,
    "straight_flush": 8
}

# Turtle used for drawing everything
tur = turtle.Turtle()
tur.speed(100)


# Draw the poker table background

tur.color("green")
tur.penup()
tur.goto(-200, -150)

tur.pendown()
tur.fillcolor("green")
tur.begin_fill()
tur.goto(200, -150)
tur.goto(200, 150)
tur.goto(-200, 150)
tur.goto(-200, -150)
tur.end_fill()

# Add some rounded ends (just decoration)
tur.begin_fill()
tur.circle(150)
tur.goto(200, -150)
tur.circle(150)
tur.end_fill()
tur.penup()


# UI helpers

def button(turt, x, y, w, h, text):
    """Draws a rectangular button with text."""
    turt.penup()
    turt.color("black")
    turt.goto(x, y)
    turt.pendown()
    turt.begin_fill()

    # Draw rectangle
    for i in range(2):
        turt.forward(w)
        turt.right(90)
        turt.forward(h)
        turt.right(90)

    turt.end_fill()
    turt.penup()

    # Write label on the button
    turt.goto(x + w / 10, y - h / 1.5)
    turt.color("white")
    turt.write(text, font=("Arial", 20))

def card(turt, rank, suit, xpos, ypos, color="white", boarder_color="black", w=50, h=80):
    """Draws one playing card at (xpos, ypos) with rank/suit."""
    # Draw card rectangle
    turt.penup()
    turt.goto(xpos, ypos)
    turt.pendown()
    turt.fillcolor("white")
    turt.begin_fill()
    for i in range(2):
        turt.forward(w)
        turt.right(90)
        turt.forward(h)
        turt.right(90)
    turt.end_fill()

    # Draw border
    turt.pensize(2)
    turt.color(boarder_color)
    for i in range(2):
        turt.forward(w)
        turt.right(90)
        turt.forward(h)
        turt.right(90)

    turt.penup()

    # Red for hearts/diamonds, black for spades/clubs
    if suit == "A" or suit == "Y":
        turt.color("black")
    else:
        turt.color("red")

    # Face cards: 11=J, 12=Q, 13=K, 14=A
    if rank == "11":
        turt.goto(turt.xcor() + w / 4, turt.ycor() - h / 5)
        turt.write("J" + suit, font=("Arial", 8, "bold"), align="center")
        turt.goto(turt.xcor() + w - w / 4 - w / 2.8, turt.ycor() - h + h / 5 + h / 10)
        turt.write("J" + suit, font=("Arial", 8, "bold"))
        turt.goto(turt.xcor() + w / 2.8 - w / 1.4, turt.ycor() - h / 10 + h / 3)
        turt.write("J", font=("Arial", 25, "bold"))

    elif rank == "12":
        turt.goto(turt.xcor() + w / 4, turt.ycor() - h / 5)
        turt.write("Q" + suit, font=("Arial", 8, "bold"), align="center")
        turt.goto(turt.xcor() + w - w / 4 - w / 2.8, turt.ycor() - h + h / 5 + h / 10)
        turt.write("Q" + suit, font=("Arial", 8, "bold"))
        turt.goto(turt.xcor() + w / 2.8 - w / 1.4, turt.ycor() - h / 10 + h / 3)
        turt.write("Q", font=("Arial", 25, "bold"))

    elif rank == "13":
        turt.goto(turt.xcor() + w / 4, turt.ycor() - h / 5)
        turt.write("K" + suit, font=("Arial", 8, "bold"), align="center")
        turt.goto(turt.xcor() + w - w / 4 - w / 2.8, turt.ycor() - h + h / 5 + h / 10)
        turt.write("K" + suit, font=("Arial", 8, "bold"))
        turt.goto(turt.xcor() + w / 2.8 - w / 1.4, turt.ycor() - h / 10 + h / 3)
        turt.write("K", font=("Arial", 25, "bold"))

    elif rank == "14":
        turt.goto(turt.xcor() + w / 4, turt.ycor() - h / 5)
        turt.write("A" + suit, font=("Arial", 8, "bold"), align="center")
        turt.goto(turt.xcor() + w - w / 4 - w / 2.8, turt.ycor() - h + h / 5 + h / 10)
        turt.write("A" + suit, font=("Arial", 8, "bold"))
        turt.goto(turt.xcor() + w / 2.8 - w / 1.4, turt.ycor() - h / 10 + h / 3)
        turt.write("A", font=("Arial", 25, "bold"))

    # Number cards: draw pips (suit symbols) in different layouts
    elif int(rank) == 2:
        turt.goto(turt.xcor() + w / 4, turt.ycor() - h / 5)
        turt.write(rank + suit, font=("Arial", 8, "bold"), align="center")
        turt.goto(turt.xcor() + w - w / 4 - w / 2.8, turt.ycor() - h + h / 5 + h / 10)
        turt.write(rank + suit, font=("Arial", 8, "bold"))

        turt.goto(xpos + w / 2, ypos - h * 0.75)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")

        turt.goto(xpos + w / 2, ypos - h * 0.25)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")

    elif int(rank) == 3:
        turt.goto(turt.xcor() + w / 4, turt.ycor() - h / 5)
        turt.write(rank + suit, font=("Arial", 8, "bold"), align="center")
        turt.goto(turt.xcor() + w - w / 4 - w / 2.8, turt.ycor() - h + h / 5 + h / 10)
        turt.write(rank + suit, font=("Arial", 8, "bold"))

        turt.goto(xpos + w / 2, ypos - h * 0.8)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")

        turt.goto(xpos + w / 2, ypos - h * 0.5)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")

        turt.goto(xpos + w / 2, ypos - h * 0.2)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")

    elif int(rank) == 4:
        turt.goto(turt.xcor() + w / 4, turt.ycor() - h / 5)
        turt.write(rank + suit, font=("Arial", 8, "bold"), align="center")
        turt.goto(turt.xcor() + w - w / 4 - w / 2.8, turt.ycor() - h + h / 5 + h / 10)
        turt.write(rank + suit, font=("Arial", 8, "bold"))

        turt.goto(xpos + w * 0.2, ypos - h * 0.85)
        turt.write(suit, font=("Arial", 10, "bold"))
        turt.goto(xpos + w * 0.6, ypos - h * 0.85)
        turt.write(suit, font=("Arial", 10, "bold"))

        turt.goto(xpos + w * 0.2, ypos - h * 0.35)
        turt.write(suit, font=("Arial", 10, "bold"))
        turt.goto(xpos + w * 0.6, ypos - h * 0.35)
        turt.write(suit, font=("Arial", 10, "bold"))

    elif int(rank) == 5:
        turt.goto(turt.xcor() + w / 4, turt.ycor() - h / 5)
        turt.write(rank + suit, font=("Arial", 8, "bold"), align="center")
        turt.goto(turt.xcor() + w - w / 4 - w / 2.8, turt.ycor() - h + h / 5 + h / 10)
        turt.write(rank + suit, font=("Arial", 8, "bold"))

        turt.goto(xpos + w * 0.2, ypos - h * 0.85)
        turt.write(suit, font=("Arial", 10, "bold"))
        turt.goto(xpos + w * 0.6, ypos - h * 0.85)
        turt.write(suit, font=("Arial", 10, "bold"))

        turt.goto(xpos + w * 0.2, ypos - h * 0.35)
        turt.write(suit, font=("Arial", 10, "bold"))
        turt.goto(xpos + w * 0.6, ypos - h * 0.35)
        turt.write(suit, font=("Arial", 10, "bold"))

        turt.goto(xpos + w / 2, ypos - h * 0.6)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")

    elif int(rank) == 6:
        turt.goto(turt.xcor() + w / 4, turt.ycor() - h / 5)
        turt.write(rank + suit, font=("Arial", 8, "bold"), align="center")
        turt.goto(turt.xcor() + w - w / 4 - w / 2.8, turt.ycor() - h + h / 5 + h / 10)
        turt.write(rank + suit, font=("Arial", 8, "bold"))

        for xx in [0.3, 0.5, 0.7]:
            turt.goto(xpos + w * xx, ypos - h * 0.75)
            turt.write(suit, font=("Arial", 10, "bold"))
        for xx in [0.3, 0.5, 0.7]:
            turt.goto(xpos + w * xx, ypos - h * 0.25)
            turt.write(suit, font=("Arial", 10, "bold"))

    elif int(rank) == 7:
        turt.goto(turt.xcor() + w / 4, turt.ycor() - h / 5)
        turt.write(rank + suit, font=("Arial", 8, "bold"), align="center")
        turt.goto(turt.xcor() + w - w / 4 - w / 2.8, turt.ycor() - h + h / 5 + h / 10)
        turt.write(rank + suit, font=("Arial", 8, "bold"))

        for xx in [0.3, 0.5, 0.7]:
            turt.goto(xpos + w * xx, ypos - h * 0.75)
            turt.write(suit, font=("Arial", 10, "bold"))
            turt.goto(xpos + w * xx, ypos - h * 0.25)
            turt.write(suit, font=("Arial", 10, "bold"))

        turt.goto(xpos + w / 2, ypos - h * 0.5)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")

    elif int(rank) == 8:
        turt.goto(turt.xcor() + w / 4, turt.ycor() - h / 5)
        turt.write(rank + suit, font=("Arial", 8, "bold"), align="center")
        turt.goto(turt.xcor() + w - w / 4 - w / 2.8, turt.ycor() - h + h / 5 + h / 10)
        turt.write(rank + suit, font=("Arial", 8, "bold"))

        turt.goto(xpos + w / 2, ypos - h * 0.9)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")
        turt.goto(xpos + w / 2, ypos - h * 0.7)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")
        turt.goto(xpos + w / 2, ypos - h * 0.5)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")
        turt.goto(xpos + w / 2, ypos - h * 0.3)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")

        turt.goto(xpos + w * 0.2, ypos - h * 0.85)
        turt.write(suit, font=("Arial", 10, "bold"))
        turt.goto(xpos + w * 0.6, ypos - h * 0.85)
        turt.write(suit, font=("Arial", 10, "bold"))

        turt.goto(xpos + w * 0.2, ypos - h * 0.35)
        turt.write(suit, font=("Arial", 10, "bold"))
        turt.goto(xpos + w * 0.6, ypos - h * 0.35)
        turt.write(suit, font=("Arial", 10, "bold"))

    elif int(rank) == 9:
        turt.goto(turt.xcor() + w / 4, turt.ycor() - h / 5)
        turt.write(rank + suit, font=("Arial", 8, "bold"), align="center")
        turt.goto(turt.xcor() + w - w / 4 - w / 2.8, turt.ycor() - h + h / 5 + h / 10)
        turt.write(rank + suit, font=("Arial", 8, "bold"))

        turt.goto(xpos + w / 2, ypos - h * 0.9)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")
        turt.goto(xpos + w / 2, ypos - h * 0.7)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")
        turt.goto(xpos + w / 2, ypos - h * 0.5)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")
        turt.goto(xpos + w / 2, ypos - h * 0.3)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")
        turt.goto(xpos + w / 2, ypos - h * 0.15)
        turt.write(suit, font=("Arial", 10, "bold"), align="center")

        turt.goto(xpos + w * 0.2, ypos - h * 0.85)
        turt.write(suit, font=("Arial", 10, "bold"))
        turt.goto(xpos + w * 0.6, ypos - h * 0.85)
        turt.write(suit, font=("Arial", 10, "bold"))

        turt.goto(xpos + w * 0.2, ypos - h * 0.35)
        turt.write(suit, font=("Arial", 10, "bold"))
        turt.goto(xpos + w * 0.6, ypos - h * 0.35)
        turt.write(suit, font=("Arial", 10, "bold"))

    elif int(rank) == 10:
        turt.goto(turt.xcor() + w / 4, turt.ycor() - h / 5)
        turt.write(rank + suit, font=("Arial", 8, "bold"), align="center")
        turt.goto(turt.xcor() + w - w / 4 - w / 2.8, turt.ycor() - h + h / 5 + h / 10)
        turt.write(rank + suit, font=("Arial", 8, "bold"))

        for xx in [0.35, 0.65]:
            for yy in [0.8, 0.63, 0.5, 0.37, 0.2]:
                turt.goto(xpos + w * xx, ypos - h * yy)
                turt.write(suit, font=("Arial", 10, "bold"), align="center")


# Draw action buttons on the screen
button(tur, -200, -200, 100, 50, "Fold")
button(tur, -50, -200, 100, 50, "Bet")


def end_screen(winner_name):
    """Shows the winner on the screen and stops the game input."""
    tur.penup()
    tur.goto(0, 250)
    tur.color("black")
    tur.write(f"Winner: {winner_name}", align="center", font=("Arial", 36, "bold"))
    screen.onclick(None)  # stop accepting clicks


# Poker hand evaluation helpers

def high_card(player):
    """Returns the highest single card from hand + table."""
    cards = player["hand"] + game_state["table_cards"]
    highest = cards[0]
    for c in cards:
        if int(c[0]) > int(highest[0]):
            highest = c
    return highest


def pair(player):
    """Returns one pair if it exists, otherwise None."""
    cards = player["hand"] + game_state["table_cards"]
    for c1 in cards:
        same = [c2 for c2 in cards if c2[0] == c1[0]]
        if len(same) == 2:
            return same
    return None


def two_pairs(player):
    """Returns two different pairs if they exist."""
    cards = player["hand"] + game_state["table_cards"]
    pairs = []
    for c in cards:
        same = [x for x in cards if x[0] == c[0]]
        if len(same) == 2 and same not in pairs:
            pairs.append(same)
    if len(pairs) >= 2:
        return pairs[0] + pairs[1]
    return None


def three(player):
    """Returns three of a kind if it exists."""
    cards = player["hand"] + game_state["table_cards"]
    for c in cards:
        same = [x for x in cards if x[0] == c[0]]
        if len(same) == 3:
            return same
    return None


def straight(player):
    cards = player["hand"] + game_state["table_cards"]
    ranks = sorted({int(c[0]) for c in cards})
    run = []

    for r in ranks:
        if not run or r == run[-1] + 1:
            run.append(r)
            if len(run) >= 5:
                result = []
                for rr in run[-5:]:
                    for c in cards:
                        if int(c[0]) == rr:
                            result.append(c)
                            break
                return result
        else:
            run = [r]
    return None


def flush(player):
    """Returns a flush (5 cards same suit) if it exists."""
    cards = player["hand"] + game_state["table_cards"]
    ss = {}
    for c in cards:
        ss.setdefault(c[1], []).append(c)
    for suit_cards in ss.values():
        if len(suit_cards) >= 5:
            return suit_cards[:5]
    return None


def full_house(player):
    """Returns a full house (three of a kind + a pair) if it exists."""
    t = three(player)
    if not t:
        return None
    cards = player["hand"] + game_state["table_cards"]
    rest = [c for c in cards if c[0] != t[0][0]]
    for c in rest:
        p = [x for x in rest if x[0] == c[0]]
        if len(p) == 2:
            return t + p
    return None


def straight_flush(player):
    """Returns a straight flush if it exists."""
    cards = player["hand"] + game_state["table_cards"]
    ss = {}
    for c in cards:
        ss.setdefault(c[1], []).append(c)
    for suit_cards in ss.values():
        if len(suit_cards) < 5:
            continue
        ranks = sorted({int(c[0]) for c in suit_cards})
        run = []
        for r in ranks:
            if not run or r == run[-1] + 1:
                run.append(r)
                if len(run) >= 5:
                    result = []
                    for rr in run[-5:]:
                        for c in suit_cards:
                            if int(c[0]) == rr:
                                result.append(c)
                                break
                    return result
            else:
                run = [r]
    return None


def best_hand(player):
    if straight_flush(player):
        return ("straight_flush", straight_flush(player))
    if full_house(player):
        return ("full_house", full_house(player))
    if flush(player):
        return ("flush", flush(player))
    if straight(player):
        return ("straight", straight(player))
    if three(player):
        return ("three", three(player))
    if two_pairs(player):
        return ("two_pairs", two_pairs(player))
    if pair(player):
        return ("pair", pair(player))
    return ("high_card", [high_card(player)])


def hand_strength(hand):
    """Converts a combo into a comparable score (combo strength + ranks)."""
    combo_name, cards = hand
    strength = combo[combo_name]
    ranks = sorted([int(c[0]) for c in cards], reverse=True)
    return (strength, ranks)


# Input / betting logic

def on_button(x, y):
    """Checks if the click is inside a button area."""
    for name, b in buttons.items():
        if (b["x"] <= x <= b["x"] + b["w"] and
                b["y"] >= y >= b["y"] - b["h"]):
            return name


def betting(x, y):
    """Mouse click handler: Fold or Bet for the current player."""
    player = game_state["players"][game_state["current_player"]]
    onB = on_button(x, y)

    # Ignore clicks if it's not time for action, no button hit, or player already folded
    if (not game_state["waiting_for_action"]) or (not onB) or player["folded"]:
        return

    if onB == "Fold":
        print(player["name"] + " folds")
        player["folded"] = True

    elif onB == "Bet":
        # This is basically a "call" button right now
        call_amount = game_state["current_bet"]
        if call_amount > player["pot"]:
            call_amount = player["pot"]
        player["bet"] = call_amount
        print(player["name"] + " calls " + str(call_amount))

    # Move turn to the next active (not folded) player
    for i in range(len(game_state["players"])):
        game_state["current_player"] = (game_state["current_player"] + 1) % len(game_state["players"])
        next_player = game_state["players"][game_state["current_player"]]
        if not next_player["folded"]:
            break

    # Check if all active players matched the current bet
    all_done = True
    for p in game_state["players"]:
        if not p["folded"] and p["bet"] != game_state["current_bet"]:
            all_done = False
            break

    # If betting round is complete, advance the game stage
    if all_done:
        game_state["waiting_for_action"] = False
        next_game_and_winner()

    # Update bank amount (total bets)
    game_state["bank"] = sum(p["bet"] for p in game_state["players"])
    print("Current bank: " + str(game_state["bank"]))


# Round progression (flop/turn/river + showdown)

def next_game_and_winner():
    """Advances the game stage and decides the winner at showdown."""
    # Remove the bet from each player's pot
    for p in game_state["players"]:
        p["pot"] -= p["bet"]

    # Update bank (money in the middle)
    game_state["bank"] = sum(p["bet"] for p in game_state["players"])

    # Stage 1 -> Stage 2: deal flop (3 community cards)
    if game_state["stage"] == 1:
        game_state["stage"] = 2
        for i in range(3):
            c = random.choice(game_state["deck"])
            game_state["deck"].remove(c)
            game_state["table_cards"].append(c)
        new_game()

    # Stage 2 -> Stage 3: deal turn (1 card)
    elif game_state["stage"] == 2:
        game_state["stage"] = 3
        c = random.choice(game_state["deck"])
        game_state["deck"].remove(c)
        game_state["table_cards"].append(c)
        new_game()

    # Stage 3 -> Stage 4: deal river (1 card)
    elif game_state["stage"] == 3:
        game_state["stage"] = 4
        c = random.choice(game_state["deck"])
        game_state["deck"].remove(c)
        game_state["table_cards"].append(c)
        new_game()

    # Stage 4: compare hands and pick the winner
    if game_state["stage"] == 4:
        for p in game_state["players"]:
            print(p["name"], p["hand"], "Pot:", p["pot"])

        winner = None
        best = None

        for p in game_state["players"]:
            if p["folded"]:
                continue
            hand = best_hand(p)
            power = hand_strength(hand)
            if best is None or power > best:
                best = power
                winner = p

        # Show the winner and stop the game
        print("Winner is:", winner["name"])
        end_screen(winner["name"])
        return


def new_game():
    """Resets bets for the next stage and redraws table cards."""
    # Reset bets for the new betting round
    for p in game_state["players"]:
        p["bet"] = 0

    game_state["current_player"] = 0
    game_state["waiting_for_action"] = True

    # Draw community cards based on stage
    if game_state["stage"] == 2:
        for i, c in enumerate(game_state.get("table_cards", [])):
            card(tur, c[0], c[1], -90 + 65 * i, 40)
    elif game_state["stage"] == 3:
        card(tur, game_state["deck"][3][0], game_state["deck"][3][0], -155, 40)
    elif game_state["stage"] == 4:
        card(tur, game_state["deck"][4][0], game_state["deck"][4][0], 105, 40)

    # Enable clicking for the next player's action
    screen.onclick(betting)


# Start a new game (deal hole cards)

def game():

    deck = []

    for r in rank:
        for s in suits:
            deck.append((r, s))

    random.shuffle(deck)
    game_state["deck"] = deck


    for p in game_state["players"]:
        p["hand"] = []
    game_state["table_cards"] = []


    for i in range(2):
        for player in game_state["players"]:
            c = random.choice(game_state["deck"])
            game_state["deck"].remove(c)
            player["hand"].append(c)


    for p in game_state["players"]:
        print(p["name"] + ": " + str(p["hand"]))

    new_game()


# Run the game once and keep the window open
game()
screen.mainloop()
