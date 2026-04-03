import streamlit as st
import pickle
import pandas as pd
import requests

st.set_page_config(
    page_title="CineMatch",
    page_icon="🎬",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500&family=Playfair+Display:wght@600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #0a0a10;
}

/* Hide default streamlit elements */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 2rem 2rem 2rem !important; max-width: 1200px; }

/* Hero */
.hero-wrap {
    text-align: center;
    padding: 3.5rem 1rem 2.5rem;
}
.logo-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: #1a1a24;
    border: 0.5px solid #2e2e3e;
    border-radius: 99px;
    padding: 6px 16px;
    margin-bottom: 20px;
    font-size: 13px;
    color: #888;
    letter-spacing: 0.5px;
}
.logo-dot { color: #e50914; font-size: 18px; line-height: 1; }
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 42px;
    font-weight: 600;
    color: #f0f0f0;
    margin: 0 0 10px;
    line-height: 1.15;
    letter-spacing: -0.5px;
}
.hero-sub {
    font-size: 15px;
    color: #666;
    margin: 0;
    font-weight: 300;
}

/* Selectbox override */
div[data-baseweb="select"] > div {
    background: #1a1a24 !important;
    border: 0.5px solid #2e2e3e !important;
    border-radius: 10px !important;
    color: #e0e0e0 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 15px !important;
}
div[data-baseweb="select"] > div:hover {
    border-color: #444 !important;
}

/* Button */
.stButton > button {
    background: #e50914 !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.6rem 1.8rem !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 15px !important;
    font-weight: 500 !important;
    letter-spacing: 0.2px;
    width: 100%;
    transition: background 0.15s ease;
}
.stButton > button:hover {
    background: #c1050f !important;
}

/* Section label */
.section-label {
    font-size: 11px;
    color: #555;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 14px;
    font-weight: 500;
}
.because-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #1a1a24;
    border: 0.5px solid #2e2e3e;
    border-radius: 99px;
    padding: 4px 12px;
    font-size: 13px;
    color: #999;
}
.chip-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #e50914;
    display: inline-block;
}

/* Movie card */
.movie-card {
    background: #14141c;
    border-radius: 12px;
    overflow: hidden;
    border: 0.5px solid #1e1e2c;
    transition: transform 0.2s ease, border-color 0.2s ease;
    position: relative;
}
.movie-card:hover {
    transform: translateY(-4px);
    border-color: #333;
}
.movie-card img {
    width: 100%;
    display: block;
    aspect-ratio: 2/3;
    object-fit: cover;
}
.card-body {
    padding: 10px 12px 12px;
}
.card-title {
    font-size: 13px;
    font-weight: 500;
    color: #ddd;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-bottom: 5px;
}
.card-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11px;
}
.match-score {
    color: #46d369;
    font-weight: 500;
}
.rank-badge {
    position: absolute;
    top: 8px;
    left: 8px;
    background: rgba(0,0,0,0.75);
    color: #e50914;
    font-size: 11px;
    font-weight: 500;
    border-radius: 6px;
    padding: 2px 8px;
    backdrop-filter: blur(4px);
    border: 0.5px solid rgba(229,9,20,0.3);
}
.divider {
    height: 0.5px;
    background: #1e1e2c;
    margin: 1.5rem 0;
}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    movies_dict = pickle.load(open('Movies_dict.pkl', 'rb'))
    similarity = pickle.load(open("similarity.pkl", "rb"))
    movies = pd.DataFrame(movies_dict)
    return movies, similarity


def fetch_poster(movie_id):
    try:
        response = requests.get(
            f'https://api.themoviedb.org/3/movie/{movie_id}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US',
            timeout=5
        )
        data = response.json()
        path = data.get('poster_path')
        if path:
            return f"https://image.tmdb.org/t/p/w500{path}"
    except Exception:
        pass
    return None


