import streamlit as st
import pandas as pd
import io
import sys

# पेज सेटअप और थीम
st.set_page_config(page_title="X-Mass Pro Studio", page_icon="🎄", layout="wide")

st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #0f172a 0%, #1e293b 100%);
        padding: 20px;
        border-radius: 12px;
        border-left: 6px solid #10b981;
        margin-bottom: 20px;
    }
    .main-header h1 { color: #34d399; margin: 0; font-size: 28px; }
    .main-header p { color: #cbd5e1; margin: 5px 0 0 0; font-size: 14px; }
    .creator-badge {
        display: inline-block;
        background-color: #10b981;
        color: #0f172a;
        font-weight: bold;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 13px;
        margin-top: 10px;
    }
    </style>
    <div class="main-header">
        <h1>🎄 X-Mass Pro : Next-Gen Excel + Python Studio</h1>
        <p>Live Spreadsheet • All Languages Support • 1-Click Magic • Instant Charts</p>
        <div class="creator-badge">Created by: Param</div>
    </div>
""", unsafe_allow_html=True)

# डेटा स्टोर करने के लिए Session State
if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame({
        "Item": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop"],
        "Price": [55000, 800, 1500, 12000, 55000],
        "Quantity": [2, 10, 5, 3, 2]
    })

# साइडबार: फाइल अपलोड और एक्सपोर्ट
with st.sidebar:
    st.header("📂 फाइल मैनेजर")
    uploaded_file = st.file_uploader("अपनी Excel (.xlsx) या CSV फाइल चुनें", type=["xlsx", "xls", "csv"])
    if uploaded_file is not None:
        if st.button("📥 फाइल लोड करें", use_container_width=True):
            if uploaded_file.name.endswith(".csv"):
                st.session_state.df = pd.read_csv(uploaded_file, encoding="utf-8")
            else:
                st.session_state.df = pd.read_excel(uploaded_file)
            st.success("फाइल लोड हो गई!")

    st.divider()
    st.header("⚡ 1-Click Smart Tools")
    if st.button("🧹 Duplicate Rows हटाएँ", use_container_width=True):
        st.session_state.df = st.session_state.df.drop_duplicates().reset_index(drop=True)
        st.toast("डुप्लीकेट डेटा साफ़ हो गया!")
        
    if st.button("🩹 खाली (Null) सेल्स को 0 से भरें", use_container_width=True):
        st.session_state.df = st.session_state.df.fillna(0)
        st.toast("खाली सेल्स भर दिए गए!")

    st.divider()
    st.header("💾 एक्सपोर्ट / डाउनलोड")
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        st.session_state.df.to_excel(writer, index=False, sheet_name="XMass_Data")
    
    st.download_button(
        label="⬇️ नई Excel फाइल डाउनलोड करें",
        data=output.getvalue(),
        file_name="X_Mass_Pro_Output.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )
    st.caption("© X-Mass Pro | Developed by Param")

# मुख्य टैब्स (Excel, Python, Charts, Analytics)
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Live Excel Sheet", 
    "🐍 Python Power Console", 
    "📈 Instant Charts", 
    "🧮 Smart Analytics"
])

with tab1:
    st.subheader("सीधे सेल्स पर क्लिक करके एडिट करें, नई रो जोड़ें या डिलीट करें")
    edited_df = st.data_editor(
        st.session_state.df, 
        num_rows="dynamic", 
        use_container_width=True,
        height=400
    )
    st.session_state.df = edited_df

with tab2:
    st.subheader("कस्टम Python / Pandas कमांड चलाएँ (आपकी शीट का नाम 'df' है)")
    default_code = "# उदाहरण: नया Total कॉलम बनाएँ\ndf['Total'] = df['Price'] * df['Quantity']\nprint('कुल बिक्री:', df['Total'].sum())"
    user_code = st.text_area("Python कोड लिखें:", value=default_code, height=160)
    
    if st.button("▶️ कोड रन करें और शीट अपडेट करें", type="primary"):
        old_stdout = sys.stdout
        redirected_output = sys.stdout = io.StringIO()
        try:
            local_vars = {"df": st.session_state.df.copy(), "pd": pd}
            exec(user_code, {}, local_vars)
            st.session_state.df = local_vars["df"]
            sys.stdout = old_stdout
            
            out = redirected_output.getvalue()
            st.success("✅ कोड सफलतापूर्वक चल गया और Live Excel शीट अपडेट हो गई है!")
            if out:
                st.code(out, language="text")
        except Exception as e:
            sys.stdout = old_stdout
            st.error(f"❌ एरर: {e}")

with tab3:
    st.subheader("1-क्लिक विज़ुअल डैशबोर्ड")
    df_chart = st.session_state.df
    numeric_cols = df_chart.select_dtypes(include=["number"]).columns.tolist()
    all_cols = df_chart.columns.tolist()
    
    if numeric_cols and all_cols:
        col1, col2, col3 = st.columns(3)
        x_axis = col1.selectbox("X-Axis (नाम / कैटेगरी चुनें):", all_cols)
        y_axis = col2.selectbox("Y-Axis (नंबर / वैल्यू चुनें):", numeric_cols)
        chart_type = col3.selectbox("चार्ट का प्रकार:", ["Bar Chart", "Line Chart", "Area Chart"])
        
        chart_data = df_chart.set_index(x_axis)[y_axis]
        if chart_type == "Bar Chart":
            st.bar_chart(chart_data)
        elif chart_type == "Line Chart":
            st.line_chart(chart_data)
        else:
            st.area_chart(chart_data)
    else:
        st.info("चार्ट बनाने के लिए शीट में कम से कम एक नंबर वाला कॉलम होना ज़रूरी है।")

with tab4:
    st.subheader("पूरी शीट का निचोड़ (Summary & Statistics)")
    c1, c2, c3 = st.columns(3)
    c1.metric("कुल Rows (पंक्तियाँ)", len(st.session_state.df))
    c2.metric("कुल Columns (स्तंभ)", len(st.session_state.df.columns))
    c3.metric("खाली सेल्स (Missing)", int(st.session_state.df.isna().sum().sum()))
    
    st.write("### संख्यात्मक डेटा का विश्लेषण (Count, Mean, Min, Max):")
    st.dataframe(st.session_state.df.describe(), use_container_width=True)
