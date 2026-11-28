import streamlit as st
import pandas as pd
from datetime import datetime

# ===== Page Configuration =====
st.set_page_config(page_title="White Lion Ops", page_icon="🦁", layout="wide")

st.title("🦁 White Lion - Ops Dashboard")
st.markdown("*النسخة التجريبية - لتجربة الإضافة والعرض بدون الحاجة لقاعدة بيانات*")

# --- إعداد الجلسة (Session State) لحفظ البيانات مؤقتاً في المتصفح ---
if 'content_data' not in st.session_state:
    st.session_state.content_data = []
if 'leads_data' not in st.session_state:
    st.session_state.leads_data = []
if 'sales_data' not in st.session_state:
    st.session_state.sales_data = []

# ===== Tabs =====
tab_content, tab_leads, tab_sales = st.tabs(["🎬 Content", "👥 Leads", "💰 Sales"])

# --- 1. Content Tab ---
with tab_content:
    st.header("Content Management")
    
    with st.form("add_content_form", clear_on_submit=True):
        st.subheader("إضافة محتوى جديد")
        c_title = st.text_input("العنوان (Content Title)")
        c_type = st.selectbox("النوع (Type)", ["Short", "Long-form", "Teaser", "Post"])
        c_status = st.selectbox("الحالة (Status)", ["Idea", "In Production", "Pending Approval", "Ready to Publish", "Published"])
        submit_content = st.form_submit_button("حفظ المحتوى")
        
        if submit_content and c_title:
            new_id = f"C{int(datetime.now().timestamp())}"
            date_str = datetime.now().strftime("%Y-%m-%d")
            st.session_state.content_data.append({
                "ID": new_id, "Title": c_title, "Type": c_type, "Status": c_status, "Date": date_str
            })
            st.success("تم إضافة المحتوى!")

    st.subheader("جدول المحتوى")
    if st.session_state.content_data:
        df_content = pd.DataFrame(st.session_state.content_data)
        st.dataframe(df_content, use_container_width=True)
        st.bar_chart(df_content["Status"].value_counts())
    else:
        st.info("لا يوجد محتوى مسجل بعد. أضف محتوى من الفورم فوق.")

# --- 2. Leads Tab ---
with tab_leads:
    st.header("Leads & Inquiries")
    
    with st.form("add_lead_form", clear_on_submit=True):
        st.subheader("إضافة عميل جديد")
        l_name = st.text_input("اسم العميل (Client Name)")
        l_phone = st.text_input("رقم الهاتف (Phone)")
        l_source = st.selectbox("المصدر (Source)", ["TikTok", "Instagram", "YouTube", "Facebook", "X", "WhatsApp"])
        l_status = st.selectbox("الحالة (Status)", ["New Contact", "Quote Sent", "Approved", "Rejected"])
        submit_lead = st.form_submit_button("حفظ العميل")
        
        if submit_lead and l_name and l_phone:
            new_id = f"L{int(datetime.now().timestamp())}"
            date_str = datetime.now().strftime("%Y-%m-%d")
            st.session_state.leads_data.append({
                "ID": new_id, "Name": l_name, "Source": l_source, "Phone": l_phone, "Status": l_status, "Date": date_str
            })
            st.success("تم إضافة العميل!")

    st.subheader("جدول العملاء")
    if st.session_state.leads_data:
        df_leads = pd.DataFrame(st.session_state.leads_data)
        st.dataframe(df_leads, use_container_width=True)
        st.bar_chart(df_leads["Source"].value_counts())
    else:
        st.info("لا يوجد عملاء مسجلين بعد.")

# --- 3. Sales Tab ---
with tab_sales:
    st.header("Sales & Payments (EGP)")
    
    with st.form("add_sale_form", clear_on_submit=True):
        st.subheader("تسجيل عملية بيع")
        s_client = st.text_input("اسم العميل (Client)")
        s_service = st.text_input("الخدمة (Service)")
        s_amount = st.number_input("المبلغ بالجنيه (Amount EGP)", min_value=0.0, step=100.0)
        s_status = st.selectbox("حالة الدفع (Status)", ["Pending", "Paid"])
        submit_sale = st.form_submit_button("حفظ المبيعة")
        
        if submit_sale and s_client and s_service and s_amount > 0:
            new_id = f"S{int(datetime.now().timestamp())}"
            date_str = datetime.now().strftime("%Y-%m-%d")
            st.session_state.sales_data.append({
                "ID": new_id, "Client": s_client, "Service": s_service, "Amount (EGP)": s_amount, "Status": s_status, "Date": date_str
            })
            st.success("تم تسجيل المبيعة!")

    st.subheader("جدول المبيعات")
    if st.session_state.sales_data:
        df_sales = pd.DataFrame(st.session_state.sales_data)
        st.dataframe(df_sales, use_container_width=True)
        
        # حساب الإجمالي المؤكد
        paid_mask = df_sales["Status"].str.lower() == "paid"
        total_paid = df_sales.loc[paid_mask, "Amount (EGP)"].sum()
        st.metric(label="إجمالي المدفوعات المؤكدة", value=f"{total_paid:,.0f} EGP")
    else:
        st.info("لا يوجد مبيعات مسجلة بعد.")