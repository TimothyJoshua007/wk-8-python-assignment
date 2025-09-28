import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from io import StringIO

st.title("CORD-19 Data Explorer")
st.write("Simple exploration of COVID-19 research papers")

# Load data
df = pd.read_csv('C:/Users/Tee/Desktop/Coding/python/pip installing/metadata.csv/metadata.csv', low_memory=False)

# Convert publish_time to year
df['year'] = pd.to_datetime(df['publish_time'], errors='coerce').dt.year

# Interactive year range slider
year_range = st.slider("Select year range", 2019, 2022, (2020, 2021))
filtered_df = df[(df['year'] >= year_range[0]) & (df['year'] <= year_range[1])]

# Filter by journal
journals = filtered_df['journal'].dropna().unique()
selected_journal = st.selectbox("Filter by journal", ["All"] + list(journals))
if selected_journal != "All":
    filtered_df = filtered_df[filtered_df['journal'] == selected_journal]

# Search by keyword in title
keyword = st.text_input("Search keyword in title")
if keyword:
    filtered_df = filtered_df[filtered_df['title'].str.contains(keyword, case=False, na=False)]

# Download filtered data
st.subheader("Download Filtered Data")
csv = filtered_df.to_csv(index=False)
st.download_button(
    label="Download as CSV",
    data=csv,
    file_name='filtered_metadata.csv',
    mime='text/csv'
)

# Show data preview
st.subheader("Data Preview")
st.dataframe(filtered_df[['title', 'authors', 'journal', 'year']].head(10))

# Show abstracts for selected papers
st.subheader("Show Abstracts")
selected_titles = st.multiselect(
    "Select paper titles to view abstracts",
    filtered_df['title'].dropna().unique()[:50]  # limit to first 50 for performance
)
for title in selected_titles:
    abstract = filtered_df.loc[filtered_df['title'] == title, 'abstract'].values
    if len(abstract) > 0:
        st.markdown(f"**{title}**")
        st.write(abstract[0])

# Show missing values
st.subheader("Missing Values per Column")
st.write(filtered_df.isnull().sum())

# Publications by year bar chart
st.subheader("Publications by Year")
year_counts = filtered_df['year'].value_counts().sort_index()
fig, ax = plt.subplots()
ax.bar(year_counts.index, year_counts.values, color='skyblue')
ax.set_xlabel('Year')
ax.set_ylabel('Number of Publications')
st.pyplot(fig)

# Publication trends line chart
st.subheader("Publication Trends Over Time")
fig3, ax3 = plt.subplots()
ax3.plot(year_counts.index, year_counts.values, marker='o', color='green')
ax3.set_xlabel('Year')
ax3.set_ylabel('Number of Publications')
ax3.set_title('Publication Trends')
st.pyplot(fig3)

# Top authors
st.subheader("Top Authors")
authors_series = filtered_df['authors'].dropna().str.split(';').explode()
top_authors = authors_series.value_counts().head(10)
st.write(top_authors)

# Pie chart of document types
if 'document_type' in filtered_df.columns:
    st.subheader("Document Type Distribution")
    doc_counts = filtered_df['document_type'].value_counts()
    fig2, ax2 = plt.subplots()
    ax2.pie(doc_counts, labels=doc_counts.index, autopct='%1.1f%%', startangle=90)
    ax2.axis('equal')
    st.pyplot(fig2)

# Most common keywords in titles
st.subheader("Most Common Keywords in Titles")
import re
from collections import Counter

titles = filtered_df['title'].dropna().str.lower()
words = []
for title in titles:
    words += re.findall(r'\b\w+\b', title)
common_words = Counter(words)
stopwords = set(['the', 'and', 'of', 'in', 'to', 'for', 'a', 'on', 'with', 'by', 'an', 'at', 'from', 'as', 'is', 'are', 'that', 'this', 'be', 'or', 'we', 'can', 'using', 'use', 'based', 'analysis', 'study', 'covid', '19', 'sars', 'coronavirus'])
filtered_common = {word: count for word, count in common_words.items() if word not in stopwords}
top_keywords = Counter(filtered_common).most_common(10)
st.write(pd.DataFrame(top_keywords, columns=['Keyword', 'Count']))