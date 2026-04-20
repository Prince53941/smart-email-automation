import streamlit as st
import pandas as pd
import smtplib
from email.mime.text import MIMEText
import time

st.title("📧 Smart Email Sender")

# ---------- INPUT ----------
sender_email = st.text_input("Your Email")

sender_password = st.text_input(
    "App Password (for Gmail)",
    type="password"
)

subject = st.text_input("Subject")

message_template = st.text_area(
    "Message (use {name})",
    "Hello {name},\n\nI hope you're doing well.\n\nRegards"
)

file = st.file_uploader("Upload CSV (name, email)", type=["csv"])

# ---------- LOAD ----------
if file:
    df = pd.read_csv(file)
    df.columns = df.columns.str.lower().str.strip()

    if "name" not in df.columns or "email" not in df.columns:
        st.error("CSV must contain 'name' and 'email'")
        st.stop()

    st.dataframe(df)

    # Preview first person
    st.subheader("Preview")
    preview_msg = message_template.replace("{name}", df.iloc[0]["name"])
    st.text_area("Preview Message", preview_msg, height=200)

# ---------- SEND ----------
if st.button("Send Emails"):
    if not file:
        st.warning("Upload CSV first")
    else:
        try:
            server = smtplib.SMTP("smtp.gmail.com", 587)
            server.starttls()
            server.login(sender_email, sender_password)

            progress = st.progress(0)

            for i, row in df.iterrows():
                name = row["name"]
                to_email = row["email"]

                msg_text = message_template.replace("{name}", name)

                msg = MIMEText(msg_text)
                msg["Subject"] = subject
                msg["From"] = sender_email
                msg["To"] = to_email

                server.sendmail(sender_email, to_email, msg.as_string())

                progress.progress((i + 1) / len(df))
                st.write(f"✅ Sent to {name}")

                time.sleep(1)

            server.quit()
            st.success("🎉 All emails sent!")

        except Exception as e:
            st.error(f"Error: {e}")
