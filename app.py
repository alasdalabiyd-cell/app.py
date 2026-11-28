@st.cache_resource
def get_google_client():
    """Connect to Google Sheets using Streamlit Secrets or local file."""
    try:
        # 1. بنجرب نقرأ من إعدادات Streamlit Cloud (لو التطبيق مرفوع)
        if "gcp_service_account" in st.secrets:
            creds_dict = dict(st.secrets["gcp_service_account"])
            scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
            creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
            client = gspread.authorize(creds)
            return client
        
        # 2. لو شغال محلياً على جهازك، بيقرأ من الملف
        elif os.path.exists(CREDS_FILE):
            scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
            creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_FILE, scope)
            client = gspread.authorize(creds)
            return client
            
        else:
            return None
            
    except Exception as e:
        st.error(f"Connection Error: {e}")
        return None
