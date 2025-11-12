
# Language Aware Agent for Text Based Reinforcement Learning

## Requirements

Set up the environment with `conda`.

For use with CPU-only (recommended for small tests only), install the requirements with"

### Conda environment

```
conda create python=3.8 --prefix commonsense-env/
```

```bash
pip install -r requirements.txt.
```

### For GPU use

```bash
conda install pytorch torchvision torchaudio cudatoolkit=11.3 -c pytorch
```

Then, install the cuda-capable PyTorch package:

```
pip install torch==1.12.0+cu113 -f https://download.pytorch.org/whl/torch_stable.html
```

### Using AMR

To use AMR, you must install `fairseq==0.8.0` and modify one of its files in `/commonsense-env/lib/python3.8/site-packages/fairseq/search.py`, line 81:

Replace
```
    torch.div(self.indices_buf, vocab_size, out=self.beams_buf)
```

With
```
    torch.div(self.indices_buf, vocab_size, out=self.beams_buf, rounding_mode='trunc')
```

This is required to ensure that the output of `torch.div` is a tensor of integers.



*Some relevant arguments*

```
--train_and_test : Performs evaluation during training.
--eval_frequency : How often to evaluate (in episodes).
--emb_type : The encoder (embedding) type. {sbert, hash, ...}.
--seed : The random seed (int).

```

## Examples
To run a MiniLM baseline agent (see [this](#available-language-model-encoders) for the list of available models):

```bash
python language_aware_agent.py --game_dir ./games/iqa --difficulty_level easy --game_name *.ulx --batch_size 1 --no_train_episodes 100 --train_and_test --lm minilm
```

To **resume training** an agent:
```bash
python language_aware_agent.py --game_dir ./games/iqa --difficulty_level easy 
--game_name *.ulx --batch_size 1 
--no_train_episodes 100 --train_and_test --lm minilm 
--pretrained_model <PathToModelWeights>
```

To train agent on *paraphrased* observations:

```bash
python language_aware_agent.py --game_dir ./games/iqa --difficulty_level easy 
--game_name *.ulx --batch_size 1 --no_train_episodes 100 
--train_and_test --lm minilm --perturbation paraphrasing
```

To **test** an agent model on paraphrased observations:

```bash
python perturbation_tests.py <input_model_path>
--game_dir ./games/iqa --difficulty_level <easy/medium/hard> --game_name *.ulx
```


## Scripts

The scripts found in `scripts/run_lm_experiment.sh` contain the code to submit jobs.

## Available Language Model Encoders

Set via parameters `--emb_type` or `--lm` (alias).

|Model| Parameter|
|---|---|
|MiniLM|`minilm`
|RoBERTa|`roberta`
|Albert|`albert`
|MPNet| `mpnet`
|XLNet|`xlnet`
|BERT| `bert`
|Hashcode ("blindfolded", no semantics)| `hash`
|Simple (GloVe)| `simple`
|Abstract Meaning Representation (AMR) | `amr`

## Scorers 

Set via parameter `--scorer_type`.

The default scorer is `lm_encoder`, which uses the language model to encode the observation, which is then fed to an actor-critic network (GRU).

The `lm-only` scorer uses the cosine similarity between the observation encoding as the state-action value function.

The `mc` scorer uses the multiple choice output of the state-action pairs as value function. Works with most transformer language models.

The `nsp` scorer uses the next sentence prediction output of state-action pairs as value function (only works with `bert` lm),

## Paraphrasing
When paraphrasing, the agent encodes the original observation and also paraphrased/perturbed versions of it.
The result is a data-augmented training set which adds robustness to the state representation.
Paraphrased observation are expected to provide similar representation as the original ones.

### Testing models on paraphrased observations

Use script `perturbation_tests.py` passing the pretrained weights of the trained agent to `input_model`.
This test will run paraphrasing on the test set and evaluate the agent as it usual.

### Training models on paraphrased observations

To train an agent using paraphrased observations, call the `language_aware_agent.py` script and use
the argument `--perturbation paraphrasing`.
Note that a pretrained model can be used to initialize the agent's weights via the `--pretrained_model` argument.

### Mask Prediction and Attention
Use attention to predict important words in observations.
Use the mask prediction to learn words that could be replaced, performing more data augmentation?
Data augmentation through lexicon replacement in addition to paraphrasing?


### NLTK requirements

Some packages are required from NLTK:

```
import nltk
nltk.download('wordnet')
nltk.download('omw-1.4')
```

---

# Original readme

To run simple_agent:


Using a virtual environment like Conda or Virtualenv is strongly recommended to avoid Python packages from different
projects to interfere with each other.

TextWorld requires Python 3 and only supports Linux and macOS systems at the moment.

To create a new conda env with python 3, run

conda create -n <env_name> python=3.6

To start environment run

conda activate <env_name>

Download the folder 'games' in the same directory as the python file.

<code>
python -u train_agent.py --runid $runId --game_dir ./games/iqa --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size 1 --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0  --agent_type simple --difficulty_level easy --training_size 0
</code>

**Requirements**


To install pytorch:

conda install pytorch torchvision -c pytorch

To install code dependencies:

pip install -r requirements.txt


TextWorld requires some system libraries for its native components.


On a Debian/Ubuntu-based system, these can be installed with

sudo apt update && sudo apt install build-essential libffi-dev python3-dev curl git


And on macOS, with

brew install libffi curl git



**To install Textworld**



The easiest way to install TextWorld is via pip:

pip install textworld

Alternatively, after cloning the Textworld repo (https://github.com/microsoft/TextWorld),
go inside the root folder of the project (i.e. alongside setup.py) and run

pip install .

**Optional**


In order to use the take_screenshot or visualize functions in textworld.render, you'll need to install either
the Chrome or Firefox webdriver (depending on which browser you have installed). If you have Chrome already
installed you can use the following command to install chromedriver

pip install chromedriver_installer
