import pandas as pd
import streamlit as st

from store import reviewed, save_decision, waiting

CATEGORIES = ["Bank account", "Credit card", "Debt collection", "Loan",
              "Money transfer", "Mortgage", "Other or unclear"]


def draft_reply(category, urgent):
    if category == "Other or unclear":
        return ("Thank you for contacting us. I'm sorry you've had a problem. "
                "So we can send this to the right team, could you tell us a little more about what happened?")
    speed = " We have marked it as urgent." if urgent else ""
    return (f"Thank you for telling us about this. I'm sorry for the trouble it has caused. "
            f"Your complaint has been passed to our {category.lower()} team, who will review it.{speed}")


st.set_page_config(page_title="Complaint Triage", layout="centered")
st.title("Complaint review")

queue, done = waiting(), reviewed()
agreed = [r["ai_category"] == r["final_category"] for r in done]
a, b, c, d = st.columns(4)
a.metric("Waiting", len(queue))
b.metric("Urgent", sum(r["urgent"] for r in queue))
c.metric("Reviewed", len(done))
d.metric("AI was right", f"{sum(agreed) / len(agreed):.0%}" if agreed else "No data")

if queue:
    item = queue[0]
    st.subheader(f"Complaint {item['id']}")
    if item["urgent"]:
        st.error("Urgent: contains a word such as fraud, scam or eviction")
    with st.container(border=True):
        st.text(item["complaint"])

    sure = item["status"] != "Needs human review"
    message = f"AI suggestion: {item['ai_category']} ({item['confidence']:.0%} sure)"
    if sure:
        st.info(message)
    else:
        st.warning(message + ". The AI is not sure, so please choose the category yourself.")

    category = st.selectbox(
        "Correct category", CATEGORIES,
        index=CATEGORIES.index(item["ai_category"]) if sure else None,
        placeholder="Choose a category", key=f"category-{item['id']}")

    if category:
        reply = st.text_area("Draft reply (edit if needed)",
                             draft_reply(category, item["urgent"]),
                             height=130, key=f"reply-{item['id']}-{category}")
        if st.button("Approve and save", type="primary"):
            save_decision(item["id"], category, reply)
            st.rerun()
    st.caption("Approving saves your decision. Nothing is sent to the customer.")
else:
    st.success("Nothing is waiting for review.")

if done:
    st.subheader("Reviewed")
    table = pd.DataFrame(done)[["id", "complaint", "ai_category", "confidence", "final_category"]]
    table.columns = ["ID", "Complaint", "AI category", "Confidence", "Final category"]
    st.dataframe(table, hide_index=True)
