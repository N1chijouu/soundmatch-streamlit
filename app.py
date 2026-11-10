"""SoundMatch Premium UI. Run from the existing project root."""
from pathlib import Path
from html import escape
import json
import pandas as pd
import streamlit as st
from src.recommend import SoundMatch

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='SoundMatch | Discover', page_icon='🎧', layout='wide', initial_sidebar_state='collapsed')

CSS = '''<style>
:root{--sm-bg:#101113;--sm-panel:#1c1f23;--sm-ink:#f2f3ef;--sm-muted:#a6aca8;--sm-accent:#c9f66b;--sm-border:#34383b}
.stApp{background:var(--sm-bg);color:var(--sm-ink)}
[data-testid="stHeader"]{background:transparent}
[data-testid="stToolbar"]{right:1rem}
.block-container{max-width:1180px;padding-top:3rem;padding-bottom:4rem}
.stMarkdown p{line-height:1.6}
.sm-brand{display:flex;align-items:center;gap:11px;margin-bottom:24px}
.sm-logo{width:40px;height:40px;background:var(--sm-accent);border-radius:12px;color:#121510;display:grid;place-items:center;font-size:25px;font-weight:900;letter-spacing:-3px;padding-right:3px}
.sm-brand b{font-size:25px;letter-spacing:-1.4px;color:var(--sm-ink)}
.sm-brand small{display:block;font-size:10px;letter-spacing:.18em;color:var(--sm-muted);margin-top:-3px}
.sm-brand-right{margin-left:auto;color:var(--sm-muted);font-size:11px;letter-spacing:.12em;text-transform:uppercase}
.sm-hero{position:relative;overflow:hidden;isolation:isolate;border:1px solid #344333;background:radial-gradient(ellipse at 85% 25%,#344733 0%,#1c2923 39%,#171e1b 73%);border-radius:25px;padding:clamp(25px,5vw,58px);min-height:310px;display:flex;align-items:center;margin:14px 0 24px}
.sm-hero-copy{position:relative;z-index:2;max-width:66%}
.sm-eyebrow{font-size:11px;font-weight:750;letter-spacing:.18em;text-transform:uppercase;color:var(--sm-accent);margin:0 0 15px}
.sm-hero h1{font-size:clamp(38px,6vw,76px);letter-spacing:-.062em;line-height:1.01;margin:0 0 15px;color:#f5f7f2;font-weight:750}
.sm-hero p{font-size:15px;color:#b9c1b8;max-width:460px;margin:0 0 20px}
.sm-pill{display:inline-block;padding:7px 11px;margin:0 5px 5px 0;border:1px solid #52664b;background:#263829;border-radius:99px;font-size:11px;color:#d6f4ad}
.sm-record{position:absolute;width:clamp(180px,29vw,325px);aspect-ratio:1;right:3%;top:50%;transform:translateY(-50%) rotate(-18deg);border-radius:50%;background:repeating-radial-gradient(circle at center,#141a18 0px,#141a18 5px,#344137 6px,#141a18 7px,#141a18 11px);box-shadow:0 0 0 1px #4a5945,0 18px 55px #0007;opacity:.94;display:grid;place-items:center;z-index:1}
.sm-record:before{content:"";width:34%;aspect-ratio:1;border-radius:50%;background:radial-gradient(circle,#151c14 0 6%,#c9f66b 7% 41%,#a3d14f 42% 44%,#c9f66b 45%);box-shadow:0 0 0 1px #91a86e}
.sm-record:after{content:"";position:absolute;inset:0;border-radius:50%;background:conic-gradient(from 10deg,transparent 0deg,#ffffff16 35deg,transparent 75deg,transparent 180deg,#ffffff11 215deg,transparent 255deg)}
.sm-section-kicker{color:var(--sm-accent);font-size:11px;letter-spacing:.16em;text-transform:uppercase;font-weight:700;margin:8px 0}
.sm-section-title{font-size:28px;letter-spacing:-.04em;font-weight:740;line-height:1.15;margin:0 0 6px;color:var(--sm-ink)}
.sm-muted{color:var(--sm-muted);font-size:13px;line-height:1.5}
.sm-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:18px 0 26px}
.sm-card{background:#1b1e21;border:1px solid #303437;border-radius:18px;overflow:hidden;min-width:0;transition:border-color .2s,transform .2s}
.sm-card:hover{border-color:#63754e;transform:translateY(-3px)}
.sm-art{height:140px;position:relative;overflow:hidden;display:flex;align-items:flex-end;padding:13px;background:radial-gradient(circle at 82% 25%,var(--a),transparent 57%),linear-gradient(120deg,var(--b),#151719)}
.sm-art:before{content:"";position:absolute;width:148px;height:148px;right:-16px;top:15px;border-radius:50%;background:repeating-radial-gradient(circle,#10131599 0 6px,#ffffff20 7px,#10131599 8px 12px);border:1px solid #ffffff22;transform:rotate(-20deg)}
.sm-art:after{content:"";position:absolute;right:38px;top:69px;width:39px;height:39px;border-radius:50%;background:radial-gradient(circle,#222 0 8%,var(--a) 10%);border:1px solid #ffffff32}
.sm-rank{position:absolute;top:13px;left:13px;font-size:11px;font-weight:700;color:#fff;background:#1119;border:1px solid #ffffff25;border-radius:20px;padding:5px 9px}
.sm-monogram{font-size:43px;font-weight:800;color:#fff;letter-spacing:-.09em;line-height:1;position:relative;z-index:1}
.sm-card-body{padding:17px 17px 18px}
.sm-card-name{font-size:20px;font-weight:730;letter-spacing:-.025em;line-height:1.2;margin:0 0 8px;color:#f4f5f1;overflow-wrap:anywhere}
.sm-chips{display:flex;flex-wrap:wrap;gap:5px;min-height:25px;margin-bottom:12px}
.sm-chip{display:inline-block;border:1px solid #3c4240;color:#d4d9d3;padding:4px 8px;border-radius:99px;font-size:10px;max-width:100%;overflow-wrap:anywhere}
.sm-reason{color:#bdc5bd;font-size:12px;line-height:1.45;margin:10px 0;min-height:35px;overflow-wrap:anywhere}
.sm-score{font-size:11px;color:var(--sm-accent);font-weight:650;margin:4px 0 10px}
.sm-tracks{border-top:1px solid #33383a;margin-top:12px;padding-top:10px;color:#c7cbc5;font-size:12px;line-height:1.65;overflow-wrap:anywhere}
.sm-tracks summary{color:#a6ada6;cursor:pointer;font-size:11px;font-weight:650;letter-spacing:.06em;text-transform:uppercase}
.sm-tracks ul{padding-left:18px;margin:8px 0 0}
.sm-tags{font-size:11px;color:#969e98;line-height:1.4;overflow-wrap:anywhere}
.sm-empty{border:1px dashed #41483f;border-radius:17px;padding:24px;text-align:center;color:#b4bab3;margin:20px 0}
.sm-metric{padding:18px;border:1px solid #34393a;background:#1a1d20;border-radius:16px;height:100%}
.sm-metric small{font-size:11px;color:#a4aca5;letter-spacing:.08em;text-transform:uppercase}
.sm-metric strong{display:block;font-size:30px;color:#c9f66b;letter-spacing:-.05em;margin:4px 0}
.sm-metric span{color:#b4bbb4;font-size:12px}
.sm-footer{font-size:11px;color:#858c86;border-top:1px solid #303436;margin-top:38px;padding-top:16px}
[data-testid="stTabs"] [role="tablist"]{gap:24px;border-bottom:1px solid #303437}
[data-testid="stTabs"] button[role="tab"]{font-weight:650;padding:10px 0;font-size:14px}
.stButton>button[kind="primary"]{background:#c9f66b;color:#152015;font-weight:750;border:1px solid #c9f66b;border-radius:12px;min-height:46px}
.stButton>button[kind="primary"]:hover{background:#dcff98;color:#152015;border-color:#dcff98}
.stButton>button[kind="primary"]:disabled{background:#30362e;color:#959d93;border-color:#3d443b}
/* Artist chips: support old BaseWeb and new Streamlit React Aria widgets. */
.stApp [data-testid="stMultiSelect"] [data-baseweb="tag"],
.stApp [data-testid="stMultiSelect"] [data-tag] {
    background: #C9F66B !important;
    color: #14210F !important;
    border: 1px solid #C9F66B !important;
    border-radius: 8px !important;
}
.stApp [data-testid="stMultiSelect"] [data-baseweb="tag"] *,
.stApp [data-testid="stMultiSelect"] [data-tag] * {
    color: #14210F !important;
    -webkit-text-fill-color: #14210F !important;
    font-weight: 650 !important;
}
.stApp [data-testid="stMultiSelect"] [data-baseweb="tag"] svg,
.stApp [data-testid="stMultiSelect"] [data-baseweb="tag"] svg path {
    color: #14210F !important;
    fill: #14210F !important;
}
.stApp [data-testid="stMultiSelect"] [data-tag] svg {
    color: #14210F !important;
}
.stApp [data-testid="stMultiSelect"] [data-tag] svg path {
    stroke: #14210F !important;
    fill: none !important;
}
.stApp [data-testid="stMultiSelect"] input {
    color: #F2F3EF !important;
}
[data-testid="stMultiSelect"] [data-baseweb="select"]>div {border-radius:12px}
@media(max-width:900px){.sm-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.sm-hero-copy{max-width:73%}.sm-record{right:-4%;opacity:.6}}
@media(max-width:560px){.block-container{padding-top:2rem;padding-left:1rem;padding-right:1rem}.sm-grid{grid-template-columns:1fr}.sm-hero{min-height:290px;padding:24px}.sm-hero-copy{max-width:100%}.sm-record{right:-30%;top:64%;opacity:.25}.sm-brand-right{display:none}.sm-hero h1{font-size:44px}.sm-hero p{font-size:13px}.sm-art{height:128px}[data-testid="stTabs"] [role="tablist"]{gap:15px}}
</style>'''


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


