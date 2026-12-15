from ai.dqn_agent import DQNAgent
from environment import ConnectFourEnv
from random_bot import get_random_bot_move


agent = DQNAgent()

env = ConnectFourEnv(get_random_bot_move)

board = env.reset(ai_first=True)

agent.model.summary()

valid_actions = env.get_valid_actions()

action = agent.choose_action(board, valid_actions)

next_state, reward, done, info = env.step(action)

agent.remember(
    board,
    action,
    reward,
    next_state,
    done
)

print("\nDQN TEST")
print("Board:", board)
print("Valid actions:", valid_actions)
print("Selected action:", action)
print("Reward:", reward)
print("Done:", done)
print("Result:", info)
print("Memory size:", agent.memory.size())

assert action in valid_actions
assert agent.memory.size() == 1

print("\nDQN TEST PASSED")