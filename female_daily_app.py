import streamlit as st  
import pandas as pd
import plotly.express as px

# Konfigurasi halaman Streamlit
st.set_page_config(
    page_title="Female Daily Data Analysis",
    page_icon="img/download.png",
    layout="wide" # Menggunakan tampilan lebar
)

# ── Custom CSS ───────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2rem; font-weight: 800; color: #D63384;
        text-align: center; margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1rem; color: #6c757d;
        text-align: center; margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #fff0f5, #f8f0ff);
        border-radius: 12px; padding: 1rem 1.2rem;
        border-left: 4px solid #D63384;
        box-shadow: 0 2px 8px rgba(0,0,0,0.07);
    }
    .metric-value { font-size: 1.8rem; font-weight: 700; color: #D63384; }
    .metric-label { font-size: 0.82rem; color: #6c757d; margin-top: 0.1rem; }
    .section-title {
        font-size: 1.15rem; font-weight: 700; color: #333;
        border-bottom: 2px solid #D63384; padding-bottom: 0.4rem;
        margin: 1.5rem 0 1rem 0;
    }
    div[data-testid="stSidebar"] { background: #fff0f7; }
</style>
""", unsafe_allow_html=True)


# ── Load & Cache Data ────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("data/female_daily_reviews_final.csv", low_memory=False)

    df['recommend_label'] = df['recommend'].map({
        1: 'Merekomendasikan',
        0: 'Tidak Merekomendasikan'
    })

    df['review_date'] = pd.to_datetime(
        df['review_date'],
        errors='coerce'
    )

    return df
df = load_data()

COLORS = {'Skincare': '#FF8FAB', 'Make Up': '#C77DFF', 'Body': '#80B3FF'}
AGE_ORDER = ['18 and Under','19 - 24','25 - 29','30 - 34','35 - 39','40 - 44','45 and Above']

# ── Sidebar Filter ───────────────────────────────────────────
st.sidebar.markdown("## Filter Data")
st.sidebar.markdown("---")

selected_cats = st.sidebar.multiselect(
    "Kategori Produk",
    options=['Skincare', 'Make Up', 'Body'],
    default=['Skincare', 'Make Up', 'Body']
)

selected_skin = st.sidebar.multiselect(
    "Jenis Kulit",
    options=sorted(df['skin_type_clean'].unique()),
    default=sorted(df['skin_type_clean'].unique())
)

selected_age = st.sidebar.multiselect(
    "Kelompok Usia",
    options=[a for a in AGE_ORDER if a in df['age'].values],
    default=[a for a in AGE_ORDER if a in df['age'].values]
)

selected_rating = st.sidebar.slider(
    "Rating Reviewer", min_value=1, max_value=5, value=(1, 5)
)

# Apply filter
mask = (
    df['main_category'].isin(selected_cats) &
    df['skin_type_clean'].isin(selected_skin) &
    df['age'].isin(selected_age) &
    df['reviewer_rating'].between(selected_rating[0], selected_rating[1])
)
dff = df[mask].copy()

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Data ditampilkan:** `{len(dff):,}` ulasan")
st.sidebar.markdown(f"**Total data:** `{len(df):,}` ulasan")


# Page Utama 

# ── Header ───────────────────────────────────────────────────
st.markdown('<div class="main-header">Dashboard Ulasan Female Daily</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Implementasi Web Scraping & Analisis Ulasan Produk Kecantikan Pada Situs Female Daily | CRISP-DM</div>', unsafe_allow_html=True)

# ── KPI Cards ────────────────────────────────────────────────
c1, c2, c3, c4, c5 = st.columns(5)

avg_rating  = dff['reviewer_rating'].mean()
pct_rec     = dff['recommend'].mean() * 100
total_brand = dff['brand'].nunique()
total_prod  = dff['product_name'].nunique()
top_brand   = dff['brand'].value_counts().index[0] if len(dff) > 0 else "-"

metrics = [
    ("Total Ulasan",    f"{len(dff):,}",       "ulasan dianalisis"),
    ("Rata-rata Rating", f"{avg_rating:.2f}",    "dari skala 5.00"),
    ("Tingkat Rekomendasi", f"{pct_rec:.1f}%",  "reviewer merekomendasikan"),
    ("Jumlah Brand",    f"{total_brand:,}",     "merek unik"),
    ("Jumlah Produk",   f"{total_prod:,}",      "produk unik"),
]

for col, (label, value, sub) in zip([c1, c2, c3, c4, c5], metrics):
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-label">{sub}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════
# TAB NAVIGASI
# ════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4, tab5, tab6, tab7= st.tabs([
    "Tentang Dataset",
    "Rating & Rekomendasi",
    "Produk & Brand",
    "Profil Reviewer",
    "Tempat Pembelian",
    "Korelasi & Statistik",
    "Tren Ulasan"
])

# Tab 1: Tentang Dataset -------------------------------------
with tab1:
    st.subheader("Preview Dataset")
    st.write("""Dataset ini berisi ulasan produk kecantikan yang dikumpulkan dari situs **Female Daily** melalui proses *web scraping*. 
             Data mencakup tiga kategori produk, yaitu **Skincare**, **Make Up**, dan **Body**, 
             serta memuat informasi mengenai reviewer, rating, rekomendasi, jenis kulit, saluran pembelian, dan detail produk. 
             Dataset telah melalui tahap *preprocessing* sehingga siap digunakan untuk analisis deskriptif dan visualisasi.""")

    st.write("Berikut adalah preview dari dataset yang digunakan untuk analisis.")

    # Konversi dataframe ke CSV
    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Dataset (.csv)",
        data=csv,
        file_name="female_daily_reviews_final.csv",
        mime="text/csv",
        use_container_width=True
    )
    st.write(df.head(100))

    st.markdown("### 📌 Informasi Kolom Dataset")
    column_info = pd.DataFrame({
        "Kolom": [
            "username",
            "age",
            "recommend",
            "reviewer_rating",
            "product_rating",
            "product_total",
            "review_date",
            "review_text",
            "usage_period",
            "purchase_point",
            "brand",
            "category",
            "product_name",
            "product_link",
            "skin_type_clean",
            "skin_tone",
            "skin_undertone",
            "purchase_channel",
            "main_category"
        ],
        "Deskripsi": [
            "Nama pengguna Female Daily",
            "Kelompok usia reviewer",
            "Status rekomendasi produk",
            "Rating yang diberikan reviewer",
            "Rating rata-rata produk",
            "Jumlah ulasan produk",
            "Tanggal ulasan",
            "Isi ulasan pengguna",
            "Lama penggunaan produk",
            "Tempat pembelian produk",
            "Merek produk",
            "Kategori produk",
            "Nama produk",
            "Tautan produk",
            "Jenis kulit reviewer",
            "Warna kulit (Skin Tone)",
            "Undertone kulit",
            "Saluran metode pembelian",
            "Kategori utama produk"
        ]
    })
    st.dataframe(column_info, use_container_width=True, hide_index=True)

    
# Tab 2: Rating & Rekomendasi --------------------------------
with tab2:
    st.markdown('<div class="section-title">Distribusi Rating dan Status Rekomendasi</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        rc = dff['reviewer_rating'].value_counts().sort_index().reset_index()
        rc.columns = ['Rating', 'Jumlah']
        fig = px.bar(rc, x='Rating', y='Jumlah',
                     color='Rating', color_continuous_scale=['#FF6B6B','#FFB347','#FFE66D','#88D8B0','#4ECDC4'],
                     title='Distribusi Rating Reviewer (Keseluruhan)',
                     text='Jumlah')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_layout(showlegend=False, height=380,
                          xaxis=dict(tickvals=[1,2,3,4,5]),
                          coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        rec = dff['recommend_label'].value_counts().reset_index()
        rec.columns = ['Status', 'Jumlah']
        fig = px.pie(rec, values='Jumlah', names='Status',
                     color_discrete_sequence=['#4ECDC4','#FF6B6B'],
                     title='Proporsi Status Rekomendasi', hole=0.4)
        fig.update_traces(textinfo='percent+label', textfont_size=12)
        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)

    # Rating per kategori
    st.markdown('<div class="section-title">Rating per Kategori Produk</div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)

    for col, cat in zip([col1, col2, col3], ['Skincare', 'Make Up', 'Body']):
        with col:
            if cat in selected_cats:
                dc = dff[dff['main_category']==cat]['reviewer_rating'].value_counts().sort_index().reset_index()
                dc.columns = ['Rating','Jumlah']
                avg = dff[dff['main_category']==cat]['reviewer_rating'].mean()
                n   = len(dff[dff['main_category']==cat])
                fig = px.bar(dc, x='Rating', y='Jumlah',
                             title=f'{cat} (n={n:,} | avg: {avg:.2f}★)',
                             color_discrete_sequence=[COLORS[cat]],
                             text='Jumlah')
                fig.update_traces(texttemplate='%{text:,}', textposition='outside')
                fig.update_layout(height=320, showlegend=False,
                                  xaxis=dict(tickvals=[1,2,3,4,5]))
                st.plotly_chart(fig, use_container_width=True)

    # Rating per kategori (grouped bar)
    st.markdown('<div class="section-title">Perbandingan Rata-rata Rating antar Kategori</div>', unsafe_allow_html=True)
    avg_cat = dff.groupby('main_category')['reviewer_rating'].mean().reset_index()
    avg_cat.columns = ['Kategori','Rata-rata Rating']
    avg_cat = avg_cat[avg_cat['Kategori'].isin(selected_cats)]
    avg_cat['color'] = avg_cat['Kategori'].map(COLORS)
    fig = px.bar(avg_cat, x='Kategori', y='Rata-rata Rating',
                 color='Kategori', color_discrete_map=COLORS,
                 title='Rata-rata Rating per Kategori',
                 text='Rata-rata Rating')
    fig.update_traces(texttemplate='%{text:.2f}', textposition='outside')
    fig.update_layout(height=350, yaxis=dict(range=[3.5,5.2]), showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════════════════
# TAB 3 – PRODUK & BRAND
# ══════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-title">Produk dan Merek Terpopuler</div>', unsafe_allow_html=True)

    top_n = st.slider("Tampilkan Top N", min_value=5, max_value=20, value=10, key='top_n')

    col1, col2 = st.columns(2)

    with col1:
        cat_sel_brand = st.selectbox("Pilih Kategori (Brand)", ['Semua'] + selected_cats, key='cat_brand')
        data_b = dff if cat_sel_brand == 'Semua' else dff[dff['main_category']==cat_sel_brand]
        top_brand_df = data_b.groupby('brand').agg(
            ulasan=('reviewer_rating','count'),
            avg_rating=('reviewer_rating','mean')
        ).sort_values('ulasan', ascending=False).head(top_n).reset_index()

        fig = px.bar(top_brand_df, x='ulasan', y='brand',
                     orientation='h', color='avg_rating',
                     color_continuous_scale='RdPu',
                     title=f'Top {top_n} Brand — {cat_sel_brand}',
                     labels={'ulasan':'Jumlah Ulasan','brand':'Merek','avg_rating':'Avg Rating'},
                     text='ulasan')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_yaxes(autorange='reversed')
        fig.update_layout(height=420, coloraxis_colorbar=dict(title='Avg ★'))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        cat_sel_prod = st.selectbox(
            "Pilih Kategori (Produk)",
            ['Semua'] + selected_cats,
            key='cat_prod'
        )

        data_p = dff if cat_sel_prod == 'Semua' else dff[dff['main_category'] == cat_sel_prod]

        top_prod_df = (
            data_p.groupby("product_name")
            .agg(
                total_review=("product_total", "max"),   # jumlah review asli Female Daily
                avg_rating=("reviewer_rating", "mean")
            )
            .sort_values("total_review", ascending=False)
            .head(top_n)
            .reset_index()
        )

        fig = px.bar(
            top_prod_df,
            x="total_review",
            y="product_name",
            orientation="h",
            color="avg_rating",
            color_continuous_scale="PuRd",
            title=f"Top {top_n} Produk — {cat_sel_prod}",
            labels={
                "total_review": "Total Ulasan",
                "product_name": "Produk",
                "avg_rating": "Avg Rating"
            },
            text="total_review"
        )

        fig.update_traces(
            texttemplate="%{text:,}",
            textposition="outside"
        )

        fig.update_yaxes(autorange="reversed")

        fig.update_layout(
            height=420,
            coloraxis_colorbar=dict(title="Avg ★")
        )

        st.plotly_chart(fig, use_container_width=True)
    # Brand per kategori side by side
    st.markdown('<div class="section-title">Perbandingan Brand Terpopuler antar Kategori</div>', unsafe_allow_html=True)
    cols = st.columns(len(selected_cats))
    for col, cat in zip(cols, selected_cats):
        with col:
            top5 = dff[dff['main_category']==cat].groupby('brand').agg(
                ulasan=('reviewer_rating','count'),
                avg=('reviewer_rating','mean')
            ).sort_values('ulasan',ascending=False).head(5).reset_index()
            fig = px.bar(top5, x='ulasan', y='brand', orientation='h',
                         color_discrete_sequence=[COLORS[cat]],
                         title=f'Top 5 Brand — {cat}', text='ulasan')
            fig.update_traces(texttemplate='%{text:,}', textposition='outside')
            fig.update_yaxes(autorange='reversed')
            fig.update_layout(height=300, showlegend=False,
                              xaxis_title='Ulasan', yaxis_title='')
            st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════════════════
# TAB 4 – PROFIL REVIEWER
# ══════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-title">Profil Demografis Reviewer</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        age_pres = [a for a in AGE_ORDER if a in dff['age'].values]
        age_c = dff['age'].value_counts().reindex(age_pres).dropna().reset_index()
        age_c.columns = ['Usia','Jumlah']
        fig = px.bar(age_c, x='Usia', y='Jumlah',
                     color_discrete_sequence=['#FF8FAB'],
                     title='Distribusi Kelompok Usia Reviewer',
                     text='Jumlah')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_layout(height=380, xaxis_tickangle=-30)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        skin_c = dff['skin_type_clean'].value_counts().reset_index()
        skin_c.columns = ['Jenis Kulit','Jumlah']
        fig = px.pie(skin_c, values='Jumlah', names='Jenis Kulit',
                     color_discrete_sequence=px.colors.qualitative.Set2,
                     title='Distribusi Jenis Kulit Reviewer', hole=0.4)
        fig.update_traces(textinfo='percent+label')
        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)

    # Usia per kategori
    st.markdown('<div class="section-title">Distribusi Usia per Kategori</div>', unsafe_allow_html=True)
    age_cat = dff.groupby(['age','main_category']).size().reset_index(name='Jumlah')
    age_cat = age_cat[age_cat['age'].isin(age_pres)]
    # Pastikan urutan usia
    age_cat['age'] = pd.Categorical(age_cat['age'], categories=age_pres, ordered=True)
    age_cat = age_cat.sort_values('age')

    fig = px.bar(age_cat, x='age', y='Jumlah', color='main_category',
                 barmode='group', color_discrete_map=COLORS,
                 title='Distribusi Usia per Kategori Produk',
                 labels={'age':'Kelompok Usia','Jumlah':'Jumlah Ulasan','main_category':'Kategori'})
    fig.update_layout(height=380, xaxis_tickangle=-30)
    st.plotly_chart(fig, use_container_width=True)

    # Rating per jenis kulit
    st.markdown('<div class="section-title">Rata-rata Rating per Jenis Kulit dan Kategori</div>', unsafe_allow_html=True)
    skin_cat = dff.groupby(['skin_type_clean','main_category'])['reviewer_rating'].mean().reset_index()
    skin_cat.columns = ['Jenis Kulit','Kategori','Rata-rata Rating']
    fig = px.bar(skin_cat, x='Jenis Kulit', y='Rata-rata Rating', color='Kategori',
                 barmode='group', color_discrete_map=COLORS,
                 title='Rata-rata Rating berdasarkan Jenis Kulit',
                 text='Rata-rata Rating')
    fig.update_traces(texttemplate='%{text:.2f}', textposition='outside')
    fig.update_layout(height=380, yaxis=dict(range=[3.5,5.3]))
    st.plotly_chart(fig, use_container_width=True)

    # Skin tone & undertone
    col1, col2 = st.columns(2)
    with col1:
        if 'skin_tone' in dff.columns:
            tone_c = dff['skin_tone'].value_counts().reset_index()
            tone_c.columns = ['Skin Tone','Jumlah']
            fig = px.bar(tone_c, x='Skin Tone', y='Jumlah',
                         color_discrete_sequence=['#C77DFF'],
                         title='Distribusi Skin Tone', text='Jumlah')
            fig.update_traces(texttemplate='%{text:,}', textposition='outside')
            fig.update_layout(height=320)
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        if 'skin_undertone' in dff.columns:
            under_c = dff['skin_undertone'].value_counts().reset_index()
            under_c.columns = ['Undertone','Jumlah']
            fig = px.pie(under_c, values='Jumlah', names='Undertone',
                         color_discrete_sequence=px.colors.qualitative.Pastel,
                         title='Distribusi Skin Undertone', hole=0.35)
            fig.update_traces(textinfo='percent+label')
            fig.update_layout(height=320)
            st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════════════════
# TAB 5 – TEMPAT PEMBELIAN
# ══════════════════════════════════════════════════
with tab5:
    st.markdown('<div class="section-title">Preferensi Tempat Pembelian</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        top_buy = dff['purchase_point'].value_counts().head(12).reset_index()
        top_buy.columns = ['Tempat','Jumlah']
        fig = px.bar(top_buy, x='Jumlah', y='Tempat', orientation='h',
                     color_discrete_sequence=['#80B3FF'],
                     title='Top 12 Tempat Pembelian', text='Jumlah')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_yaxes(autorange='reversed')
        fig.update_layout(height=420)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        ch = dff['purchase_channel'].value_counts().reset_index()
        ch.columns = ['Saluran','Jumlah']
        fig = px.pie(ch, values='Jumlah', names='Saluran',
                     color_discrete_sequence=['#4ECDC4','#FF6B6B','#FFE66D'],
                     title='Saluran Pembelian: Online vs Offline', hole=0.4)
        fig.update_traces(textinfo='percent+label')
        fig.update_layout(height=420)
        st.plotly_chart(fig, use_container_width=True)

    # Tempat beli per kategori
    st.markdown('<div class="section-title">Top 8 Tempat Pembelian per Kategori</div>', unsafe_allow_html=True)
    cols = st.columns(len(selected_cats))
    for col, cat in zip(cols, selected_cats):
        with col:
            top_p = dff[dff['main_category']==cat]['purchase_point'].value_counts().head(8).reset_index()
            top_p.columns = ['Tempat','Jumlah']
            fig = px.bar(top_p, x='Jumlah', y='Tempat', orientation='h',
                         color_discrete_sequence=[COLORS[cat]],
                         title=f'{cat}', text='Jumlah')
            fig.update_traces(texttemplate='%{text:,}', textposition='outside')
            fig.update_yaxes(autorange='reversed')
            fig.update_layout(height=340, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

    # Rating berdasarkan channel
    st.markdown('<div class="section-title">Rata-rata Rating berdasarkan Saluran Pembelian</div>', unsafe_allow_html=True)
    ch_rat = dff.groupby(['purchase_channel','main_category'])['reviewer_rating'].mean().reset_index()
    ch_rat.columns = ['Saluran','Kategori','Rata-rata Rating']
    ch_rat = ch_rat[ch_rat['Kategori'].isin(selected_cats)]
    fig = px.bar(ch_rat, x='Saluran', y='Rata-rata Rating', color='Kategori',
                 barmode='group', color_discrete_map=COLORS,
                 title='Perbandingan Rating per Saluran Pembelian',
                 text='Rata-rata Rating')
    fig.update_traces(texttemplate='%{text:.2f}', textposition='outside')
    fig.update_layout(height=380, yaxis=dict(range=[3.5,5.3]))
    st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════════════════
# TAB 6 – KORELASI & STATISTIK
# ══════════════════════════════════════════════════
with tab6:
    st.markdown('<div class="section-title">Korelasi Variabel Numerik</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 2])

    with col1:
        num = dff[['reviewer_rating','product_rating','product_total']].dropna()
        corr = num.corr().round(3)
        fig = px.imshow(corr, text_auto=True, color_continuous_scale='RdPu',
                        title='Heatmap Korelasi',
                        labels=dict(x='Variabel', y='Variabel', color='Korelasi'),
                        x=['Rating Reviewer','Rating Produk','Total Ulasan'],
                        y=['Rating Reviewer','Rating Produk','Total Ulasan'])
        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">Statistik Deskriptif per Kategori</div>', unsafe_allow_html=True)
        stat = dff.groupby('main_category')['reviewer_rating'].describe().round(2)
        st.dataframe(stat, use_container_width=True)

        st.markdown('<div class="section-title">Distribusi Periode Pemakaian</div>', unsafe_allow_html=True)
        usage_c = dff['usage_period'].value_counts().head(10).reset_index()
        usage_c.columns = ['Periode','Jumlah']
        fig = px.bar(usage_c, x='Jumlah', y='Periode', orientation='h',
                     color_discrete_sequence=['#D63384'], text='Jumlah')
        fig.update_traces(texttemplate='%{text:,}', textposition='outside')
        fig.update_yaxes(autorange='reversed')
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)



with tab7:

    st.markdown('<div class="section-title">Tren Ulasan Produk</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        trend = (
            dff.groupby(dff["review_date"].dt.to_period("Y"))
            .size()
            .reset_index(name="Jumlah")
        )
        trend["review_date"] = trend["review_date"].astype(str)
        fig = px.line(trend, x="review_date", y="Jumlah",
                      markers=True, title="Tren Jumlah Ulasan per Tahun",
                      color_discrete_sequence=['#D63384'])
        fig.update_layout(height=380, xaxis_title="Tahun", yaxis_title="Jumlah Ulasan")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        rating_trend = (
            dff.groupby(dff["review_date"].dt.to_period("Y"))["reviewer_rating"]
            .mean()
            .reset_index()
        )
        rating_trend["review_date"] = rating_trend["review_date"].astype(str)
        fig = px.line(rating_trend, x="review_date", y="reviewer_rating",
                      markers=True, title="Tren Rata-rata Rating per Tahun",
                      color_discrete_sequence=['#C77DFF'])
        fig.update_layout(height=380, xaxis_title="Tahun",
                          yaxis_title="Rata-rata Rating", yaxis=dict(range=[3.0,5.0]))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-title">Tren Ulasan per Kategori</div>', unsafe_allow_html=True)
    trend_cat = (
        dff.groupby([dff["review_date"].dt.to_period("Y"), "main_category"])
        .size()
        .reset_index(name="Jumlah")
    )
    trend_cat["review_date"] = trend_cat["review_date"].astype(str)
    fig = px.line(trend_cat, x="review_date", y="Jumlah",
                  color="main_category", markers=True,
                  color_discrete_map=COLORS,
                  title="Tren Jumlah Ulasan per Tahun berdasarkan Kategori",
                  labels={"review_date":"Tahun","Jumlah":"Jumlah Ulasan","main_category":"Kategori"})
    fig.update_layout(height=420, xaxis_title="Tahun")
    st.plotly_chart(fig, use_container_width=True)

# ── Footer ───────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style='text-align:center; color:#999; font-size:0.82rem; padding:0.5rem'>
    Dashboard Analisis Ulasan Produk Kecantikan Female Daily &nbsp;|&nbsp; 
    Implementasi CRISP-DM &nbsp;|&nbsp; 
    Data: Female Daily Reviews
</div>
""", unsafe_allow_html=True)