def section(kicker, title, description=''):
    html(f'<div class="sm-section-kicker">{escape(kicker)}</div><div class="sm-section-title">{escape(title)}</div><div class="sm-muted">{escape(description)}</div>')


@st.cache_resource
def load_model():
    return SoundMatch(ROOT)


@st.cache_data
def load_report():
    return json.loads((ROOT / 'reports' / 'training_report.json').read_text(encoding='utf-8'))


def card_markup(item, rank, mode):
    # Decorative, deterministic color palette; not artist photography.
    palettes = [('#bbd975','#53633e'),('#d39a76','#633f36'),('#8ea9d8','#344b6b'),('#d1a0d9','#583c6b'),('#71b9a4','#285b50'),('#dbc77b','#625632')]
    a,b = palettes[int(item['artist_id']) % len(palettes)]
    name = escape(str(item['artist']))
    words = str(item['artist']).split()
    monogram = escape(''.join(w[0].upper() for w in words[:2]) if words else '♫')
    chips = ''.join(f'<span class="sm-chip">{escape(str(g))}</span>' for g in item['genres']) or '<span class="sm-chip">—</span>'
    tags = escape(' · '.join(map(str,item['tags']))) or '—'
    songs = ''.join(f'<li>{escape(str(s))}</li>' for s in item['songs']) or '<li>Tidak tersedia</li>'
    if mode == 'personal':
        if item['strongest']:
            source, sim = item['strongest'][0]
            reason = f'Pola pendengar paling terkait: <b>{escape(str(source))}</b> (similarity {float(sim):.4f}).'
        else:
            reason = 'Skor interaksi nol; ranking menggunakan popularitas training sebagai pemecah seri.'
        score_label = 'Skor CF'
    else:
        overlap = escape(', '.join(map(str,item['overlap'][:5]))) or '—'
        reason = f'Genre yang sama: <b>{overlap}</b>'
        score_label = 'Jaccard'
    return f'''<article class="sm-card">
<div class="sm-art" style="--a:{a};--b:{b}" aria-hidden="true"><span class="sm-rank">{rank:02d}</span><span class="sm-monogram">{monogram}</span></div>
<div class="sm-card-body"><h3 class="sm-card-name">{name}</h3><div class="sm-chips">{chips}</div><div class="sm-tags">{tags}</div>
<div class="sm-reason">{reason}</div><div class="sm-score">{score_label} · {float(item['score']):.4f}</div>
<details class="sm-tracks"><summary>Contoh lagu · {len(item['songs'])}</summary><ul>{songs}</ul></details></div></article>'''


