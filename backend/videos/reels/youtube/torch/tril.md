# PyTorch: tril

## Title (pick one; first = recommended)

1. torch.tril in 60 seconds: keep the lower triangle #Shorts  (recommended)
2. torch.tril diagonal=-1 visualized: where does the line go? #Shorts
3. The causal mask trick: torch.tril explained #Shorts

## Description

```
How torch.tril works: it keeps every cell with column minus row at most diagonal and sets the rest to 0. The shape never changes, so a (4, 4) input gives a (4, 4) output. A positive diagonal keeps more cells, a negative one keeps fewer, and diagonal=-1 removes the main diagonal too.

Quiz: What happens to the main diagonal in torch.tril(x, diagonal=-1)?
A) It is kept  B) It becomes 0  C) Only it survives
(answer in the video)

Gotcha: Plus keeps more, minus keeps less. torch.tril(ones, diagonal=1) → 13 of 16 cells kept; torch.tril(ones, diagonal=-1) → 6 of 16 cells kept.

Try it yourself: https://matrixview-puce.vercel.app/pytorch/creation/tril?tab=animate

torch.tril(x, diagonal=-1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #PyTorch #MachineLearning #DeepLearning #Python
```

## Tags

```
torch.tril, tril, lower triangular, causal mask, attention mask, triu, tensor shapes, pytorch, PyTorch, Python, machine learning, MatrixView, visualization, PyTorch tutorial
```

## Pinned comment

```
Quiz time: What happens to the main diagonal in torch.tril(x, diagonal=-1)? A) It is kept  B) It becomes 0  C) Only it survives Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/torch/tril.jpg
- Video: frontend/public/reels/torch/tril.mp4
