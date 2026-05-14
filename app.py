import streamlit as st
import joblib
import numpy as np
import pandas as pd
import os, sys, json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import random
from datetime import datetime
import subprocess
from styles import C, CSS

# ══════════════════════════════════════════════════════════
#  PAGE CONFIG
# ══════════════════════════════════════════════════════════
st.set_page_config(page_title="Attrition Intelligence", page_icon="◇", layout="wide", initial_sidebar_state="expanded")
st.markdown(CSS, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
#  AUTO-TRAINING
# ══════════════════════════════════════════════════════════
def check_and_retrain():
    ds = 'employee_attrition_dataset.csv'
    mdl = 'attrition_nn_model.pkl'
    need = False
    if os.path.exists(ds):
        if not os.path.exists(mdl):
            need = True
        elif os.path.getmtime(ds) > (os.path.getmtime(mdl) + 2):
            need = True
    if need:
        st.warning("Nuevos datos detectados — reentrenando modelos.")
        with st.spinner("Actualizando modelos..."):
            try:
                subprocess.run([sys.executable, "train_attrition_nn.py"], check=True)
                subprocess.run([sys.executable, "train_attrition_logistic.py"], check=True)
                st.success("Modelos actualizados.")
                st.cache_resource.clear()
                return True
            except Exception as e:
                st.error(f"Error: {e}")
    return False

if check_and_retrain():
    st.rerun()

# ══════════════════════════════════════════════════════════
#  ASSETS
# ══════════════════════════════════════════════════════════
def get_fp():
    files = ['attrition_logistic_model.pkl','attrition_nn_model.pkl','attrition_logistic_metrics.json','attrition_nn_metrics.json']
    fp = []
    for f in files:
        if os.path.exists(f):
            s = os.stat(f)
            fp.append((f, s.st_mtime, s.st_size))
    return tuple(fp)

@st.cache_resource(show_spinner="Cargando modelos...")
def load_assets(fp):
    lm = joblib.load('attrition_logistic_model.pkl')
    nm = joblib.load('attrition_nn_model.pkl')
    sc = joblib.load('attrition_scaler.pkl')
    with open('attrition_logistic_metrics.json') as f: ml = json.load(f)
    with open('attrition_nn_metrics.json') as f: mn = json.load(f)
    return lm, nm, sc, ml, mn, datetime.now().strftime("%H:%M")

l_model, n_model, scaler, m_log, m_nn, load_time = load_assets(get_fp())

LABEL_MAP = {0: 'Se Queda', 1: 'Se Va'}
REVERSE_MAP = {'Se Queda': 0, 'Se Va': 1}
FEATURE_COLS = [
    'age','monthly_income','years_at_company','distance_from_home',
    'job_satisfaction','environment_satisfaction','work_life_balance',
    'overtime_hours','num_companies_worked','years_since_last_promotion'
]
LEVEL_COLORS = {
    'Se Queda': (C['stay'], C['stay_lt']),
    'Se Va':    (C['leave'], C['leave_lt']),
}
LABEL_COLORS_BAR = {'Se Queda': C['stay'], 'Se Va': C['leave']}

# ══════════════════════════════════════════════════════════
#  CONFUSION MATRIX
# ══════════════════════════════════════════════════════════
def plot_matrix(cm, labels, title=""):
    from matplotlib.colors import LinearSegmentedColormap
    n = len(labels)
    fig, ax = plt.subplots(figsize=(3.5, 3))
    fig.patch.set_facecolor('none')
    ax.set_facecolor('none')
    cmap = LinearSegmentedColormap.from_list('g', ['#0a0e1a', '#00d4aa'], N=256)
    cm_arr = np.array(cm, dtype=float)
    cm_norm = cm_arr / (cm_arr.max() + 1e-9)
    for i in range(n):
        for j in range(n):
            intensity = cm_norm[i, j]
            rect = mpatches.FancyBboxPatch((j-.45, i-.45), .9, .9, boxstyle="round,pad=0.05",
                linewidth=0, facecolor=cmap(intensity), zorder=1)
            ax.add_patch(rect)
            ax.text(j, i, str(int(cm_arr[i,j])), ha='center', va='center',
                color='white' if intensity > .5 else '#e8eaf0', fontsize=11,
                fontweight='600', fontfamily='monospace', zorder=2)
    ax.set_xlim(-.5, n-.5); ax.set_ylim(n-.5, -.5)
    ax.set_xticks(range(n)); ax.set_xticklabels(labels, fontsize=8, color='#8b90a8')
    ax.set_yticks(range(n)); ax.set_yticklabels(labels, fontsize=8, color='#8b90a8')
    ax.set_xlabel("Predicción", fontsize=7, color='#5a5f78', labelpad=8)
    ax.set_ylabel("Real", fontsize=7, color='#5a5f78', labelpad=8)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0)
    if title:
        ax.set_title(title, fontsize=8.5, color='#e8eaf0', fontweight='600', pad=12, loc='left')
    fig.tight_layout(pad=0.8)
    return fig

