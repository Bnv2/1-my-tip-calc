import streamlit as st
from datetime import datetime

st.title("👥 Group Expense & Trip Tracker")

# 1. Initialize Session State
if 'members' not in st.session_state:
    st.session_state.members = []
if 'expense_history' not in st.session_state:
    st.session_state.expense_history = []

# --- SECTION 1: USER MANAGEMENT ---
with st.sidebar:
    st.header("1. Manage Group")
    new_member = st.text_input("Add Person Name")
    if st.button("Add to Group") and new_member:
        if new_member not in st.session_state.members:
            st.session_state.members.append(new_member)
            st.rerun()
    
    st.write("Current Group:", ", ".join(st.session_state.members) if st.session_state.members else "Empty")
    
    if st.button("Reset All Data"):
        st.session_state.members = []
        st.session_state.expense_history = []
        st.rerun()

# --- SECTION 2: ADD EXPENSE ---
# if not st.session_state.members:
#     st.info("👈 Start by adding group members in the sidebar!")
# else:
#     with st.container(border=True):
#         st.subheader("2. Add New Expense")
        
#         col1, col2 = st.columns(2)
#         with col1:
#             item_name = st.text_input("What was the expense?", placeholder="Dinner, Taxi, etc.")
#             base_amount = st.number_input("Base Amount ($)", min_value=0.0, step=0.01)
#             date_val = st.date_input("Date", datetime.now())

#         with col2:
#             # Tip logic: Yes/No then input
#             has_tip = st.radio("Add a tip?", ["No", "Yes"])
#             tip_amount = 0.0
#             if has_tip == "Yes":
#                 tip_percent = st.number_input("Tip Percentage (%)", min_value=0, value=15)
#                 tip_amount = base_amount * (tip_percent / 100)
            
#             # Select which group members are sharing THIS specific expense
#             st.write("Who is splitting this?")
#             selected_people = [person for person in st.session_state.members if st.checkbox(person, value=True)]

#         # 3. Calculation & Saving
#         if st.button("Add Expense"):
#             if not selected_people:
#                 st.error("Please select at least one person to share the bill.")
#             elif base_amount <= 0:
#                 st.error("Please enter an amount.")
#             else:
#                 total_with_tip = base_amount + tip_amount
#                 share_per_person = total_with_tip / len(selected_people)
                
#                 entry = {
#                     "Date": date_val.strftime("%Y-%m-%d"),
#                     "Item": item_name,
#                     "Total ($)": f"{total_with_tip:.2f}",
#                     "Split Between": ", ".join(selected_people),
#                     "Per Person ($)": f"{share_per_person:.2f}"
#                 }
                
#                 st.session_state.expense_history.append(entry)
#                 st.success(f"Added {item_name} split between {len(selected_people)} people!")
# --- SECTION 2: ADD EXPENSE ---
if not st.session_state.members:
    st.info("👈 Start by adding group members in the sidebar!")
else:
    # Use a form with clear_on_submit to reset all fields automatically
    with st.form("expense_form", clear_on_submit=True):
        st.subheader("2. Add New Expense")
        
        col1, col2 = st.columns(2)
        with col1:
            item_name = st.text_input("What was the expense?", placeholder="Dinner, Taxi, etc.")
            base_amount = st.number_input("Base Amount ($)", min_value=0.0, step=0.01)
            date_val = st.date_input("Date", datetime.now())

        with col2:
            has_tip = st.radio("Add a tip?", ["No", "Yes"], horizontal=True)
            tip_percent = st.number_input("Tip Percentage (%)", min_value=0, value=15)
            
            st.write("Who is splitting this?")
            # We use a dictionary to keep track of checkboxes inside the form
            selections = {}
            for person in st.session_state.members:
                selections[person] = st.checkbox(person, value=True)

        # The form submit button
        submit_button = st.form_submit_button("Add Expense")

        if submit_button:
            selected_people = [name for name, checked in selections.items() if checked]
            
            if not selected_people:
                st.error("Please select at least one person to share the bill.")
            elif base_amount <= 0:
                st.error("Please enter an amount.")
            else:
                # Calculate tip only if "Yes" was selected
                actual_tip = (base_amount * (tip_percent / 100)) if has_tip == "Yes" else 0.0
                total_with_tip = base_amount + actual_tip
                share_per_person = total_with_tip / len(selected_people)
                
                entry = {
                    "Date": date_val.strftime("%Y-%m-%d"),
                    "Item": item_name,
                    "Total ($)": f"{total_with_tip:.2f}",
                    "Split Between": ", ".join(selected_people),
                    "Per Person ($)": f"{share_per_person:.2f}"
                }
                
                st.session_state.expense_history.append(entry)
                # Use st.rerun() to refresh the table and metrics immediately
                st.rerun()

# --- SECTION 3: DISPLAY ---
st.divider()
st.subheader("3. Expense History")
if st.session_state.expense_history:
    st.table(st.session_state.expense_history)
    
    # 4. PERSONAL BALANCES (Who owes what in total)
    st.subheader("💰 Total Owed per Person")
    balances = {name: 0.0 for name in st.session_state.members}
    
    for record in st.session_state.expense_history:
        # We find which people were in this split and add the 'Per Person' amount to their balance
        split_names = record["Split Between"].split(", ")
        amt = float(record["Per Person ($)"])
        for name in split_names:
            balances[name] += amt

    # Display balances as nice columns
    cols = st.columns(len(balances))
    for i, (name, total) in enumerate(balances.items()):
        cols[i].metric(name, f"${total:.2f}")
else:
    st.write("No transactions yet.")
