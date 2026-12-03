import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import matplotlib.pyplot as plt
import random
from matplotlib_venn import venn2
from wordcloud import WordCloud
from statsmodels.graphics.mosaicplot import mosaic

# Colour scheme for all plotly charts
pio.templates.default = "plotly_white"

# Colours
primary = "#274C77"
secondary = "#6096BA"
accent = "#7B6DCC"
grey = "#A7A9BE"
scottish = "#0065BD"
goodreads = "#8E7DF2"
warning = "#A23B72"
background = "#F6F1FF"

# Load data from csv files and cache it for performance
@st.cache_data
def load_data():
    return {
        "scottishRead": pd.read_csv("scottishRead.csv"),
        "Top50Books": pd.read_csv("Top50Books.csv"),
        "Top50Authors": pd.read_csv("Top50Authors.csv"),
        "bookIntersect": pd.read_csv("bookIntersect.csv"),
        "authorIntersect": pd.read_csv("authorIntersect.csv"),
        "otherAuthorSplit": pd.read_csv("otherAuthorSplit.csv"),
        "ReadThisYearNoAuthorSplit": pd.read_csv("ReadThisYearNoAuthorSplit.csv"),
        "hostSplitFestival": pd.read_csv("hostSplitFestival.csv"),
        "thisYearBooks": pd.read_csv("thisYearBooks.csv"),
        "oldBooks": pd.read_csv("oldBooks.csv"),
        "thisYearNoExplosions": pd.read_csv("thisYearNoExplosions.csv"),
        "newReadBooks": pd.read_csv("newReadBooks.csv"),
        "newThisYearBooks": pd.read_csv("newThisYearBooks.csv")
    }

data = load_data()

scottishRead = data["scottishRead"]
Top50Books = data["Top50Books"]
Top50Authors = data["Top50Authors"]
bookIntersect = data["bookIntersect"]
authorIntersect = data["authorIntersect"]
otherAuthorSplit = data["otherAuthorSplit"]
ReadThisYearNoAuthorSplit = data["ReadThisYearNoAuthorSplit"]
hostSplitFestival = data["hostSplitFestival"]
thisYearBooks = data["thisYearBooks"]
oldBooks = data["oldBooks"]
thisYearNoExplosions = data["thisYearNoExplosions"]
newReadBooks = data["newReadBooks"]
newThisYearBooks = data["newThisYearBooks"]

# Page config
st.set_page_config(
    page_title="From Pages to Patterns",
    layout="wide"
)

# Set up custom font for matplotlib as it works differently to plotly
from matplotlib import font_manager
font_path = "fonts/Kalam-Regular.ttf"
font_manager.fontManager.addfont(font_path)
plt.rcParams["font.family"] = "Kalam"

# Functions to apply a consistent theme to all plotly figures
def apply_plotly_theme(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",

        font=dict(
            family="Kalam",
            color="#2E1A47",
            size=14
        )
    )
    return fig

def apply_matplotlib_theme(fig, ax):
    fig.patch.set_facecolor("none")
    ax.set_facecolor("none")
    return fig

with open("style.css") as f:
    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

# Introduction section
st.title("From Pages to Patterns")
st.markdown("My reading wrapped. An analysis of my reading habits and patterns.")
st.markdown("Over the past year, I've read a total of {} books, by {} authors, across {} genres. This dashboard explores my reading habits and patterns, and how they compare to the wider world of literature.".format(
    len(thisYearNoExplosions),
    thisYearBooks["Authors"].nunique(),
    thisYearBooks["Genre"].nunique()
))

# KPI cards
col1, col2, col3, col4 = st.columns(4)

col1.metric("Books Read", len(thisYearNoExplosions))
col2.metric("Authors Read", thisYearBooks["Authors"].nunique())
col3.metric("Genres Read", thisYearBooks["Genre"].nunique())
col4.metric("Avg Rating", round(thisYearNoExplosions["Star Rating"].mean(), 2))

# Loyalty section
st.header("How Loyal Am I?")

st.markdown("I may read a lot, but how loyal am I to my favourite authors? I have discovered new favourite authors this year and returned to many old favourites!")

