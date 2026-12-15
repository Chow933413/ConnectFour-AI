import os
import csv
import time
import random
import numpy as np

from tensorflow import keras

from ai.dqn_agent import DQNAgent
from environment import ConnectFourEnv
from random_bot import get_random_bot_move
from rule_bot import get_rule_bot_move


GAMES = 1000
PRINT_INTERVAL = 100


def evaluate(agent, opponent, opponent_name, model_name):

    random.seed(42)
    np.random.seed(42)

    env = ConnectFourEnv(opponent)

    wins = 0
    losses = 0
    draws = 0

    total_moves = 0

    first_wins = 0
    second_wins = 0

    first_games = 0
    second_games = 0

    start_time = time.time()

    print("\n================================")
    print("Model:", model_name)
    print("Opponent:", opponent_name)
    print("Games:", GAMES)
    print("Training: Disabled")
    print("Exploration: Disabled")
    print("================================")

    for game_number in range(1, GAMES + 1):

        ai_first = game_number % 2 == 0

        board = env.reset(ai_first=ai_first)

        done = False
        moves = 0

        if ai_first:
            first_games += 1
        else:
            second_games += 1

        while not done:

            valid_actions = env.get_valid_actions()

            action = agent.choose_action(
                board,
                valid_actions,
                training=False
            )

            assert action in valid_actions

            board, reward, done, result = env.step(
                action
            )

            moves += 1

        total_moves += moves

        if result == "ai_win":

            wins += 1

            if ai_first:
                first_wins += 1
            else:
                second_wins += 1

        elif result == "ai_loss":

            losses += 1

        elif result == "draw":

            draws += 1

        else:

            raise RuntimeError(
                "Unexpected result: " + result
            )

        if game_number % PRINT_INTERVAL == 0:

            win_rate = wins / game_number * 100

            print(
                f"Game: {game_number}/{GAMES} | "
                f"W: {wins} | "
                f"L: {losses} | "
                f"D: {draws} | "
                f"Win Rate: {win_rate:.2f}%"
            )

    elapsed = time.time() - start_time

    win_rate = wins / GAMES * 100
    loss_rate = losses / GAMES * 100
    draw_rate = draws / GAMES * 100

    average_moves = total_moves / GAMES

    first_win_rate = (
        first_wins / first_games * 100
    )

    second_win_rate = (
        second_wins / second_games * 100
    )

    print("\nEVALUATION COMPLETED")

    print("Model:", model_name)
    print("Opponent:", opponent_name)

    print("Wins:", wins)
    print("Losses:", losses)
    print("Draws:", draws)

    print("Win Rate:", round(win_rate, 2), "%")
    print("Loss Rate:", round(loss_rate, 2), "%")
    print("Draw Rate:", round(draw_rate, 2), "%")

    print("Average AI Moves:", round(average_moves, 2))

    print(
        "Win Rate AI First:",
        round(first_win_rate, 2), "%"
    )

    print(
        "Win Rate AI Second:",
        round(second_win_rate, 2), "%"
    )

    print("Time:", round(elapsed, 2), "seconds")

    return [
        model_name,
        opponent_name,
        GAMES,
        wins,
        losses,
        draws,
        round(win_rate, 2),
        round(loss_rate, 2),
        round(draw_rate, 2),
        round(average_moves, 2),
        round(first_win_rate, 2),
        round(second_win_rate, 2)
    ]


def main():

    os.makedirs("statistics", exist_ok=True)

    models = {
        "DQN V1.0": "models/model_v1_backup.keras",
        "DQN V2.0": "models/model.keras"
    }

    opponents = {
        "Random": get_random_bot_move,
        "Rule": get_rule_bot_move
    }

    results = []

    for model_name, model_path in models.items():

        if not os.path.exists(model_path):

            print("Model not found:", model_path)
            continue

        agent = DQNAgent()

        agent.model = keras.models.load_model(
            model_path,
            compile=False
        )

        agent.epsilon = 0.0

        for opponent_name, opponent in opponents.items():

            result = evaluate(
                agent,
                opponent,
                opponent_name,
                model_name
            )

            results.append(result)

    if not results:
        print("No models evaluated.")
        return

    filename = "statistics/evaluation_results.csv"

    with open(filename, "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Model",
            "Opponent",
            "Games",
            "Wins",
            "Losses",
            "Draws",
            "Win Rate",
            "Loss Rate",
            "Draw Rate",
            "Average AI Moves",
            "AI First Win Rate",
            "AI Second Win Rate"
        ])

        writer.writerows(results)

    print("\n================================")
    print("ALL EVALUATIONS COMPLETED")
    print("Results saved:", filename)
    print("================================")


if __name__ == "__main__":
    main()