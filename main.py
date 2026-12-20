from collections import Counter
from datetime import datetime
from pathlib import Path
from random import shuffle
import json
import pandas as pd
import plotly.express as px
import re
import streamlit as st

input_dir = Path("processed")
files = {
    "tested": "Official Hunters Discord™ - Dead Man's Hunt - dead-man-tested-ideas [1557376084121616476].json",
    "theorizing": "Official Hunters Discord™ - Dead Man's Hunt - dead-man-theorizing [1560338241696301076].json",
}
source_file = input_dir / files["tested"]

with open(source_file, "r") as file:
    messages = json.load(file)["messages"]

counter = Counter()
for message in messages:
    words = re.sub("[^a-zA-Z ]+", " ", message["content"].lower()).split()
    counter.update(words)

filler_words = ["the", "they", "universal", "there", "think", "followed", "tests", "enough", "thought", "and", "in", "tried", "a", "with", "of", "while", "it", "to", "s", "all", "i", "that", "conditions", "items", "into", "no", "on", "is", "then", "tested", "not", "for", "from", "at", "x", "also", "t", "was", "when", "did", "but", "an", "will", "using", "as", "test", "try", "set", "be", "you", "some", "my", "condition", "them", "just", "or", "up", "so", "every", "were", "both", "what", "which", "if"]
for word in filler_words:
    del counter[word]

with open("counts.csv", "w+") as outf:
    items = []
    for k,v in sorted(counter.items(), key=lambda x: x[1], reverse=True):
        #if v > 1: items.append(f"{k},{v}") # Only include items with more than once instance
        items.append(f"{k},{v}")
    outf.write("\n".join(items))

df = pd.DataFrame(messages, columns=["id", "timestamp", "content", "obf_author"])

total_tests = len(df)
median_tests = df["obf_author"].value_counts().median()
maximum_tests = df["obf_author"].value_counts().max()
unique_testers = df["obf_author"].value_counts().count()
average_tests = total_tests / unique_testers

last_message = datetime.fromisoformat(messages[-1]["timestamp"])
human_readable_fmt = "%B %d, %Y at %H:%M"
formatted_date = last_message.strftime(human_readable_fmt)
st.title(f"DMH Testing as of {formatted_date}")
st.header("This data is exclusively for Riddle 6")
st.markdown('For the purposes of this document, one message is counted as one "test".')
st.markdown(f"Total Tests: {total_tests}")
st.markdown(f"Median Number of Tests: {median_tests}")
st.markdown(f"Average Number of Tests: {average_tests:.1f}")
st.markdown(f"Maximum Tests by a Single Tester: {maximum_tests}")
st.markdown(f"Unique Number of Testers: {unique_testers}")

# Normal Histogram
fig = px.histogram(df, x="timestamp")
fig.update_traces(xbins_size=86400000)
fig.update_traces(marker_line_width=0)
fig.update_layout(
    title=dict(text="Messages Over Time"),
    xaxis=dict(
        title=dict(text="Date")),
    yaxis=dict(
        title=dict(text="Message Count")),
)
st.plotly_chart(fig)

### Show the top N testers
N = 10
top_N = df['obf_author'].value_counts().head(N).index
df["obf_author_top_N"] = df["obf_author"].map(lambda x: x if x in top_N else "Other")

### People with over K tests
K = 10
frequencies = df["obf_author"].value_counts()
more_than_K = frequencies[frequencies > N].index
df["obf_author_more_than_K"] = df["obf_author"].map(lambda x: x if x in more_than_K else "Other")

df.sort_values(by=["timestamp", "obf_author_top_N"])

# Histogram grouped by author (top N testers
fig = px.histogram(df, x="timestamp", color="obf_author_top_N", color_discrete_sequence=px.colors.qualitative.Dark24)
fig.update_traces(xbins_size=86400000)
fig.update_traces(marker_line_width=0)
fig.update_layout(
    title=dict(text=f"Messages Over Time (Grouped by the top {N} testers)"),
    xaxis=dict(
        title=dict(text="Date")),
    yaxis=dict(
        title=dict(text="Message Count")),
)
st.plotly_chart(fig)

df.sort_values(by=["timestamp", "obf_author_more_than_K"])

# Histogram grouped by author (greater than K messages)
fig = px.histogram(df, x="timestamp", color="obf_author_more_than_K", color_discrete_sequence=px.colors.qualitative.Dark24)
fig.update_traces(xbins_size=86400000)
fig.update_traces(marker_line_width=0)
fig.update_layout(
    title=dict(text=f"Messages Over Time (Grouped by individuals with > {K} messages)"),
    xaxis=dict(
        title=dict(text="Date")),
    yaxis=dict(
        title=dict(text="Message Count")),
)
st.plotly_chart(fig)


# Cumulative
fig = px.ecdf(df, x="timestamp")
fig.update_traces(marker_line_width=0)
fig.update_layout(
    title=dict(text="Cumulative Percent of Messages Over Time"),
    xaxis=dict(
        title=dict(text="Date")),
    yaxis=dict(
        title=dict(text='Percent of Total')),
)
#fig.show()
st.plotly_chart(fig)

words_with_under_N_mentions = []
N = 4
for k,v in counter.items():
    if v < N: words_with_under_N_mentions.append((k, v))
shuffle(words_with_under_N_mentions)
st.markdown(f"Note: Many words with few mentions are typos or from discussions going on within the tested ideas channel. However, I have included this section as a fun way to browse through potentially under tested ideas to draw inspiration from.")
st.subheader(f"Some words with under {N} mentions are:")
for (word, mention_count) in words_with_under_N_mentions:
    st.markdown(f"{word}: {mention_count}")