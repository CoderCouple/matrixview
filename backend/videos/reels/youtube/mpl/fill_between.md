# Matplotlib: fill_between

## Title (pick one; first = recommended)

1. matplotlib fill_between in 60 seconds: shade under a curve #Shorts  (recommended)
2. Where does fill_between stop? matplotlib visualized #Shorts
3. Why ax.fill_between(y) raises TypeError #Shorts

## Description

```
How matplotlib's ax.fill_between works: it shades one filled area between the curve y and a second level, which defaults to 0. Six points give one area plus six vertices from the plot on top. x comes first: ax.fill_between(y) alone raises a TypeError.

Quiz: ax.fill_between(x, y) with y = [1, 3, 2, 4, 3, 2]. The shading goes down to…
A) the axes' bottom edge  B) y = 1, the smallest y  C) y = 0  D) the mean of y
(answer in the video)

Gotcha: x first, then y. ax.fill_between(y) → TypeError: y1 missing; ax.fill_between(x, y) → x, then y.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/basic-plots/fill_between?tab=animate

fig, ax = plt.subplots()
ax.fill_between(x, y, alpha=0.4)
ax.plot(x, y, marker='o')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib fill_between, ax.fill_between, area chart python, shading, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: ax.fill_between(x, y) with y = [1, 3, 2, 4, 3, 2]. The shading goes down to… A) the axes' bottom edge  B) y = 1, the smallest y  C) y = 0  D) the mean of y Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/fill_between.jpg
- Video: frontend/public/reels/mpl/fill_between.mp4