html(CSS)
html('<div class="sm-brand"><div class="sm-logo" aria-hidden="true">≋</div><div><b>soundmatch<span style="color:#c9f66b">.</span></b><small>MUSIC DISCOVERY</small></div><div class="sm-brand-right">Your taste. New discoveries.</div></div>')
try:
    model = load_model()
except (OSError, ValueError, KeyError) as exc:
    st.error(f'Model atau data belum dapat dimuat: {exc}')
    st.info('Letakkan app_premium.py di root project SoundMatch. Pastikan models/stage3, data/processed, dan src/recommend.py tersedia.')
    st.stop()

recommend_tab, evaluation_tab, about_tab = st.tabs(['Discover', 'Model evaluation', 'Tentang project'])

with recommend_tab:
    html(f'''<section class="sm-hero"><div class="sm-hero-copy"><div class="sm-eyebrow">Tuned to your taste</div><h1>Find your next<br>favorite artist.</h1><p>Jelajahi musik baru dari artis yang kamu sukai. Dibangun dari jutaan riwayat pendengar nyata.</p><span class="sm-pill">{model.m:,} artists</span><span class="sm-pill">Personalized discovery</span></div><div class="sm-record" aria-hidden="true"></div></section>''')
    section('01 / Your profile','Build your music profile','Pilih 3–5 artis favorit. Lima artis disarankan untuk personalisasi.')
    with st.container(border=True):
        seeds = st.multiselect('Cari artis favorit', options=list(range(model.m)), format_func=lambda i: model.names[i], max_selections=5, placeholder='Ketik nama artis…', key='premium_seeds')
        mode_label = st.radio('Mode rekomendasi', ['For You','Similar Genres'], horizontal=True, key='premium_mode')
        mode = 'personal' if mode_label == 'For You' else 'genre'
        st.caption(f'{len(seeds)}/5 artis dipilih · ' + ('Item-Based CF: pola pendengar nyata.' if mode=='personal' else 'Genre Jaccard: kesamaan genre, baseline.'))
        if st.button('Discover my artists →', type='primary', use_container_width=True, disabled=len(seeds)<3):
            try:
                st.session_state['premium_results'] = (tuple(seeds),mode,model.recommend(seeds,mode))
            except ValueError as exc:
                st.error(str(exc))
    saved = st.session_state.get('premium_results')
    if saved and saved[:2] == (tuple(seeds), mode):
        results = saved[2]
        section('02 / Discovery','Your next discoveries',f'Top {len(results)} artis · {mode_label} · Artis pilihan tidak diulang.')
        html('<div class="sm-grid">'+''.join(card_markup(item,i+1,mode) for i,item in enumerate(results))+'</div>')
        st.caption('Visual kartu adalah ilustrasi abstrak, bukan foto artis. Skor adalah nilai ranking, bukan peluang suka. Contoh lagu dipilih dari metadata asli.')
    else:
        html('<div class="sm-empty"><strong>Ready when you are.</strong><br>Pilih minimal 3 artis dan tekan Discover my artists untuk melihat rekomendasi.</div>')

