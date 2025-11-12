#!/usr/bin/env bash

python twc_make_game.py --objects 6 --rooms 3 --output_dir ijcai_games/train --num_games 3 --train
python twc_make_game.py --objects 7 --rooms 3 --output_dir ijcai_games/train --num_games 3 --train
python twc_make_game.py --objects 6 --rooms 4 --output_dir ijcai_games/train --num_games 2 --train
python twc_make_game.py --objects 7 --rooms 4 --output_dir ijcai_games/train --num_games 2 --train

python twc_make_game.py --objects 6 --rooms 3 --output_dir ijcai_games/valid --num_games 3 --train
python twc_make_game.py --objects 7 --rooms 3 --output_dir ijcai_games/valid --num_games 3 --train
python twc_make_game.py --objects 6 --rooms 4 --output_dir ijcai_games/valid --num_games 2 --train
python twc_make_game.py --objects 7 --rooms 4 --output_dir ijcai_games/valid --num_games 2 --train

python twc_make_game.py --objects 6 --rooms 3 --output_dir ijcai_games/test --num_games 3 --test
python twc_make_game.py --objects 7 --rooms 3 --output_dir ijcai_games/test --num_games 3 --test
python twc_make_game.py --objects 6 --rooms 4 --output_dir ijcai_games/test --num_games 2 --test
python twc_make_game.py --objects 7 --rooms 4 --output_dir ijcai_games/test --num_games 2 --test


####
python twc_make_game.py --objects 6 --rooms 3 --output_dir ijcai_games/dense/train --num_games 3 --train --intermediate_reward 1
python twc_make_game.py --objects 7 --rooms 3 --output_dir ijcai_games/dense/train --num_games 3 --train --intermediate_reward 1
python twc_make_game.py --objects 6 --rooms 4 --output_dir ijcai_games/dense/train --num_games 2 --train --intermediate_reward 1
python twc_make_game.py --objects 7 --rooms 4 --output_dir ijcai_games/dense/train --num_games 2 --train --intermediate_reward 1

python twc_make_game.py --objects 6 --rooms 3 --output_dir ijcai_games/dense/valid --num_games 3 --train --intermediate_reward 1
python twc_make_game.py --objects 7 --rooms 3 --output_dir ijcai_games/dense/valid --num_games 3 --train --intermediate_reward 1
python twc_make_game.py --objects 6 --rooms 4 --output_dir ijcai_games/dense/valid --num_games 2 --train --intermediate_reward 1
python twc_make_game.py --objects 7 --rooms 4 --output_dir ijcai_games/dense/valid --num_games 2 --train --intermediate_reward 1

python twc_make_game.py --objects 6 --rooms 3 --output_dir ijcai_games/dense/test --num_games 3 --test --intermediate_reward 1
python twc_make_game.py --objects 7 --rooms 3 --output_dir ijcai_games/dense/test --num_games 3 --test --intermediate_reward 1
python twc_make_game.py --objects 6 --rooms 4 --output_dir ijcai_games/dense/test --num_games 2 --test --intermediate_reward 1
python twc_make_game.py --objects 7 --rooms 4 --output_dir ijcai_games/dense/test --num_games 2 --test --intermediate_reward 1