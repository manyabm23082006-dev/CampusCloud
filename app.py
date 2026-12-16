from config import supabase
import os
import hashlib
import streamlit as st
import pandas as pd
from apscheduler.schedulers.background import BackgroundScheduler
from cloud_backup_manager import create_backup
from campuscloud_auth import login_user, register_user
from cloud_file_manager import upload_file, list_files, download_file, delete_file
from cloud_backup_manager import create_backup, list_backups
from cloud_recovery import restore_backup
from integrity_checker import calculate_hash
@st.cache_resource
def get_scheduler():
    scheduler = BackgroundScheduler(timezone="Asia/Kolkata")
    scheduler.start()
    return scheduler


def automatic_backup(user_id):
    user_files = list_files(user_id)

    for file in user_files:
        create_backup(user_id, file["id"])
st.set_page_config(
    page_title="CampusCloud",
    page_icon="☁️",
    layout="wide"
)
st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(135deg, #0b1020, #15132b);
    color: #f5f5ff;
}

/* Main content */
.block-container {
    padding: 2rem 3rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #10152a;
    border-right: 1px solid #29264a;
}

/* Headings */
h1, h2, h3 {
    color: #ffffff !important;
    font-weight: 700;
}

/* Text */
p, label, span {
    color: #d6d8ed;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, #211d42, #292254);
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #51428c;
}

/* Metric values */
[data-testid="stMetricValue"] {
    color: #a99aff;
    font-size: 30px;
    font-weight: bold;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg, #7657ed, #4778f5);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 22px;
    font-weight: 600;
    transition: 0.3s;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #9279ff, #6593ff);
    color: white;
    border: none;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: #191a35;
    border: 1px dashed #7865d8;
    border-radius: 14px;
    padding: 15px;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid #39345f;
    border-radius: 12px;
}

/* Input fields */
.stTextInput input {
    background: #191a35;
    color: white;
    border-radius: 9px;
}

/* Select boxes */
.stSelectbox div[data-baseweb="select"] {
    background: #191a35;
    border-radius: 9px;
}

/* Dividers */
hr {
    border-color: #343052;
}

</style>
""", unsafe_allow_html=True)
# ---------------- SESSION ----------------

if "user" not in st.session_state:
    st.session_state.user = None

# ---------------- AUTHENTICATION ----------------

if st.session_state.user is None:

    st.title("☁️ Welcome to CampusCloud")
    st.caption("Your personal cloud storage and disaster recovery center.")
    st.divider()
    st.subheader("Private Cloud Storage & Disaster Recovery")

    option = st.radio("Choose an option", ["Login", "Register"])

    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if st.button(option):

        if option == "Login":

            success, user, message = login_user(email, password)

            if success:
                st.session_state.user = user
                st.rerun()
            else:
                st.error(message)

        else:

            success, message = register_user(email, password)

            if success:
                st.success(message)
            else:
                st.error(message)

    st.stop()


# ---------------- MAIN DASHBOARD ----------------

user = st.session_state.user
user_id = user.id
st.sidebar.markdown("""
<div style="padding: 15px 5px 25px 5px;">
    <h1 style="color:#a99aff; font-size:28px;">☁ CampusCloud</h1>
    <p style="color:#9298b8; font-size:13px;">
        PRIVATE CLOUD STORAGE
    </p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.caption("ACCOUNT")
st.sidebar.write(f"👤 {user.email}")

st.sidebar.markdown("---")
st.sidebar.caption("WORKSPACE")

