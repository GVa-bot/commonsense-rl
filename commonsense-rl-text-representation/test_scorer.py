from scorer import LinearScorer
import torch
import textworld.gym
import gym
from textworld import EnvInfos

from embeddings.sentence_encoders import SentenceEncoder
import spacy

import re


def filter_cmds(cmds_list, cmds_to_filter={"examine", "look", "inventory", "go"}):
  """
  Filter out some commands from `cmds_list` and returns a new list without those.
  The goal is to remove "useless" commands that do not lead to new observations 
  such as 'examine', 'look', 'inventory'. 
  The information provided by these commands is always already known to the agent.
  
  Args:
    cmds_list(list) : The input list of commands.
    cmds_to_filter(set) : The the command verbs to remove from `cmds_list`.
  
  Returns:
    cmds_list_filtered(list) : The list of filtered commands.
  """
  cmds_list_filtered = list()
  for cmd in cmds_list:
    if cmd.split(' ')[0] not in cmds_to_filter:
      cmds_list_filtered.append(cmd)

  return cmds_list_filtered


if __name__ == "__main__":
    batch_size = 2
    test_game_files = [
                        "games/iqa/easy/train/tw-iqa-cleanup-objects1-take1-rooms1-train-8nq3SWoaFxWxUVYa.ulx",
                        "games/iqa/medium/train/tw-iqa-cleanup-objects3-take3-rooms1-train-1dK2ivKYhDNNcerj.ulx"
                      ]

    env_id = textworld.gym.register_games(test_game_files,
                                          request_infos=EnvInfos(admissible_commands=True, description=True),
                                          batch_size=batch_size,  # Controls how many games are played in batch
                                          )
    env = gym.make(env_id)

    x_obs = torch.rand((10, 512))
    x_cmds = torch.rand((10, 30, 512))

    s = LinearScorer(x_obs.size(1)+x_cmds.size(2), '')

    scores, probs, index, value = s(x_obs, x_cmds)

    obs, infos = env.reset()

    print("==== OBS", obs)
    print("==== DESCR", infos['description'])

    print(*infos["admissible_commands"])

    encoder = SentenceEncoder(output_attentions=True)

    # obs = [re.sub(r'(\s|^)(\W+ | \_+ | \$+)\s', " ", ob) for ob in obs]
    obs = [re.split(r'\s(?=Welcome to TextWorld!)', ob)[-1] for ob in obs]
    print(obs)

    obs_embs = encoder.encode(list(obs), return_attention_weights=True, return_encodings=True)

    sorted_att = torch.argsort(obs_embs['attention_weights'])
    token_ids = obs_embs['encodings']['input_ids']

    sorted_token_ids = token_ids[0][sorted_att[0]]

    sorted_tokens = encoder.tokenizer.convert_ids_to_tokens(sorted_token_ids)
    
    print(sorted_tokens)

    # Test env.step()
    # while True:
    #     cmds_list = [filter_cmds(infos['admissible_commands'][b]) for b in range(batch_size)]

    #     rand_cmds_idx = [torch.randint(0, len(cmds_list[b]), (1,)) 
    #                         for b in range(batch_size)]
    #     commands = [cmds_list[i][c] 
    #                         for i, c in enumerate(rand_cmds_idx)]

    #     print("Commands", commands)
    #     obs, scores, dones, infos = env.step(commands)

    #     print(obs)
    #     print("===")
    #     print(infos['description'])

    #     print("scores", scores)
    #     print("dones", dones)

    #     input()