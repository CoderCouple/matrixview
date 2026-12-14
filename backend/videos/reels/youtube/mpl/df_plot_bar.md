# Matplotlib: df_plot_bar

## Title (pick one; first = recommended)

1. pandas df.plot.bar in 60 seconds: one row, one bar #Shorts  (recommended)
2. How many tea bars? pandas bar plot visualized #Shorts
3. Why df.plot.bar repeats labels and how to group first #Shorts

## Description

```
How pandas DataFrame.plot.bar works: every row becomes one bar, labelled from the x column and as tall as the y column, so six rows give six bars. Repeated labels are not merged: tea appears three times. Group first, for example df.groupby('product').units.sum().plot.bar(), to get one bar per product.

Quiz: df.plot.bar(x='product', y='units'), products tea, coffee, coffee, tea, tea, cake. How many tea bars?
A) 0  B) 1  C) 3  D) 6
(answer in the video)

Gotcha: Group first for one bar each. df.plot.bar('product', 'units') → one bar per row; df.groupby('product').units.sum() → then .plot.bar(): 3 bars.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/pandas-plotting/df_plot_bar?tab=animate

ax = df.plot.bar(x='product', y='units', rot=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
pandas bar plot, df.plot.bar, pandas groupby, bar chart python, matplotlib, pandas, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: df.plot.bar(x='product', y='units'), products tea, coffee, coffee, tea, tea, cake. How many tea bars? A) 0  B) 1  C) 3  D) 6 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/df_plot_bar.jpg
- Video: frontend/public/reels/mpl/df_plot_bar.mp4
