import streamlit as st
import sqlite3, time, csv, io

conn = sqlite3.connect("data.db")
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS purchases (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  amount REAL NOT NULL,
  created_at TEXT NOT NULL
)""")
conn.commit()

st.set_page_config(page_title="Purchases (Offline)", layout="centered")
st.title("🧾 Purchases (Offline)")

with st.form("add"):
    c1, c2 = st.columns([2,1])
    title = c1.text_input("Item", placeholder="Coffee")
    amount = c2.number_input("Amount", min_value=0.0, step=0.5, format="%.2f")
    submitted = st.form_submit_button("Add")
    if submitted and title:
        cur.execute("INSERT INTO purchases (title, amount, created_at) VALUES (?, ?, ?)",
                    (title, float(amount), time.strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        st.success("Added!")
        st.rerun()

rows = cur.execute(
    "SELECT id, created_at, title, amount FROM purchases ORDER BY id DESC"
).fetchall()

st.subheader("History")
if rows:
    st.dataframe(rows, use_container_width=True, hide_index=True,
                 column_config={
                     0: st.column_config.NumberColumn("ID"),
                     1: "Time",
                     2: "Title",
                     3: st.column_config.NumberColumn("Amount", format="%.2f")
                 })
else:
    st.info("No purchases yet.")

c1, c2 = st.columns(2)
if c1.button("Delete last"):
    cur.execute("DELETE FROM purchases WHERE id = (SELECT MAX(id) FROM purchases)")
    conn.commit()
    st.rerun()

if c2.button("Export CSV"):
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["id","created_at","title","amount"])
    w.writerows(rows)
    st.download_button("Download CSV", data=out.getvalue(),
                       file_name="purchases.csv", mime="text/csv")

st.caption("Works offline. Data saved locally on this device.")