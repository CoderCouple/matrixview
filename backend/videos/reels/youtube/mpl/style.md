# Matplotlib: style

## Title (pick one; first = recommended)

1. matplotlib style sheets in 60 seconds: same data, new look #Shorts  (recommended)
2. What does plt.style.context change? matplotlib visualized #Shorts
3. Why plt.style.use('seaborn') raises OSError #Shorts

## Description

```
How matplotlib style sheets work: a style is a named bundle of rcParams defaults, so plt.style.context('ggplot') swaps the background, grid and colour cycle while the data and the marks stay the same. Two lines of eight values are 16 vertices in every style. The old 'seaborn' names are gone; use 'seaborn-v0_8'.

Quiz: with plt.style.context('ggplot'): the same two lines as before. What changes?
A) colours, background, grid  B) the data values  C) the number of marks  D) the figure size
(answer in the video)

Gotcha: 'seaborn' is now 'seaborn-v0_8'. plt.style.use('seaborn') → OSError; plt.style.use('seaborn-v0_8') → the renamed style.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/colour/style?tab=animate

with plt.style.context('ggplot'):
    fig, ax = plt.subplots()
    ax.plot(y, marker='o')
    ax.plot(y[::-1], marker='s')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib style, plt.style.context, ggplot style, rcParams, seaborn-v0_8, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: with plt.style.context('ggplot'): the same two lines as before. What changes? A) colours, background, grid  B) the data values  C) the number of marks  D) the figure size Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/style.jpg
- Video: frontend/public/reels/mpl/style.mp4
