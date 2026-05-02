import streamlit as st
import pandas as pd
import sqlite3
import os

st.set_page_config(page_title="Simcap", layout="wide")

conn= sqlite3.connect("simcap.db", check_same_thread = False)
cursor= conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS applications (
id INTEGER PRIMARY KEY AUTOINCREMENT, 
financing_type TEXT, 
industry TEXT, 
currency TEXT, 
amount REAL,
loan_term REAL,
ownership REAL,
description TEXT, 
impact TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS documents (
id INTEGER PRIMARY KEY AUTOINCREMENT,
application_id INTEGER, 
doc_type TEXT, 
filename TEXT, 
filepath TEXT
)
""")


conn.commit()



users = {
    "admin": "1234",
    "samuel": "password"
}

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


def login():
    st.title("Login page")
    
    username = st.text_input("Username", key="login_username")
    password = st.text_input("Password", type="password", key="login_password")
    
    if st.button("login"):
        if username in users and users[username] == password:
            st.session_state.logged_in = True
            st.success("Logged in successfully!")
            st.rerun()
        else:
            st.error("Invalid usernmane or password")
            

if not st.session_state.logged_in:
    login()
    st.stop()
    

st.title("Simcap")
st.markdown("### Capital simplified for you")

if st.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

st.markdown("""
<style>
.card {
    padding: 20px;
    border-radius: 10px;
    background-color: #f9fafb;
    box-shadow: 0px 2px 6px rgba(0,0,0,1);
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)
            
def card(title, content):
    st.markdown(f"""
    <div class="card">
       <h4>{title}</h4>
       <p>{content}</p>
    </div>
    """, unsafe_allow_html=True)

st.sidebar.title("Simcap")

page= st.sidebar.radio("Navigation", [
    "Dashboard",
    "Apply for capital", 
    "My applications",
    "Documents",
    "Support"
])

if page =="Dashboard":
    st.title("Dashboard")

    cursor.execute("SELECT COUNT(*) FROM applications")
    total_apps= cursor.fetchone()[0]

    col1, col2=st.columns(2)

    with col1: 
        card("Total applications", str(total_apps))
    

    with col2:
        card("Status", "Active")
    

    col3, col4=st.columns(2)

    with col3:
        card("Recent documents", "No recent documents")
    

    with col4:
        card("Blockchain transactions", str(total_apps))
    

elif page=="Apply for capital":
    st.title("New funding request")



    st.subheader("Section 1 - Company and financing information")

    col1, col2= st.columns(2)

    with col1:
        financing_type= st.selectbox(
        "Type of financing",
        ["Select...", "Long term debt", "Short term debt", "Equity"]
    )

    industry= st.selectbox(
        "Industry sector",
        ["Select...", "Financial services", "Utilities", "Built environment", "Technology", "Retail"]
    )
    

    with col2:
        currency= st.selectbox("Currency", ["USD", "ZAR", "BWP", "ZMK", "MZN"])
    
    amount= st.number_input("Amount requested", min_value=0)
    loan_term= st.number_input("Loan term (years)", min_value=0)
    ownership= st.number_input("Ownership percentage", min_value=0)

    


    st.subheader("Section 2 - Project details")

    col3, col4= st.columns(2)

    with col3:
        description= st.text_area(
        "Project description",
        placeholder="Describe your project (max 500 words)"
    )

    
    with col4:
        impact=st.text_area(
        "Expected economic impact",
        placeholder='e.g. "100 new jobs, 30% reduction in emissions" '
    )
    

    if st.button("Submit Request"):
        
        cursor.execute("""
        INSERT INTO applications
        (financing_type, industry, currency, amount, loan_term, description, impact)
        VALUES(?, ?, ?, ?, ?, ?, ?)
        """, (financing_type, industry, currency, amount, loan_term, description, impact))
        
        conn.commit()
        
        st.success("Application submitted successfully!")

elif page=="My applications":
    st.title("My Applications")

    df= pd.read_sql("SELECT * FROM applications", conn)
    
    if df.empty:
        st.info("No applications yet")
    else:
        st.dataframe(df)


elif page == "Documents":

    st.title("Documents")

    required_docs = [
        "Legal identification",
        "Tax compliance records", 
        "Financial statements",
        "Business plan",
        "Project plan",
    ]

    apps_df = pd.read_sql("SELECT id FROM applications", conn)

    if apps_df.empty:
        st.warning("Please create an application first.")
    else:
        selected_app = st.selectbox("Select Application ID", apps_df["id"])

        st.subheader("Upload required documents")

        if not os.path.exists("uploads"):
            os.makedirs("uploads")

        uploaded_status = {}

        for doc in required_docs:
            file = st.file_uploader(f"Upload {doc}", key=doc)

            if file is not None:

                file_path = os.path.join("uploads", file.name)

                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())

                cursor.execute("""
                INSERT INTO documents (application_id, doc_type, filename, filepath)
                VALUES (?, ?, ?, ?)
                """, (selected_app, doc, file.name, file_path))

                conn.commit()

                uploaded_status[doc] = True
                st.success(f"{doc} uploaded")

            else:
                uploaded_status[doc] = False

        
        st.subheader("Document checklist")

        existing_docs = pd.read_sql(
            f"SELECT doc_type FROM documents WHERE application_id = {selected_app}",
            conn
        )

        uploaded_docs = existing_docs["doc_type"].tolist()

        for doc in required_docs:
            if doc in uploaded_docs:
                st.success(f"{doc} ✓ Uploaded")
            else:
                st.error(f"{doc} ✗ Missing")

    

elif page=="Support":

    st.title("Customer support")
    
    st.info("For any querries or assistance, please contact:")
    
    st.markdown("### 3043074@students.wits.ac.za")
    








    
    



















            
        
    

