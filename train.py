import time
import csv
import os
import numpy as np

from ai.dqn_agent import DQNAgent
from ai.checkpoint import save_checkpoint
from ai.checkpoint import load_checkpoint

from environment import ConnectFourEnv
from random_bot import get_random_bot_move
from rule_bot import get_rule_bot_move


# Training settings
RANDOM_EPISODES = 1000
RULE_EPISODES = 3000

PRINT_INTERVAL = 100
SAVE_INTERVAL = 100


def train(
    agent,
    opponent,
    episodes,
    opponent_name,
    total_episodes
):

    env = ConnectFourEnv(opponent)

    wins = 0
    losses = 0
    draws = 0

    recent_results = []
    recent_losses = []

    start_time = time.time()

    os.makedirs("statistics", exist_ok=True)

    filename = (
        "statistics/continued_"
        + opponent_name
        + ".csv"
    )

    new_file = (
        not os.path.exists(filename)
        or os.path.getsize(filename) == 0
    )

    print("\n================================")
    print("Opponent:", opponent_name)
    print("New episodes:", episodes)
    print("Previous episodes:", total_episodes)
    print("================================")

    with open(filename, "a", newline="") as file:

        writer = csv.writer(file)

        if new_file:

            writer.writerow([
                "Total Episodes",
                "Wins",
                "Losses",
                "Draws",
                "Win Rate",
                "Epsilon",
                "Training Loss",
                "Memory Size"
            ])

        for episode in range(1, episodes + 1):

            board = env.reset(
                ai_first=(episode % 2 == 0)
            )

            done = False

            while not done:

                valid_actions = env.get_valid_actions()

                action = agent.choose_action(
                    board,
                    valid_actions,
                    training=True
                )

                next_state, reward, done, result = (
                    env.step(action)
                )

                agent.remember(
                    board,
                    action,
                    reward,
                    next_state,
                    done
                )

                loss = agent.train_step()

                if loss is not None:

                    recent_losses.append(loss)

                board = next_state

            if result == "ai_win":

                wins += 1
                recent_results.append(1)

            elif result == "ai_loss":

                losses += 1
                recent_results.append(0)

            elif result == "draw":

                draws += 1
                recent_results.append(0)

            elif result == "illegal":

                raise RuntimeError(
                    "Illegal move detected"
                )

            agent.decay_epsilon()

            total_episodes += 1

            win_rate = wins / episode * 100

            average_loss = (
                float(np.mean(recent_losses))
                if recent_losses else 0
            )

            writer.writerow([
                total_episodes,
                wins,
                losses,
                draws,
                round(win_rate, 2),
                round(agent.epsilon, 4),
                round(average_loss, 6),
                agent.memory.size()
            ])

            if episode % PRINT_INTERVAL == 0:

                recent_win_rate = (
                    np.mean(recent_results) * 100
                )

                elapsed = time.time() - start_time

                print(
                    f"Episode: {episode}/{episodes} | "
                    f"Total: {total_episodes} | "
                    f"W: {wins} | "
                    f"L: {losses} | "
                    f"D: {draws} | "
                    f"Win Rate: {win_rate:.2f}% | "
                    f"Recent: {recent_win_rate:.2f}% | "
                    f"Epsilon: {agent.epsilon:.3f} | "
                    f"Memory: {agent.memory.size()} | "
                    f"Loss: {average_loss:.5f} | "
                    f"Time: {elapsed:.1f}s"
                )

                recent_results.clear()
                recent_losses.clear()

                file.flush()

            if episode % SAVE_INTERVAL == 0:

                save_checkpoint(
                    agent,
                    total_episodes
                )

    save_checkpoint(agent, total_episodes)

    print("\nTRAINING PHASE COMPLETED")
    print("Opponent:", opponent_name)
    print("Wins:", wins)
    print("Losses:", losses)
    print("Draws:", draws)
    print("Win Rate:", round(wins / episodes * 100, 2))

    return total_episodes


def main():

    print("CONNECT FOUR - DQN V2.0")

    agent = DQNAgent()

    total_episodes = load_checkpoint(agent)

    # Slower exploration decay
    agent.epsilon_decay = 0.999
    agent.epsilon_min = 0.05

    # Training against Random Bot
    total_episodes = train(
        agent,
        get_random_bot_move,
        RANDOM_EPISODES,
        "random",
        total_episodes
    )

    # Increase exploration for stronger opponent
    agent.epsilon = max(agent.epsilon, 0.3)

    # Training against Rule-Based Bot
    total_episodes = train(
        agent,
        get_rule_bot_move,
        RULE_EPISODES,
        "rule",
        total_episodes
    )

    save_checkpoint(agent, total_episodes)

    print("\n================================")
    print("ALL TRAINING COMPLETED")
    print("Total episodes:", total_episodes)
    print("Training steps:", agent.training_steps)
    print("Memory size:", agent.memory.size())
    print("Model saved successfully")
    print("================================")


if __name__ == "__main__":

    main()