# ══════════════════════════════════════════════════════════
#  LOGICA DE MODELO ACTIVO
# ══════════════════════════════════════════════════════════
model_choice = st.session_state.get('model_choice', 'Red Neuronal')
act_mod = l_model if model_choice == "Regresión Logística" else n_model
act_met = m_log if model_choice == "Regresión Logística" else m_nn
# ══════════════════════════════════════════════════════════
#  HEADER
# ══════════════════════════════════════════════════════════
st.markdown(f"""
<p class="brand">Plataforma de Análisis de Rotación</p>
<h1 class="page-title">Monitor de Retención de Talento</h1>
<p class="page-sub">Predicción de riesgo de rotación de empleados mediante modelos de aprendizaje automático</p>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
#  SESSION STATE
# ══════════════════════════════════════════════════════════
for key in FEATURE_COLS:
    if key not in st.session_state:
        st.session_state[key] = 0.0

def randomize_data():
    st.session_state.age = round(random.uniform(20, 60), 0)
    st.session_state.monthly_income = round(random.uniform(1500, 20000), 0)
    st.session_state.years_at_company = round(random.uniform(0, 25), 1)
    st.session_state.distance_from_home = round(random.uniform(1, 50), 1)
    st.session_state.job_satisfaction = round(random.uniform(1, 4), 0)
    st.session_state.environment_satisfaction = round(random.uniform(1, 4), 0)
    st.session_state.work_life_balance = round(random.uniform(1, 4), 0)
    st.session_state.overtime_hours = round(random.uniform(0, 25), 1)
    st.session_state.num_companies_worked = round(random.uniform(0, 9), 0)
    st.session_state.years_since_last_promotion = round(random.uniform(0, 12), 1)

# ══════════════════════════════════════════════════════════
#  TABS
# ══════════════════════════════════════════════════════════
tab1, tab2 = st.tabs(["Análisis Individual", "Procesamiento por Lotes"])

with tab1:
    col_form, col_gap, col_result = st.columns([2, 0.12, 1.4])

    with col_form:
        st.markdown("<p class='section-label'>Datos del empleado</p>", unsafe_allow_html=True)
        if st.button("Escenario aleatorio", type="secondary"):
            randomize_data()

        c1, c2 = st.columns(2)
        with c1:
            v_age = st.number_input("Edad", 18.0, 65.0, key='age')
            v_inc = st.number_input("Ingreso mensual (USD)", 500.0, 50000.0, key='monthly_income')
            v_yac = st.number_input("Años en la empresa", 0.0, 40.0, key='years_at_company')
            v_dist = st.number_input("Distancia al trabajo (km)", 0.0, 100.0, key='distance_from_home')
            v_js = st.number_input("Satisfacción laboral (1–4)", 1.0, 4.0, key='job_satisfaction')
        with c2:
            v_es = st.number_input("Satisfacción ambiente (1–4)", 1.0, 4.0, key='environment_satisfaction')
            v_wlb = st.number_input("Balance vida/trabajo (1–4)", 1.0, 4.0, key='work_life_balance')
            v_ot = st.number_input("Horas extra / semana", 0.0, 40.0, key='overtime_hours')
            v_nc = st.number_input("Empresas anteriores", 0.0, 15.0, key='num_companies_worked')
            v_yp = st.number_input("Años sin ascenso", 0.0, 20.0, key='years_since_last_promotion')

        btn_run = st.button("Ejecutar diagnóstico", type="primary", use_container_width=True)

    with col_result:
        st.markdown("<p class='section-label'>Resultado de inferencia</p>", unsafe_allow_html=True)

        if btn_run:
            vals = [v_age, v_inc, v_yac, v_dist, v_js, v_es, v_wlb, v_ot, v_nc, v_yp]
            df_inf = pd.DataFrame([vals], columns=FEATURE_COLS)
            inf_s = scaler.transform(df_inf)
            pred = act_mod.predict(inf_s)[0]
            prob = act_mod.predict_proba(inf_s)[0]
            label = LABEL_MAP[pred]
            ink, bg = LEVEL_COLORS[label]
            conf_pct = prob[pred] * 100

            st.toast(f"Diagnóstico completado — {label}")

            st.markdown(f"""
            <div class="result-box" style="background:{bg}; border-color:{ink}22;">
                <p class="result-level" style="color:{ink};">Riesgo de rotación</p>
                <p class="result-label" style="color:{ink};">{label}</p>
                <span class="result-badge" style="background:{ink}18; color:{ink}; border:1px solid {ink}44;">
                    Confianza {conf_pct:.1f}%
                </span>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("<p class='section-label' style='margin-bottom:.75rem;'>Distribución de probabilidad</p>", unsafe_allow_html=True)

            for idx, lbl in LABEL_MAP.items():
                p_val = prob[idx]*100 if idx < len(prob) else 0
                bar_c = LABEL_COLORS_BAR[lbl]
                st.markdown(f"""
                <div class="prob-row">
                    <span class="prob-label">{lbl}</span>
                    <div class="prob-bar-track"><div class="prob-bar-fill" style="width:{p_val:.1f}%; background:{bar_c};"></div></div>
                    <span class="prob-pct">{p_val:.1f}%</span>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("<p class='section-label' style='margin-bottom:.6rem;'>Resumen de inputs</p>", unsafe_allow_html=True)
            labels_display = [
                ("Edad", v_age), ("Ingreso", v_inc), ("Años empresa", v_yac),
                ("Distancia", v_dist), ("Satisf. laboral", v_js),
                ("Satisf. ambiente", v_es), ("Balance V/T", v_wlb),
                ("Horas extra", v_ot), ("Empresas ant.", v_nc), ("Sin ascenso", v_yp),
            ]
            rows_html = "".join([
                f'<div class="stat-inline"><span class="stat-inline-label">{lbl}</span><span class="stat-inline-value">{val:.1f}</span></div>'
                for lbl, val in labels_display
            ])
            st.markdown(f'<div class="glass-card" style="padding:.75rem 1rem;">{rows_html}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="waiting-box">
                <span style="font-size:1.5rem;display:block;margin-bottom:.5rem;">◇</span>
                <p style="font-size:.85rem;font-weight:500;margin:0 0 .25rem 0;">Sin datos</p>
                <p style="font-size:.75rem;margin:0;color:{C['muted']};">Complete el formulario o use un escenario aleatorio</p>
            </div>
            """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────
#  TAB 2 — BATCH
# ─────────────────────────────────────────────────────────
with tab2:
    st.markdown("<p class='section-label'>Carga de datos organizacionales</p>", unsafe_allow_html=True)
    st.info("Sube un archivo .csv con datos de empleados. Se predecirá el riesgo de rotación para cada registro.")
    up_file = st.file_uploader("Archivo .csv", type=['csv'])

    if up_file:
        df_batch = pd.read_csv(up_file)
        col_preview, col_action = st.columns([3, 1])
        with col_preview:
            st.markdown(f"<p style='font-size:.75rem;color:{C['subtext']};margin-bottom:.5rem;'>{len(df_batch):,} registros · {len(df_batch.columns)} columnas</p>", unsafe_allow_html=True)
            st.dataframe(df_batch.head(5), use_container_width=True, height=180)
        with col_action:
            st.markdown("<br>", unsafe_allow_html=True)
            btn_batch = st.button("Procesar lote", type="primary", use_container_width=True)

        if btn_batch:
            X_b = pd.DataFrame()
            for c in FEATURE_COLS:
                found = next((f for f in df_batch.columns if c in f.lower() or f.lower() in c), None)
                X_b[c] = df_batch[found] if found else 0.0
            X_b.fillna(X_b.mean(), inplace=True)
            preds = act_mod.predict(scaler.transform(X_b))
            df_batch['PREDICCIÓN'] = [LABEL_MAP[p] for p in preds]
            st.toast("Procesamiento completado")
            st.markdown("<br>", unsafe_allow_html=True)

            pred_counts = pd.Series([LABEL_MAP[p] for p in preds]).value_counts()
            total = len(preds)
            st.markdown("<p class='section-label'>Distribución del lote</p>", unsafe_allow_html=True)
            dist_cols = st.columns(len(pred_counts))
            for idx, (lbl, cnt) in enumerate(sorted(pred_counts.items(), key=lambda x: list(LABEL_MAP.values()).index(x[0]))):
                ink, bg = LEVEL_COLORS[lbl]
                pct = cnt/total*100
                with dist_cols[idx]:
                    st.markdown(f"""
                    <div class="glass-card" style="border-left:3px solid {ink};padding:1rem;">
                        <p class="kpi-chip-label" style="color:{ink};">{lbl}</p>
                        <p class="kpi-chip-value">{cnt:,}</p>
                        <p style="font-size:.7rem;color:{C['muted']};margin:0;">{pct:.1f}% del total</p>
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("<p class='section-label'>Resultados de clasificación</p>", unsafe_allow_html=True)
            st.dataframe(df_batch[['PREDICCIÓN'] + [c for c in df_batch.columns if c != 'PREDICCIÓN']].head(50), use_container_width=True)

            l_col = next((c for c in df_batch.columns if 'attrition' in c.lower() and 'predic' not in c.lower()), None)
            if l_col:
                from sklearn.metrics import confusion_matrix as sk_cm, accuracy_score, f1_score
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("<p class='section-label'>Análisis de precisión del lote</p>", unsafe_allow_html=True)
                y_t = df_batch[l_col].map(REVERSE_MAP) if df_batch[l_col].dtype == 'object' else df_batch[l_col]
                valid_idx = y_t.dropna().index
                if len(valid_idx) > 0:
                    y_true_v = y_t.loc[valid_idx].astype(int)
                    y_pred_v = preds[valid_idx]
                    cm_batch = sk_cm(y_true_v, y_pred_v, labels=act_mod.classes_)
                    batch_acc = accuracy_score(y_true_v, y_pred_v)*100
                    batch_f1 = f1_score(y_true_v, y_pred_v, average='binary')*100
                    m1, m2 = st.columns([1.1, 1])
                    with m1:
                        fig_b = plot_matrix(cm_batch, [LABEL_MAP[c] for c in act_mod.classes_], title="Matriz — Lote")
                        st.pyplot(fig_b, use_container_width=True)
                        plt.close(fig_b)
                    with m2:
                        st.markdown("<p class='section-label' style='margin-top:.5rem;'>Métricas del lote</p>", unsafe_allow_html=True)
                        st.markdown(f"""
                        <div class="kpi-grid" style="margin-top:.5rem;">
                            <div class="kpi-chip"><p class="kpi-chip-label">Accuracy</p><p class="kpi-chip-value">{batch_acc:.1f}<span style="font-size:.75rem;color:#5a5f78">%</span></p></div>
                            <div class="kpi-chip"><p class="kpi-chip-label">F1 Score</p><p class="kpi-chip-value">{batch_f1:.1f}<span style="font-size:.75rem;color:#5a5f78">%</span></p></div>
                            <div class="kpi-chip"><p class="kpi-chip-label">Muestras</p><p class="kpi-chip-value">{len(valid_idx):,}</p></div>
                            <div class="kpi-chip"><p class="kpi-chip-label">Clases</p><p class="kpi-chip-value">{len(act_mod.classes_)}</p></div>
                        </div>
                        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
#  MOTOR DE INFERENCIA (UI INFERIOR)
# ══════════════════════════════════════════════════════════
st.markdown("<br><hr style='border-color: rgba(255,255,255,0.1); margin: 3rem 0;'><br>", unsafe_allow_html=True)
st.markdown("<h3 style='margin-bottom: 1.5rem;'>Motor de Inferencia y Métricas</h3>", unsafe_allow_html=True)

col_inf1, col_inf2, col_inf3 = st.columns([1, 1.5, 1.5])

with col_inf1:
    st.markdown("<p class='section-label'>Configuración</p>", unsafe_allow_html=True)
    st.radio("Seleccionar Modelo", ["Regresión Logística", "Red Neuronal"], key="model_choice")
    badge = "LOG · REG" if model_choice == "Regresión Logística" else "MLP · NEURAL"
    st.markdown(f"""<div class="model-tag" style="margin-top: 1rem;"><span class="model-dot"></span>{badge}</div>""", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("↺  Recargar modelos", use_container_width=True):
        st.cache_resource.clear()
        st.rerun()

with col_inf2:
    st.markdown("<p class='section-label'>Métricas de Rendimiento</p>", unsafe_allow_html=True)
    acc = act_met['accuracy']*100; f1 = act_met['f1_score']*100
    prec = act_met.get('precision',0)*100; rec = act_met.get('recall',0)*100
    st.markdown(f"""
    <div class="kpi-grid">
        <div class="kpi-chip"><p class="kpi-chip-label">Accuracy</p><p class="kpi-chip-value">{acc:.1f}<span style="font-size:.75rem;color:#5a5f78">%</span></p></div>
        <div class="kpi-chip"><p class="kpi-chip-label">F1 Score</p><p class="kpi-chip-value">{f1:.1f}<span style="font-size:.75rem;color:#5a5f78">%</span></p></div>
        <div class="kpi-chip"><p class="kpi-chip-label">Precision</p><p class="kpi-chip-value">{prec:.1f}<span style="font-size:.75rem;color:#5a5f78">%</span></p></div>
        <div class="kpi-chip"><p class="kpi-chip-label">Recall</p><p class="kpi-chip-value">{rec:.1f}<span style="font-size:.75rem;color:#5a5f78">%</span></p></div>
    </div>
    """, unsafe_allow_html=True)

with col_inf3:
    st.markdown("<p class='section-label'>Matriz de Confusión Global</p>", unsafe_allow_html=True)
    classes = [LABEL_MAP[c] for c in act_mod.classes_]
    fig_s = plot_matrix(np.array(act_met['confusion_matrix']), classes, title="Rendimiento en Test")
    st.pyplot(fig_s, use_container_width=False)
    plt.close(fig_s)