page = st.sidebar.radio(
    "Navigate",
    [
        "Dashboard",
        "My Files",
        "Backups",
        "Automatic Backups",
        "Recovery",
        "Integrity Check"
    ],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.caption("CampusCloud v1.0")

if st.sidebar.button("Logout"):

    st.session_state.user = None
    st.rerun()


# ---------------- DASHBOARD ----------------

files = list_files(user_id)
backups = list_backups(user_id)

if page == "Dashboard":

    st.title("☁️ Welcome to CampusCloud")
    st.caption("Your personal cloud storage and disaster recovery center.")
    st.divider()
    st.write("Your personal cloud storage and disaster recovery platform.")

    total_files = len(files)
    total_backups = len(backups)

    total_storage = sum(
        file.get("file_size") or 0 for file in files
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Files", total_files)
    col2.metric("Total Backups", total_backups)
    col3.metric("Storage Used", f"{total_storage / 1024:.2f} KB")

    st.subheader("Recent Files")

    if files:

        df = pd.DataFrame(files)

        st.dataframe(
            df[["filename", "file_size", "created_at"]],
            use_container_width=True
        )

    else:
        st.info("No files uploaded yet.")


# ---------------- MY FILES ----------------

elif page == "My Files":

    st.title("📁 My Cloud Files")

    uploaded_file = st.file_uploader("Upload a file")

    if uploaded_file:

        if st.button("Upload to Cloud"):

            os.makedirs("temp_uploads", exist_ok=True)

            temp_path = os.path.join(
                "temp_uploads",
                uploaded_file.name
            )

            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getvalue())

            success, message = upload_file(user_id, temp_path)

            os.remove(temp_path)

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    st.divider()

    for file in files:

        col1, col2, col3 = st.columns([3, 1, 1])

        col1.write(file["filename"])
        col2.write(f'{file["file_size"]} bytes')

        if col3.button("Download", key=f'dl_{file["id"]}'):

            success, message = download_file(
                file["storage_path"],
                os.path.join("downloads", file["filename"])
            )

            if success:
                st.success(message)

                with open(
                    os.path.join("downloads", file["filename"]),
                    "rb"
                ) as f:
                    st.download_button(
                        "Save File",
                        f,
                        file_name=file["filename"],
                        key=f'save_{file["id"]}'
                    )

            else:
                st.error(message)

        if st.button("Delete", key=f'del_{file["id"]}'):

            success, message = delete_file(
                user_id,
                file["id"]
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)


# ---------------- BACKUPS ----------------

elif page == "Backups":

    st.title("☁️ Cloud Backup Management")

    if not files:
        st.info("Upload a file before creating a backup.")

    for file in files:

        st.write(file["filename"])

        if st.button("Create Backup", key=f'backup_{file["id"]}'):

            success, message = create_backup(
                user_id,
                file["id"]
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    st.subheader("Backup History")

    if backups:

        df = pd.DataFrame(backups)

        st.dataframe(
            df[[
                "original_filename",
                "file_size",
                "created_at"
            ]],
            use_container_width=True
        )

    else:
        st.info("No backups available.")

# ---------------- AUTOMATIC BACKUPS ----------------

elif page == "Automatic Backups":

    st.title("⏰ Automatic Backup Scheduler")

    st.write(
        "Schedule automatic cloud backups "
        "for all your uploaded files."
    )

    interval = st.selectbox(
        "Choose backup interval",
        [1, 2, 6, 12, 24],
        format_func=lambda x: f"Every {x} hour(s)"
    )

    scheduler = get_scheduler()

    if st.button("Enable Automatic Backups"):

        job_id = f"backup_{user_id}"

        scheduler.add_job(
            automatic_backup,
            trigger="interval",
            hours=interval,
            args=[user_id],
            id=job_id,
            replace_existing=True
        )

        st.success(
            f"Automatic backups enabled every {interval} hour(s)!"
        )

    job = scheduler.get_job(f"backup_{user_id}")

    if job:
        st.success("Automatic backups are currently scheduled.")

        if st.button("Disable Automatic Backups"):
            scheduler.remove_job(f"backup_{user_id}")
            st.warning("Automatic backups disabled.")
            st.rerun()

    else:
        st.info("Automatic backups are currently disabled.")
# ---------------- RECOVERY ----------------

elif page == "Recovery":

    st.title("♻️ File Recovery")

    if backups:

        for backup in backups:

            st.write(
                f'{backup["original_filename"]} - '
                f'{backup["created_at"]}'
            )

            if st.button(
                "Restore",
                key=f'restore_{backup["id"]}'
            ):

                destination = os.path.join(
                    "restored_files",
                    backup["original_filename"]
                )

                success, message = restore_backup(
                    user_id,
                    backup["id"],
                    destination
                )

                if success:
                    st.success(message)

                    with open(destination, "rb") as f:
                        st.download_button(
                            "Download Restored File",
                            f,
                            file_name=backup["original_filename"],
                            key=f'download_restore_{backup["id"]}'
                        )

                else:
                    st.error(message)

    else:
        st.info("No backups available for recovery.")


# ---------------- INTEGRITY ----------------

elif page == "Integrity Check":

    st.title("🔐 File Integrity Verification")

    if files:

        selected = st.selectbox(
            "Select a file",
            files,
            format_func=lambda x: x["filename"]
        )

        if st.button("Verify Integrity"):

            try:

                data = supabase.storage.from_(
                    "campuscloud-files"
                ).download(selected["storage_path"])

                current_hash = hashlib.sha256(data).hexdigest()

                original_hash = selected["file_hash"]

                if current_hash == original_hash:
                    st.success("File integrity verified!")
                else:
                    st.error("File integrity verification failed!")

                st.write("SHA-256:", current_hash)

            except Exception as e:
                st.error(str(e))

    else:
        st.info("No files available.")