with evaluation_tab:
    section('03 / Research','The science behind the music','Hasil eksperimen aktual, bukan skor perkiraan.')
    try:
        report = load_report()
        if report.get('smoke') or report.get('catalog_size') != model.m or report.get('winner_by_validation_ndcg_5') != model.config.get('winner'):
            raise ValueError('Laporan tidak cocok dengan model final.')
        n = st.radio('Jumlah artis input', [5,3], horizontal=True, key='premium_eval_n')
        record = report['results'][report['winner_by_validation_ndcg_5']][f'test_{n}']
        cols = st.columns(3)
        for col, label, value, desc in [(cols[0],'NDCG@10',f"{record['ndcg_at_10']:.4f}",'Kualitas urutan'),(cols[1],'Precision@10',f"{record['precision_at_10']:.2%}",'Rekomendasi relevan'),(cols[2],'Hit Rate@10',f"{record['hit_rate_at_10']:.2%}",'Minimal satu hit')]:
            with col:
                html(f'<div class="sm-metric"><small>{label}</small><strong>{value}</strong><span>{desc} · Item CF</span></div>')
        rows=[]
        for name, result in report['results'].items():
            v,t=result[f'validation_{n}'],result[f'test_{n}']
            rows.append({'Model':name,'Validation NDCG@10':v['ndcg_at_10'],'Test NDCG@10':t['ndcg_at_10'],'Precision@10':t['precision_at_10'],'Recall@10':t['recall_at_10'],'Hit Rate@10':t['hit_rate_at_10'],'Coverage@10':t['coverage_at_10']})
        df=pd.DataFrame(rows).sort_values('Test NDCG@10',ascending=False)
        st.markdown('#### Model comparison')
        st.bar_chart(df.set_index('Model')[['Validation NDCG@10','Test NDCG@10']], horizontal=True, color=['#729B61','#C9F66B'])
        st.dataframe(df.style.format({c:'{:.4f}' for c in df.columns if c!='Model'}),hide_index=True,use_container_width=True)
        st.caption(f"Training: {report['train_users']:,} pengguna · Validation: {report['validation_users']:,} · Test: {report['test_users']:,}")
        st.info('Model dipilih dengan NDCG@10 validation (5 artis), bukan hasil test. Evaluasi mengukur pemulihan artis yang pernah didengarkan, bukan prediksi kesukaan masa depan.')
    except (OSError, ValueError, KeyError) as exc:
        st.warning(f'Laporan evaluasi belum dapat ditampilkan: {exc}')

with about_tab:
    section('04 / About','Made for music discovery','SoundMatch · Machine Learning semester project')
    with st.container(border=True):
        st.markdown('#### From listening history to recommendations')
        st.write('Music4All → interaksi user-artis binary → split pengguna 70/15/15 → tiga model dan dua baseline → pemilihan validation → testing.')
        st.markdown('#### Model utama: Item-Based Collaborative Filtering')
        st.write('Menghitung cosine similarity antarartis berdasarkan pendengar training, menyimpan 100 tetangga positif, dan merata-ratakan skor dari artis pilihan. Skor seri dipecahkan dengan popularitas training, lalu urutan katalog.')
        st.markdown('#### Batasan')
        st.write('Riwayat mendengar bukan rating suka/tidak suka. Random holdout mengukur pemulihan artis yang pernah didengarkan. Katalog hanya mencakup artis dengan dukungan training dan metadata lengkap; nama artis bukan identitas yang selalu terverifikasi.')
        st.caption('Sumber: Music4All. Aplikasi lokal; konfirmasi izin dataset sebelum publikasi atau distribusi.')

html('<div class="sm-footer">SOUNDMATCH · Powered by Music4All &amp; Item-Based Collaborative Filtering · Academic project</div>')
