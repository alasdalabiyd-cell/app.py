import streamlit as st
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os
from datetime import datetime

# ===== Page Configuration =====
st.set_page_config(page_title="White Lion Ops", page_icon="🦁", layout="wide")

# ===== Constants =====
DB_NAME = "White Lion Ops DB" 
CREDS_FILE = "secrets/credentials.json"

# ===== Database Connection & Logic =====
@st.cache_resource
def get_google_client():
    """Attempt to connect to Google Sheets using credentials."""
    if not os.path.exists(CREDS_FILE):
        return None
    try:
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_FILE, scope)
        client = gspread.authorize(creds)
        return client
    except Exception as e:
        st.error(f"Connection Error: {e}")
        return None

def get_worksheet(sheet_name):
    """Fetch specific worksheet by name."""
    client = get_google_client()
    if not client:
        return None
    try:
        sheet = client.open(DB_NAME)
        return sheet.worksheet(sheet_name)
    except gspread.exceptions.WorksheetNotFound:
        return "not_found"
    except Exception:
        return None

def get_data_as_df(sheet_name, headers):
    """Read data from sheet into a DataFrame."""
    ws = get_worksheet(sheet_name)
    if not ws or ws == "not_found":
        return pd.DataFrame(columns=headers)
    try:
        data = ws.get_all_records()
        return pd.DataFrame(data)
    except Exception as e:
        st.error(f"Data Read Error: {e}")
        return pd.DataFrame(columns=headers)

def add_row_to_sheet(sheet_name, row_data, headers):
    """Append a new row to the sheet."""
    ws = get_worksheet(sheet_name)
    if not ws or ws == "not_found":
        st.error("Cannot save: Not connected to Google Sheets or sheet missing.")
        return False
    try:
        ws.append_row(row_data)
        return True
    except Exception as e:
        st.error(f"Data Write Error: {e}")
        return False

# ===== UI Layout =====
st.title("🦁 White Lion - Operations Dashboard")
client = get_google_client()

if not client:
    st.warning("⚠️ **Demo Mode:** Not connected to Google Sheets. Please add `credentials.json` in `secrets/` to enable real read/write.")

tab_content, tab_leads, tab_sales = st.tabs(["🎬 Content", "👥 Leads", "💰 Sales"])

# --- 1. Content Tab ---
with tab_content:
    st.header("Content Management")
    content_headers = ["ID", "Title", "Type", "Status", "Date"]
    df_content = get_data_as_df("Content", content_headers)
    
    if df_content.empty:
        st.info("No content data recorded yet.")
    else:
        st.dataframe(df_content, use_container_width=True)
    
    with st.form("add_content_form"):
        st.subheader("Add New Content")
        c_title = st.text_input("Content Title")
        c_type = st.selectbox("Type", ["Short", "Long-form", "Teaser", "Post"])
        c_status = st.selectbox("Status", ["Idea", "In Production", "Pending Approval", "Ready to Publish", "Published"])
        submit_content = st.form_submit_button("Save Content")
        
        if submit_content and c_title:
            new_id = f"C{int(datetime.now().timestamp())}"
            date_str = datetime.now().strftime("%Y-%m-%d")
            if add_row_to_sheet("Content", [new_id, c_title, c_type, c_status, date_str], content_headers):
                st.success("Content added successfully!")
                st.rerun()

# --- 2. Leads Tab ---
with tab_leads:
    st.header("Leads & Inquiries")
    leads_headers = ["ID", "Name", "Source", "Phone", "Status", "Date"]
    df_leads = get_data_as_df("Leads", leads_headers)
    
    if df_leads.empty:
        st.info("No leads data recorded yet.")
    else:
        st.dataframe(df_leads, use_container_width=True)
    
    with st.form("add_lead_form"):
        st.subheader("Add New Lead")
        l_name = st.text_input("Client Name")
        l_phone = st.text_input("Phone Number (WhatsApp)")
        l_source = st.selectbox("Source", ["TikTok", "Instagram", "YouTube", "Facebook", "X", "WhatsApp"])
        l_status = st.selectbox("Status", ["New Contact", "Quote Sent", "Approved", "Rejected"])
        submit_lead = st.form_submit_button("Save Lead")
        
        if submit_lead and l_name and l_phone:
            new_id = f"L{int(datetime.now().timestamp())}"
            date_str = datetime.now().strftime("%Y-%m-%d")
            if add_row_to_sheet("Leads", [new_id, l_name, l_source, l_phone, l_status, date_str], leads_headers):
                st.success("Lead added successfully!")
                st.rerun()

# --- 3. Sales Tab ---
with tab_sales:
    st.header("Sales & Payments (EGP)")
    sales_headers = ["ID", "Client", "Service", "Amount (EGP)", "Status", "Date"]
    df_sales = get_data_as_df("Sales", sales_headers)
    
    if df_sales.empty:
        st.info("No sales data recorded yet.")
    else:
        st.dataframe(df_sales, use_container_width=True)
        
        # Calculate confirmed revenue
        if "Status" in df_sales.columns and "Amount (EGP)" in df_sales.columns:
            paid_mask = df_sales["Status"].astype(str).str.strip().str.lower() == "paid"
            total_paid = pd.to_numeric(df_sales.loc[paid_mask, "Amount (EGP)"], errors='coerce').sum()
            st.metric(label="Total Confirmed Revenue (EGP)", value=f"{total_paid:,.0f} EGP")
    
    with st.form("add_sale_form"):
        st.subheader("Record Sale")
        s_client = st.text_input("Client Name")
        s_service = st.text_input("Service / Product")
        s_amount = st.number_input("Amount (EGP)", min_value=0.0, step=100.0)
        s_status = st.selectbox("Payment Status", ["Pending", "Paid"])
        submit_sale = st.form_submit_button("Save Sale")
        
        if submit_sale and s_client and s_service and s_amount > 0:
            new_id = f"S{int(datetime.now().timestamp())}"
            date_str = datetime.now().strftime("%Y-%m-%d")
            if add_row_to_sheet("Sales", [new_id, s_client, s_service, s_amount, s_status, date_str], sales_headers):
                st.success("Sale recorded successfully!")
                st.rerun()
