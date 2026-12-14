# Matplotlib: alpha

## Title (pick one; first = recommended)

1. matplotlib alpha in 60 seconds: transparency shows density #Shorts  (recommended)
2. Two markers at alpha 0.3 overlap: how opaque? matplotlib visualized #Shorts
3. Why alpha=30 raises ValueError in matplotlib #Shorts

## Description

```
How matplotlib's alpha works: it is the opacity of every marker, from 0 (invisible) to 1 (solid), so overlapping translucent markers look darker where points pile up. Two layers at alpha 0.3 reach 1 minus 0.7 squared, which is 0.51. Alpha is a fraction: alpha=30 raises a ValueError.

Quiz: ax.scatter(x, y, alpha=0.3): two markers overlap. What is the opacity where they stack?
A) 0.3  B) 0.51  C) 0.6  D) 0.09
(answer in the video)

Gotcha: A fraction, not a percent. ax.scatter(x, y, alpha=30) → ValueError: outside 0-1; ax.scatter(x, y, alpha=0.3) → 30% opaque.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/colour/alpha?tab=animate

fig, ax = plt.subplots()
ax.scatter(x, y, s=300, alpha=0.3)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib alpha, transparency, ax.scatter, scatter plot density, matplotlib, data visualization, python plotting, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: ax.scatter(x, y, alpha=0.3): two markers overlap. What is the opacity where they stack? A) 0.3  B) 0.51  C) 0.6  D) 0.09 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/alpha.jpg
- Video: frontend/public/reels/mpl/alpha.mp4