# book counts
all_books = (newReadBooks.groupby("Authors").size().reset_index(name="TotalBooks"))
year_books = (newThisYearBooks.groupby("Authors").size().reset_index(name="ThisYearBooks"))

# top authors
top_authors = all_books.merge(year_books,on="Authors",how="left")
top_authors["ThisYearBooks"] = (top_authors["ThisYearBooks"].fillna(0))
top_authors["PreviousBooks"] = (top_authors["TotalBooks"] - top_authors["ThisYearBooks"])
top_authors = (top_authors.sort_values("TotalBooks", ascending=False).head(10))

# lists
all_book_lists = (newReadBooks.groupby("Authors")["Title"].apply(lambda x: "<br>".join(x)).reset_index(name="AllBooks"))
year_book_lists = (newThisYearBooks.groupby("Authors")["Title"].apply(lambda x: "<br>".join(x)).reset_index(name="YearBooks"))

top_authors = top_authors.merge(all_book_lists, on="Authors", how="left")
top_authors = top_authors.merge(year_book_lists, on="Authors", how="left")
top_authors["YearBooks"] = (top_authors["YearBooks"].fillna("No books read this year"))

# previous books function
def previous_books(author):
    all_titles = set(newReadBooks.loc[newReadBooks["Authors"] == author, "Title"])
    year_titles = set(newThisYearBooks.loc[newThisYearBooks["Authors"] == author, "Title"])

    previous_titles = sorted(all_titles - year_titles)

    if len(previous_titles) == 0:
        return "No previous books"

    return "<br>".join(previous_titles)

top_authors["PreviousBookList"] = (top_authors["Authors"].apply(previous_books))

fig = go.Figure()

# Previous books
fig.add_bar(
    y=top_authors["Authors"],
    x=top_authors["PreviousBooks"],
    orientation="h",
    name="Previous Years",
    marker_color="#7B6DCC",
    customdata=top_authors["PreviousBookList"],
    hovertemplate=
    "<b>%{y}</b><br>" +
    "Books Read Previously: %{x}<br><br>" +
    "<b>Titles:</b><br>%{customdata}" +
    "<extra></extra>"
)

# This year's books
fig.add_bar(
    y=top_authors["Authors"],
    x=top_authors["ThisYearBooks"],
    orientation="h",
    name="Read This Year",
    marker_color="#B8B8FF",
    customdata=top_authors["YearBooks"],
    hovertemplate=
    "<b>%{y}</b><br>" +
    "Books Read This Year: %{x}<br><br>" +
    "<b>Titles:</b><br>%{customdata}" +
    "<extra></extra>"
)

fig.update_layout(
    barmode="stack",
    xaxis_title="Number of Books Read",
    yaxis_title="",
    legend_title=""
)

fig = apply_plotly_theme(fig)
st.plotly_chart(fig)

# Patriotism section
st.header("How Patriotic Am I?")

# Scottish & library authors
local_authors = set(hostSplitFestival["AuthorsOrHosts"].dropna())
library_authors = set(otherAuthorSplit["Authors"].dropna())

# Divide into read/unread
local_read = len(local_authors & library_authors)
local_unread = len(local_authors - library_authors)

st.markdown("I have read a total of {} authors out of {} that were involved in this year's Paisley Book Festival; a festival that I regularly attend each year. This highlights my interest in Scottish authors and literature, and my support for local events.".format(
    len(local_authors & library_authors),
    len(local_authors)
))

col1, col2 = st.columns([1, 1])

with col1:
    # How many local authors are in my library
    patriot_df = pd.DataFrame({
        "Category": [
            "Read",
            "Not Read"
        ],
        "Count": [
            local_read,
            local_unread
        ]
    })

    fig = px.bar(
        patriot_df,
        x="Category",
        y="Count",
        color="Category",
        color_discrete_map={
            "Read": scottish,
            "Not Read": grey
        },
    )

    fig = apply_plotly_theme(fig)
    st.plotly_chart(fig)

with col2:
    # Count how many books I've read by Scottish authors this year
    scottish_books = len(scottishRead)
    other_books = (len(thisYearNoExplosions) - scottish_books)

    pie_df = pd.DataFrame({
        "Category": [
            "Scottish Authors",
            "Other Authors"
        ],
        "Books": [
            scottish_books,
            other_books
        ]
    })

    fig = px.pie(pie_df, names="Category", values="Books")
    fig.update_traces(marker=dict(colors=[scottish, grey]))
    fig = apply_plotly_theme(fig)
    st.plotly_chart(fig)

