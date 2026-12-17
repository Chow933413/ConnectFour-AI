# Connect Four – AI Edition

Python/TensorFlow course project. Play Human vs Human, Human vs Random Bot or Human vs ML Bot. Connect four pieces horizontally, vertically or diagonally to win.

## 1. Setup (Windows PowerShell)

Open PowerShell in the project folder (the folder containing `main.py`). Use a Python version compatible with the project's requirements (the original project uses Python 3.11).

```powershell
# Create a virtual environment only if one does not already exist
py -3.11 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -c "import numpy, tensorflow; print('Dependencies OK')"
```

If `.venv` already exists, skip its creation. The execution policy change applies only to the current PowerShell process. Without activation, use `& .\.venv\Scripts\python.exe` instead of `python` in the commands below.

## 2. Start the game

```powershell
python main.py
```

Select Human vs ML Bot to play the current saved neural network. `ml_bot.py` loads `models/model.keras` on the first ML move and caches it. Restart the game application after retraining to load the new model. The GUI and training environment both use the same game rules in `connect_four.py`.

## 3. Train or continue training

Before training, optionally back up the entire `models` folder and `statistics` folder using a new backup directory:

```powershell
$backup = 'backup_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
New-Item -ItemType Directory -Path $backup
Copy-Item models, statistics -Destination $backup -Recurse
Get-Content models/training_state.json
Get-FileHash models/model.keras
python train.py
```

With the current checkpoint present, `train.py` automatically loads it through `ai/checkpoint.py`. Each complete run adds 1,000 games against Random Bot and 3,000 games against Rule Bot. Change `RANDOM_EPISODES` and `RULE_EPISODES` at the top of `train.py` to change these counts. The model is saved every 100 episodes, at the end of each phase, and at completion. Do not close the process during a checkpoint write. If training stops between saves, progress since the last complete checkpoint may be lost.

A new training session starts automatically if `models/model.keras` is absent. For training from scratch, use a separate copy of the project without the existing models and statistics; do not delete the shared trained model.

## 4. Saved model and checkpoint files

| File | Purpose |
| --- | --- |
| `models/model.keras` | Current online DQN model used by training, evaluation and the GUI |
| `models/target_model.keras` | Target network used in training |
| `models/memory.npz` | Replay memory |
| `models/training_state.json` | Episode count, training steps, epsilon and other metadata |
| `models/model_v1_backup.keras` | Historical V1 model for comparison |

Keep the first four files together when transferring a checkpoint to continue training. Only `model.keras` is necessary for ML inference in the game. The saving and loading functions are in `ai/checkpoint.py`; no manual save command is needed during a normal run.

After training, verify the checkpoint:

```powershell
Get-Content models/training_state.json
Get-Item models/model.keras | Select-Object LastWriteTime
Get-FileHash models/model.keras
```

The episode count should increase by 4,000 after a complete default run. Restart `main.py` if the GUI was open during training.

## 5. Evaluate the win rate

```powershell
python evaluate.py
```

The script loads V1 from `model_v1_backup.keras` (if present) and the current model from `model.keras` (labelled DQN V2.0). Each plays 1,000 games against Random Bot and 1,000 against Rule Bot, alternating who starts. Training and exploration are disabled. Results are saved to `statistics/evaluation_results.csv`. Win rate = DQN wins / total games × 100. An opponent label identifies the opponent, not whose win rate is plotted. V1 results are expected to remain unchanged with the fixed random seed. A high win rate against a predictable opponent does not guarantee general strength.

## 6. Update graphs and test

```powershell
python plot_statistics.py
python test_bots.py
python test_ml_bot.py
```

Graphs are generated from the CSV files in `statistics/`. Run evaluation again before plotting if the model changed. `test_bots.py` tests rules, rewards and baseline opponents; `test_ml_bot.py` checks ML integration.

## 7. Project flow

- `main.py` starts `gui.py`.
- `gui.py` handles rendering, events, animation and scores; `connect_four.py` supplies board creation, legal placement and winning-cell detection.
- `environment.py` uses `connect_four.py` to run training games and returns the next board, reward, done flag and result.
- `train.py` loads the checkpoint, runs games, stores experiences and updates the DQN in `ai/dqn_agent.py`.
- `ai/checkpoint.py` saves and restores networks, replay memory and training metadata.
- `ml_bot.py` encodes the board and uses the saved network to choose the best legal action.
- `evaluate.py` evaluates saved models without training; `plot_statistics.py` creates graphs.

Training flow: board → legal actions → DQN action → environment step → reward and next board → replay memory → neural-network update → checkpoint.

## 8. Credits
1. LIM CHIN HUI
2. LAU YAO CHUAN
3. LIM CHEE XUEN
4. NORIEV SHOHRUKHJON
5. APAPBAYEV AZAMAT
6. MELDESH MUKHTAR
   