def recommend(movie, movies, similarity):
    movie_indices = movies[movies['title'] == movie].index
    if len(movie_indices) == 0:
        return [], []
    movie_index = movie_indices[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    names, posters, scores = [], [], []
    for i in movies_list:
        movie_id = movies.iloc[i[0]]['movie_id']
        names.append(movies.iloc[i[0]]['title'])
        posters.append(fetch_poster(movie_id))
        scores.append(round(i[1] * 100))

    return names, posters, scores


# ── Load data ──────────────────────────────────────────────────────────────────
movies, similarity = load_data()

# ── Hero ───────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-wrap">
    <div class="logo-pill"><span class="logo-dot">▶</span> CineMatch</div>
    <h1 class="hero-title">Find your next favourite film</h1>
    <p class="hero-sub">Pick a movie — we'll surface 5 you'll actually enjoy</p>
</div>
""", unsafe_allow_html=True)

# ── Search controls ────────────────────────────────────────────────────────────
col_sel, col_btn = st.columns([4, 1])
with col_sel:
    selected_movie = st.selectbox(
        label="Movie",
        options=movies['title'].values,
        label_visibility="collapsed"
    )
with col_btn:
    recommend_clicked = st.button("Recommend ▶")

st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

# ── Results ────────────────────────────────────────────────────────────────────
if recommend_clicked:
    with st.spinner("Finding similar films…"):
        names, posters, scores = recommend(selected_movie, movies, similarity)

    if not names:
        st.warning("Movie not found in the database.")
    else:
        # Section header
        left, right = st.columns([1, 1])
        with left:
            st.markdown('<p class="section-label">Recommended for you</p>', unsafe_allow_html=True)
        with right:
            st.markdown(
                f'<div style="text-align:right"><span class="because-chip">'
                f'<span class="chip-dot"></span> Because you picked {selected_movie}</span></div>',
                unsafe_allow_html=True
            )

        cols = st.columns(5, gap="small")
        rank_labels = ["#1 Pick", "#2", "#3", "#4", "#5"]

        for idx, col in enumerate(cols):
            with col:
                poster_url = posters[idx]
                title = names[idx]
                score = scores[idx]

                # Card HTML
                img_tag = (
                    f'<img src="{poster_url}" alt="{title}">'
                    if poster_url
                    else '<div style="aspect-ratio:2/3;background:#1e1e2c;display:flex;align-items:center;'
                         'justify-content:center;color:#333;font-size:24px;">🎬</div>'
                )

                st.markdown(f"""
                <div class="movie-card">
                    <span class="rank-badge">{rank_labels[idx]}</span>
                    {img_tag}
                    <div class="card-body">
                        <div class="card-title" title="{title}">{title}</div>
                        <div class="card-meta">
                            <span class="match-score">{score}% match</span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
else:
    # Browse section — random posters from the dataset
    import random
    st.markdown('<p class="section-label">Browse popular titles</p>', unsafe_allow_html=True)

    sample_movies = movies.sample(n=min(15, len(movies)), random_state=random.randint(0, 9999))

    with st.spinner("Loading posters…"):
        sample_data = []
        for _, row in sample_movies.iterrows():
            poster = fetch_poster(row['movie_id'])
            if poster:
                sample_data.append((row['title'], poster))
            if len(sample_data) == 10:
                break

    if sample_data:
        cols1 = st.columns(5, gap="small")
        for idx, col in enumerate(cols1):
            if idx < len(sample_data):
                title, poster_url = sample_data[idx]
                with col:
                    st.markdown(f"""
                    <div class="movie-card">
                        <img src="{poster_url}" alt="{title}">
                        <div class="card-body">
                            <div class="card-title" title="{title}">{title}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

        st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

        cols2 = st.columns(5, gap="small")
        for idx, col in enumerate(cols2):
            data_idx = idx + 5
            if data_idx < len(sample_data):
                title, poster_url = sample_data[data_idx]
                with col:
                    st.markdown(f"""
                    <div class="movie-card">
                        <img src="{poster_url}" alt="{title}">
                        <div class="card-body">
                            <div class="card-title" title="{title}">{title}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="text-align:center; padding: 2rem 1rem 0.5rem;">
        <p style="font-size: 13px; color: #333;">Pick a movie above and hit <strong style="color:#e50914">Recommend ▶</strong> to get personalised picks</p>
    </div>
    """, unsafe_allow_html=True)

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
    margin-top: 2rem;
    border-top: 0.5px solid #1e1e2c;
">
    <p style="font-size: 13px; color: #333; margin: 0; letter-spacing: 0.3px;">
        Made with <span style="color: #e50914;">♥</span> by <span style="color: #888; font-weight: 500;">Vansh</span>
    </p>
</div>
""", unsafe_allow_html=True)
