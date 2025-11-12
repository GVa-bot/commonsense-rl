## IQA Cleanup Games

This directory contains a set of 90 games created based on the dataset available in the folder ```iqa_dataset```.
This set of games has been generated using the script:
```bash
$ ./make_cleanup_games.sh
```

#### Difficulty level
The games are grouped into three difficulty levels as follows.

* **Easy level**: games in the ```easy``` directory have only *1 room and up to 3 objects* that need to be placed in
their appropriate location.
* **Medium level**: games with a ```medium``` difficulty level have either:
    * *4 or 5 objects shuffled across 3 or 4 rooms*: given the higher number of rooms, we expect that the agent will
    need to effectively leverage the belief graph in order to solve this kind of game;
    * *6 or 7 objects shuffled across 1 or 2 rooms*: given the high number of objects and the small number of rooms,
    in this case we expect that the agent will need to rely more on the commonsense knowledge graph.
* **Hard level**: ```hard``` games have *4 or 5 rooms with 8 to 10 objects*.
The agent needs to appropriately combine knowledge extracted from both the commonsense knowledge graph 
and the belief graph.

#### Training and test set
For each difficulty level, 30 cleanup games have been generated and separated into 3 directories.
* ```train```: this directory contains 10 games generated using a subset that accounts
for two thirds of the whole list of entities defined in ```iqa_dataset```.
* ```test```: this directory contains 10 test games that involve only the remaining entities that have not been included
in the games used for training purposes. This set of games is meant to measure the compositional generalization
capabilities of the agent with respect to the commonsense knowledge graph.
* ```valid```: this directory further provides 10 test games that share the same set of entities that has been
used to generate the training games.

#### Game structure
Some details about the structure of each game are directly embedded in the name of the file, as in the FTWP games.
As an example, the game

```
./medium/test_shared/tw-iqa-cleanup-objects5-take4-rooms4-train-pkOMukdBcYEGuqx0.ulx
```

has 5 objects shuffled in 4 rooms. One of these objects is already placed in the inventory at the beginning of the game.
Therefore the agent only has to take 4 out of the 5 objects in the environment. The game has been generated using the
subset of the entities reserved for training purposes.

More details about the structure of each game can be accessed by inspecting its metadata.
For instance, the maximum score and the complete list of entities in each game can be retrieved as follows:

```python
from textworld import Game
game = Game.load("<file-name>.json")
max_score = game.metadata["max_score"]
entities = game.metadata["entities"]
```