# Nerdiness section
st.header("How Nerdy Am I?")

col1, col2 = st.columns([1, 1])

with col1:
    fiction_count = (thisYearNoExplosions["Fiction"].value_counts().reset_index())
    fiction_count.columns = ["Type", "Books"]

    fig = px.pie(
        fiction_count,
        names="Type",
        values="Books",
        color = "Type",
        color_discrete_map={
            "Fiction": accent,
            "Non-Fiction": secondary
        }
    )

    fig = apply_plotly_theme(fig)
    st.plotly_chart(fig)

with col2:
    nonFictionThisYear = thisYearNoExplosions[thisYearNoExplosions["Fiction"] == "Non-Fiction"]
    list = nonFictionThisYear["Title"].tolist()[:5]

    st.markdown("<br><br><br>", unsafe_allow_html=True)
    st.markdown("I read a total of {} nonfiction books this year. Nonfiction titles include: {}.".format(
        len(nonFictionThisYear),
        ", ".join(list)
    ))
    st.markdown("I appear to almost exclusively read nonfiction books on Scottish History and Computing Science, highlighting my hobbies and interests outside of reading itself. This circles back to the previous section on patroitism where I consider how many Scottish authors I read - I clearly have a strong interest in both areas.")


# Consistency section
st.header("How Consistent Am I?")

col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("<br><br><br><br><br>", unsafe_allow_html=True)
    st.markdown('<div style="text-align: right;">I read a total of {} books in the past year, with an average of {} books per month.</div>'.format(
        len(thisYearNoExplosions),
        round(len(thisYearNoExplosions) / 12, 2)
    ),unsafe_allow_html=True)
    st.markdown('<div style="text-align: right;">The lowest points of the year were in April and November/December, which coincided with exam season and deadlines so is no surprise. The highest point was in January: coinciding with my New Years Resolution to read more books than the year previous (a feat which was achieved).</div>', unsafe_allow_html=True)

with col2:
    months = ["Dec", "Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct", "Nov"]

    # Count how many books I've read each month this year
    def countMonth(MonthsRead):
        # Define range
        months = pd.period_range('2025-12', '2026-11', freq='M')
        counts = {month: 0 for month in months}

        # Loop through books
        for entry in MonthsRead.dropna():
            # Split multiple rereads
            for month_str in entry.split(','):
                month_str = month_str.strip()
                try:
                    month = pd.Period(month_str, freq='M')
                    # Add to count
                    if month in counts:
                        counts[month] += 1
                except Exception:
                    continue
        return [counts[month] for month in months]

    # get book count for this year
    BookCount = countMonth(thisYearNoExplosions["MonthsRead"])

    month_df = pd.DataFrame({"Month": months, "Books": BookCount})

    fig = px.line(month_df, x="Month", y="Books", markers=True)

    fig.update_traces(
        line_color = primary,
        marker_color = primary,
        line_width = 4,
        marker_size = 10
    )

    april = month_df.loc[month_df["Month"] == "Apr", "Books"].iloc[0]

    fig.add_annotation(
        x="Apr",
        y = april,
        text ="⚠ Exam Season: Reading at a critical low",
        font = dict(size=14, color="#8B2635"),

        # arrow properties
        showarrow = True,
        arrowhead = 2,
        arrowsize = 1,
        arrowwidth = 3,
        arrowcolor = "#8B2635",
        ax = 25,
        ay = -220,

        # box the label for visibility
        bgcolor = "#F8F6F1",
        bordercolor = "#8B2635",
        borderwidth = 1
    )

    fig.add_scatter(
        x=["Apr"],
        y=[april],
        mode="markers",
        marker=dict(
            size=15,
            color="#8B2635"
        ),
        showlegend=False
    )

    fig = apply_plotly_theme(fig)
    st.plotly_chart(fig)

# Mainstream section
st.header("How Mainstream Am I?")

