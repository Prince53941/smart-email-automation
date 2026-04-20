import streamlit as st
import pandas as pd
import smtplib
import time
from email.mime.text import MIMEText

st.set_page_config(page_title="Interactive Email Sender", layout="wide")

st.title("📧 Interactive Email Automation Tool")

# ---------- USER INPUT ----------
email_user = st.text_input("Your Email")
email_pass = st.text_input("App Password", type="password")

subject = st.text_input("Email Subject")

template = st.text_area(
    "Email Template (use {name})",
    "Hello {name},\n\nI hope you're doing well.\n\nRegards,\nYour Name"
)

uploaded_file = st.file_uploader("Upload CSV (name, email)", type=["csv"])

# ---------- LOAD DATA ----------
if uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.subheader("📋 Uploaded Data")
    st.dataframe(df)

    # Select recipients
    selected_rows = st.multiselect(
        "Select recipients to send email",
        df.index,
        format_func=lambda x: f"{df.loc[x, 'name']} ({df.loc[x, 'email']})"
    )

    # ---------- PREVIEW ----------
    st.subheader("👀 Email Preview")

    if selected_rows:
        preview_index = selected_rows[0]
        name = df.loc[preview_index, "name"]

        preview_message = template.replace("{name}", name)

        st.text_area("Preview Message", preview_message, height=200)

# ---------- SEND ----------
if st.button("🚀 Send Emails"):
    if not uploaded_file:
        st.warning("Upload CSV first")
    elif not selected_rows:
        st.warning("Select at least one recipient")
    else:
        try:
            server = smtplib.SMTP("smtp.gmail.com", 587)
            server.starttls()
            server.login(email_user, email_pass)

            progress = st.progress(0)
            status_text = st.empty()

            for i, idx in enumerate(selected_rows):
                name = df.loc[idx, "name"]
                to_email = df.loc[idx, "email"]

                message = template.replace("{name}", name)

                msg = MIMEText(message)
                msg["Subject"] = subject
                msg["From"] = email_user
                msg["To"] = to_email

                server.sendmail(email_user, to_email, msg.as_string())

                status_text.write(f"✅ Sent to {name}")
                progress.progress((i + 1) / len(selected_rows))

                time.sleep(1)  # avoid spam blocking

            server.quit()
            st.success("🎉 All emails sent!")

        except Exception as e:
            st.error(f"Error: {e}")
