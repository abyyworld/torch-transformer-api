# torch-transformer-api

A small learning project: a transformer (the kind of network behind language models) written by hand in PyTorch, trained on a made-up task and served as a web API.

[![Animated line chart. Accuracy on the lists the model trained on climbs to 98.6%. Accuracy on lists it never saw stops near 66%, not far above the 50% you get by guessing.](media/homework.webp)](media/homework.mp4)

It got 98.6% on the homework and 66% on the exam: it mostly memorised. ([video with sound](media/homework.mp4))

[![CI](https://github.com/abyyworld/torch-transformer-api/actions/workflows/ci.yml/badge.svg)](https://github.com/abyyworld/torch-transformer-api/actions/workflows/ci.yml)

## The result

* Accuracy: about 66% on lists it has never seen, where guessing gets 50%. On the lists it trained on it reaches 98.6%, so it mostly memorises. That is one run with the default settings, stopped after 32 of 40 epochs ([log](docs/training-run.txt)). The best score on new lists was 71%, early on.

## What is in it

* Attention, feed-forward and residual blocks written out so you can read them. It does not use `nn.TransformerEncoder` or HuggingFace.
* The default model has about 602,000 parameters.
* A web API with checks on bad input, and 35 tests.
* Saved models carry their own settings, so the server rebuilds the matching model.

The task: given a list of numbers, say whether the first is bigger than the last.

## Run it

Tested from a fresh clone on macOS, CPU only:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest                                      # 35 tests
python train.py --epochs 2 --n-train 512    # quick try, the model will be poor
uvicorn app.api:app --port 8000
```

On Linux, install the CPU build of PyTorch first, or you may get the much larger GPU one:
`pip install torch --index-url https://download.pytorch.org/whl/cpu`

Then, in a second terminal:

```bash
curl -X POST localhost:8000/predict \
  -H 'content-type: application/json' \
  -d '{"input_ids": [1, 5, 7, 9, 11]}'
```

The `1` at the start is a marker for "beginning of list". `0` means padding, and real values start at `2`.

Interactive API pages are at `localhost:8000/docs`.

| Method | Path | What it does |
| --- | --- | --- |
| GET | `/health` | Is the server up and the model loaded |
| GET | `/model` | Model settings and size |
| POST | `/predict` | Classify one list |
| POST | `/predict/batch` | Classify up to 256 lists |

For the full default training, run `python train.py` (40 epochs). It can take a while on a laptop.

To rebuild the picture (macOS, needs ffmpeg): `pip install pillow numpy`, then `python scripts/make_homework.py render`.

More detail, including Docker, Windows and training options: [docs/details.md](docs/details.md).

## What is real and what isn't

* The data is made up by the code. This shows the model code works. It is not a benchmark and the model does nothing useful outside this task.
* Not tested: training to the end, the Docker image and the Windows steps.

## Licence

MIT, see [LICENSE](LICENSE).
