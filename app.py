import pandas as pd
import streamlit as st
import plotly.express as px

# --- 1. LOCALIZATION DICTIONARY ---
locales = {
    "en": {
        "title": "Volunteer Program Test Dashboard",
        "version": "Version 1",
        "lang_header": "Language",
        "filter_header": "Filter Data",
        "select_entity": "Select an Entity to Analyze:",
        "all": "All",
        "kpi_all": "Total KPIs (All Entities & Weeks)",
        "kpi_entity": "Total KPIs: ({})",
        "views": "Total Views",
        "reactions": "Total Reactions",
        "reach": "Total Reach",
        "posts": "Total Posts",
        "perf_all": "Performance Comparison Between Weeks (All Entities)",
        "perf_entity": "Performance for: {}",
        "bar_title": "Views by Week",
        "pie_title": "Task Distribution (Production, Comm, Crisis)",
        "table_btn": "View Cleaned Data Table",
    },
    "ar": {
        "title": "لوحة تجريبية لبرنامج التطوع",
        "version": "الإصدار الأول",
        "lang_header": "اللغة",
        "filter_header": "تصفية البيانات",
        "select_entity": "اختر جهة لتحليلها:",
        "all": "الكل",
        "kpi_all": "مؤشرات الأداء الإجمالية (جميع الجهات والأسابيع)",
        "kpi_entity": "مؤشرات الأداء الإجمالية: ({})",
        "views": "إجمالي المشاهدات",
        "reactions": "إجمالي التفاعلات",
        "reach": "إجمالي الوصول",
        "posts": "إجمالي المنشورات",
        "perf_all": "مقارنة الأداء بين الأسابيع (جميع الجهات)",
        "perf_entity": "الأداء لـ: {}",
        "bar_title": "المشاهدات حسب الأسبوع",
        "pie_title": "توزيع المهام (الإنتاج، التواصل، الأزمات)",
        "table_btn": "عرض جدول البيانات المنظفة",
    },
}


# --- 2. DATA PROCESSING ---
@st.cache_data
def load_and_clean_data():
    # Read the data, skipping the first row of "Daily tasks" grouping
    df = pd.read_excel("example volunteer program -TEST.xlsx", header=1)

    # Rename columns to fix the unnamed Week column and Arabic text
    df.rename(columns={"Unnamed: 1": "Week", "الرقم": "ID"}, inplace=True)

    # Drop rows that are completely empty
    df.dropna(how="all", inplace=True)

    # Filter out the repeating header rows (where 'Name' column contains the word 'Name' or NaN)
    df = df[df["Name"].notna()]
    df = df[df["Name"] != "Name"]

    # Convert numerical columns from strings to actual integers
    cols = [col for col in df.columns if col not in ["Name", "Week"]]
    df[cols] = df[cols].apply(pd.to_numeric, errors="coerce")

    return df


# NOTE: Works only for this data
df = load_and_clean_data()

# --- 3. STREAMLIT DASHBOARD UI ---
st.set_page_config(page_title="Volunteer Program Dashboard", layout="wide")

# Language Selector
lang_display_names = {"en": "English", "ar": "العربية"}

# Default language on the first load
if "lang" not in st.session_state:
    st.session_state["lang"] = "en"

# Fetch the active dictionary
t = locales[st.session_state["lang"]]

language = st.sidebar.radio(
    t["lang_header"],
    options=["en", "ar"],
    index=0 if st.session_state["lang"] == "en" else 1,
    format_func=lambda x: lang_display_names[x],
)

if language != st.session_state["lang"]:
    st.session_state["lang"] = language
    st.rerun()

# --- RTL CSS INJECTION ---
if st.session_state["lang"] == "ar":
    st.markdown(
        """
        <style>
        /* ===== Change direction of the main page and sidebar ===== */
        .stApp, [data-testid="stSidebar"] {
            direction: rtl;
        }
        [data-testid="stSidebar"] [data-testid="stIconMaterial"],
        [data-testid="stExpandSidebarButton"] {
            transform: scaleX(-1);
        }
        [data-testid="stRadio"] label > div:first-child {
            margin-right: 0px !important;
            margin-left: 10px; 
        }
        /* ===== FIX COLLAPSE ANIMATION ===== */
        section[data-testid="stSidebar"][aria-expanded="false"] {
            transform: translateX(21rem) !important;
        }
        section[data-testid="stSidebar"][aria-expanded="true"] {
            transform: translateX(0) !important;
        }
        /* ===== FIX ToolBar ===== */
        [data-testid="stToolbar"] > div > div {
            margin-left: 0;
            margin: 0px 10px;
            box-sizing: border-box;
        }
        /* ===== Ensure text aligns to the right ===== */
        p, div, h1, h2, h3, h4, h5, h6, label, span {
            text-align: right !important;
        }
        /* Adjust metrics to look good in RTL */
        [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {
            text-align: right !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

st.title(t["title"])
st.caption(t["version"])

# Sidebar Filters
st.sidebar.header(t["filter_header"])
entity_list = df["Name"].unique().tolist()

options = [t["all"]] + entity_list
selected_option = st.sidebar.selectbox(t["select_entity"], options)

selected_entity = "All" if selected_option == t["all"] else selected_option

# --- 4. KPIs ---
if selected_entity == "All":
    st.subheader(t["kpi_all"])
    metric_df = df
else:
    st.subheader(t["kpi_entity"].format(selected_entity))
    metric_df = df[df["Name"] == selected_entity]

col1, col2, col3, col4 = st.columns(4)
col1.metric(t["views"], f"{metric_df['Views'].sum():,}")
col2.metric(t["reactions"], f"{metric_df['Reactions'].sum():,}")
col3.metric(t["reach"], f"{metric_df['Reach'].sum():,}")
col4.metric(t["posts"], f"{metric_df['Facebook post'].sum():,}")

st.divider()

# --- 5. CHARTS & ANALYSIS ---
if selected_entity == "All":
    filtered_df = df
    st.subheader(t["perf_all"])
else:
    filtered_df = df[df["Name"] == selected_entity]
    st.subheader(t["perf_entity"].format(selected_entity))

# 1. Plotting Week vs Views for the selected entity (Bar Chart)
fig_bar = px.bar(
    filtered_df,
    x="Week",
    y="Views",
    color="Name",
    barmode="group",
    title=t["bar_title"],
)
fig_bar.update_layout(title_x=0.5, title_xanchor="center")
st.plotly_chart(fig_bar, use_container_width=True)

st.divider()

# 2. Plotting Task Distribution (Pie/Donut Chart)
tasks_cols = ["Production", "Communication and coordination", "Crisis management"]
task_totals = filtered_df[tasks_cols].sum().reset_index()
task_totals.columns = ["Task", "Count"]

fig_pie = px.pie(
    task_totals, names="Task", values="Count", title=t["pie_title"], hole=0.4
)
fig_pie.update_layout(title_x=0.5, title_xanchor="center")
st.plotly_chart(fig_pie, use_container_width=True)

# Show the raw cleaned data
with st.expander(t["table_btn"]):
    st.dataframe(filtered_df, use_container_width=True)
