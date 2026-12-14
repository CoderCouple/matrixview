# Matplotlib: invert_yaxis

## Title (pick one; first = recommended)

1. matplotlib invert_yaxis in 60 seconds: rank bars top down #Shorts  (recommended)
2. Which bar ends up on top after invert_yaxis? #Shorts
3. Why set_ylim undoes invert_yaxis in matplotlib #Shorts

## Description

```
How matplotlib's ax.invert_yaxis works: it flips the y-axis so values grow downward, which puts barh's first bar at the top like a ranked list. The limits keep their range but swap order. Setting limits afterwards in increasing order undoes the flip; pass them largest first to keep it.

Quiz: ax.barh(range(5), [9, 7, 6, 4, 2]), then ax.invert_yaxis(). Which bar is on top?
A) 9  B) 2  C) 6  D) 7
(answer in the video)

Gotcha: Increasing limits undo the flip. ax.set_ylim(-1, 5) → flip undone; ax.set_ylim(5, -1) → stays inverted.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/axes-setup/invert_yaxis?tab=animate

fig, ax = plt.subplots()
ax.barh(range(len(width)), width)
ax.invert_yaxis()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib invert_yaxis, ax.invert_yaxis, barh, horizontal bar chart, matplotlib, data visualization, python plotting, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: ax.barh(range(5), [9, 7, 6, 4, 2]), then ax.invert_yaxis(). Which bar is on top? A) 9  B) 2  C) 6  D) 7 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/invert_yaxis.jpg
- Video: frontend/public/reels/mpl/invert_yaxis.mp4