st.markdown("I'm not like other girls - booktok doesn't influence me. I read what I want, when I want. But how mainstream am I? Comparing my reading to GoodReads most popular has revealed that I'm not mainstream at all. I read a total of {} books from the GoodReads Top 50, making up only {}% of my total reading, and out of GoodReads Top 50 ranked authors I have only read 10!".format(
    len(bookIntersect),
    round(len(bookIntersect)/len(thisYearNoExplosions)*100, 2)
))

col1, col2 = st.columns([1, 1])

with col1:

    fig, ax = plt.subplots(figsize=(6,6))

    venn = venn2(subsets=(
                    len(thisYearNoExplosions)-len(bookIntersect),
                    len(Top50Books)-len(bookIntersect),
                    len(bookIntersect)),
                set_labels=(
                    "My Books",
                    "Goodreads Top 50"))

    venn.get_patch_by_id('10').set_color(grey)
    venn.get_patch_by_id('01').set_color(goodreads) 
    venn.get_patch_by_id('11').set_color(primary)

    fig = apply_matplotlib_theme(fig, ax)
    st.pyplot(fig)

with col2:

    top50_read = (authorIntersect["Authors"].nunique())
    total50 = (Top50Authors["Authors"].nunique())
    other_authors = (50 - top50_read)

    author_df = pd.DataFrame({
        "Category": [
            "Goodreads Authors",
            "Other Authors"
        ],
        "Count": [
            top50_read,
            other_authors
        ]
    })

    fig = px.bar(
        author_df,
        x="Category",
        y="Count",
        color="Category",
        color_discrete_map={
            "Goodreads Top 50": goodreads,
            "Other Authors": grey
        },
    )

    fig = apply_plotly_theme(fig)
    st.plotly_chart(fig)

# Adventurous section
st.header("How Adventurous Am I?")

st.markdown("While I make a habit of returning to the same authors I am certainly not afraid to read from a variety of genres or try out a new author.")

col1, col2 = st.columns([1, 1])

with col1:
    # Authors read this year
    this_year_authors = set(newThisYearBooks["Authors"])

    # Authors read before this year
    old_authors = set(oldBooks["Authors"])
    new_authors = sorted(this_year_authors - old_authors)

    returning_authors = sorted(this_year_authors & old_authors)
    new_author_books = newThisYearBooks[newThisYearBooks["Authors"].isin(new_authors)]

    # Returning author books
    returning_author_books = newThisYearBooks[newThisYearBooks["Authors"].isin(returning_authors)]

    comparison_df = pd.DataFrame({
        "Category": ["New", "Returning"],
        "Authors": [
            len(new_authors),
            len(returning_authors)
        ],
        "Books": [
            len(new_author_books),
            len(returning_author_books)
        ]
    })

    plot_df = comparison_df.melt(
        id_vars="Category",
        value_vars=["Authors", "Books"],
        var_name="Metric",
        value_name="Count"
    )

    fig = px.bar(
        plot_df,
        x="Category",
        y="Count",
        color="Metric",
        barmode="group",
        color_discrete_map={
            "Authors": accent,
            "Books": primary
        }
    )

    list = new_author_books['Authors'].tolist()[:3]
    st.markdown("This year I have been very brave and branched out to a variety of new authors including {}.".format(
        ", ".join(list)
    ))

    fig = apply_plotly_theme(fig)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("I read more fiction than nonfiction so its no surprise to see how much space genres like Young Adult and Romance take up compared to Technology or Politics.")
    
    genre_freqs = (ReadThisYearNoAuthorSplit["Genre"].value_counts().to_dict())

    def random_color_func(word=None, font_size=None, position=None, orientation=None, font_path=None, random_state=None):
        colours = [primary, secondary, accent, scottish, warning]
        return random.choice(colours)

    wordcloud = WordCloud(
        width=1200,
        height=600,
        background_color=None,
        mode="RGBA",
        font_path="fonts/Kalam-Regular.ttf",
    ).generate_from_frequencies(
        genre_freqs
    )

    wordcloud.recolor(color_func=random_color_func)
    fig, ax = plt.subplots()
    ax.imshow(wordcloud, interpolation="bilinear")
    ax.axis("off")
    fig = apply_matplotlib_theme(fig, ax)

    st.pyplot(fig)