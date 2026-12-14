# Matplotlib: set_yscale

## Title (pick one; first = recommended)

1. matplotlib set_yscale('log') in 60 seconds #Shorts  (recommended)
2. Why a log axis turns x3 steps into a straight line #Shorts
3. Log scale with zero values: where did my point go? #Shorts

## Description

```
How matplotlib's ax.set_yscale('log') works: equal ratios get equal heights, so 1 to 10 climbs as far as 100 to 1000, and values growing by x3 each step form a straight line. The scale changes where points are drawn, not how many. A log axis can't show zero or negative values, and matplotlib doesn't raise: those points silently disappear.

Quiz: y = [1, 3, 10, 30, 100, 300, 1000, 3000], ax.set_yscale('log'). Which step is as tall as 1 → 10?
A) 1 → 3  B) 10 → 50  C) 100 → 300  D) 100 → 1000
(answer in the video)

Gotcha: Zero vanishes on a log axis. ax.plot([0, 1, 10]) → includes a zero; ax.set_yscale('log') → no error, the 0 just disappears.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/axes-setup/set_yscale?tab=animate

fig, ax = plt.subplots()
ax.plot(y, marker='o')
ax.set_yscale('log')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib log scale, ax.set_yscale, log axis python, semilogy, matplotlib, data visualization, python plotting, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: y = [1, 3, 10, 30, 100, 300, 1000, 3000], ax.set_yscale('log'). Which step is as tall as 1 → 10? A) 1 → 3  B) 10 → 50  C) 100 → 300  D) 100 → 1000 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/set_yscale.jpg
- Video: frontend/public/reels/mpl/set_yscale.mp4
