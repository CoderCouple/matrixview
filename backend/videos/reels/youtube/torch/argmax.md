# PyTorch: argmax

## Title (pick one; first = recommended)

1. torch.argmax in 60 seconds: the position, not the value #Shorts  (recommended)
2. argmax vs max: what does argmax return? #Shorts
3. argmax with dim=1 visualized #Shorts

## Description

```
How torch.argmax works: along dim=1 each row picks the index of its largest value, so a (2, 4) tensor gives (2,) integer positions. Without a dim it returns one index into the flattened tensor.

Quiz: What does torch.argmax(torch.tensor([10., 50., 30.])) return?
A) tensor(50.)  B) tensor(1)  C) tensor(2)
(answer in the video)

Gotcha: No dim? Index into the flat tensor. x.argmax() → 6: an index into the flat tensor; x.argmax(dim=1) → [1, 2]: one per row.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/reduction/argmax?tab=animate

torch.argmax(x, dim=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.argmax, argmax, max vs argmax, predicted class, reduction, tensor shapes, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What does torch.argmax(torch.tensor([10., 50., 30.])) return? A) tensor(50.)  B) tensor(1)  C) tensor(2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/argmax.jpg
- Video: frontend/public/reels/torch/argmax.mp4
