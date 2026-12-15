import os
import csv
import matplotlib.pyplot as plt


os.makedirs("statistics", exist_ok=True)


def plot_evaluation():

    filename = "statistics/evaluation_results.csv"

    if not os.path.exists(filename):
        print("Evaluation results not found.")
        return

    labels = []

    wins = []
    losses = []
    draws = []

    with open(filename, "r") as file:

        reader = csv.DictReader(file)

        for row in reader:

            label = (
                row["Model"]
                + "\nvs "
                + row["Opponent"]
            )

            labels.append(label)

            wins.append(float(row["Win Rate"]))
            losses.append(float(row["Loss Rate"]))
            draws.append(float(row["Draw Rate"]))

    bottom = []

    for i in range(len(wins)):
        bottom.append(wins[i] + draws[i])

    plt.figure(figsize=(11, 6))

    plt.bar(labels, wins, label="Wins", color="green")

    plt.bar(
        labels,
        draws,
        bottom=wins,
        label="Draws",
        color="gray"
    )

    plt.bar(
        labels,
        losses,
        bottom=bottom,
        label="Losses",
        color="red"
    )

    for i in range(len(wins)):

        plt.text(
            i,
            max(wins[i] / 2, 2),
            str(wins[i]) + "%",
            ha="center",
            color="white",
            fontweight="bold"
        )

    plt.title("Connect Four - DQN Evaluation")
    plt.ylabel("Percentage (%)")
    plt.ylim(0, 100)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        "statistics/evaluation_graph.png",
        dpi=300
    )

    plt.close()

    print("Evaluation graph saved.")


def plot_training(filename, output_name, title):

    if not os.path.exists(filename):
        print("File not found:", filename)
        return

    episodes = []
    win_rates = []
    epsilon_values = []
    losses = []

    with open(filename, "r") as file:

        reader = csv.DictReader(file)

        for row in reader:

            if "Total Episodes" in row:
                episode = row["Total Episodes"]
            else:
                episode = row["Episode"]

            episodes.append(int(episode))

            win_rates.append(
                float(row["Win Rate"])
            )

            epsilon_values.append(
                float(row["Epsilon"])
            )

            losses.append(
                float(row["Training Loss"])
            )

    plt.figure(figsize=(10, 5))

    plt.plot(
        episodes,
        win_rates,
        label="Win Rate"
    )

    plt.title(title + " - Win Rate")
    plt.xlabel("Episodes")
    plt.ylabel("Win Rate (%)")
    plt.ylim(0, 100)
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        "statistics/" + output_name + "_winrate.png",
        dpi=300
    )

    plt.close()

    plt.figure(figsize=(10, 5))

    plt.plot(episodes, losses)

    plt.title(title + " - Training Loss")
    plt.xlabel("Episodes")
    plt.ylabel("MSE Loss")
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        "statistics/" + output_name + "_loss.png",
        dpi=300
    )

    plt.close()

    plt.figure(figsize=(10, 5))

    plt.plot(episodes, epsilon_values)

    plt.title(title + " - Epsilon Decay")
    plt.xlabel("Episodes")
    plt.ylabel("Epsilon")
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        "statistics/" + output_name + "_epsilon.png",
        dpi=300
    )

    plt.close()

    print("Training graphs saved:", output_name)


def main():

    plot_evaluation()

    files = [
        (
            "statistics/training_random.csv",
            "v1_random",
            "DQN V1 - Random Bot"
        ),
        (
            "statistics/training_rule.csv",
            "v1_rule",
            "DQN V1 - Rule Bot"
        ),
        (
            "statistics/continued_random.csv",
            "v2_random",
            "DQN V2 - Random Bot"
        ),
        (
            "statistics/continued_rule.csv",
            "v2_rule",
            "DQN V2 - Rule Bot"
        )
    ]

    for filename, output_name, title in files:

        plot_training(
            filename,
            output_name,
            title
        )

    print("\nALL GRAPHS GENERATED")


if __name__ == "__main__":
    main()