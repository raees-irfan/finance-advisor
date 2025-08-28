import streamlit as st
from openai import OpenAI
from datetime import datetime

# Set page config
st.set_page_config(page_title="Personal Finance Advisor", page_icon="💰", layout="wide")

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'user_profile' not in st.session_state:
    st.session_state.user_profile = {}

def get_financial_advice(user_message, user_profile):
    """Get financial advice using OpenAI API"""

    context = f"""
    You are a helpful personal finance advisor. Here's what I know about the user:
    - Monthly Income: ${user_profile.get('income', 'Not specified')}
    - Monthly Expenses: ${user_profile.get('expenses', 'Not specified')}
    - Savings Goal: ${user_profile.get('savings_goal', 'Not specified')}
    - Age: {user_profile.get('age', 'Not specified')}

    Please provide practical, personalized financial advice based on their situation.
    Be encouraging but realistic. Keep responses concise (2-3 sentences).
    """

    try:
        # ✅ Get key from secrets.toml
        client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])  

        response = client.chat.completions.create(
            model="gpt-4o-mini",  # ✅ faster + cheaper than gpt-3.5
            messages=[
                {"role": "system", "content": context},
                {"role": "user", "content": user_message}
            ],
            max_tokens=200,
            temperature=0.7
        )
        
        return response.choices[0].message.content

    except Exception as e:
        return f"❌ Error: {str(e)}"

def main():
    st.title("💰 Personal Finance Advisor")
    st.markdown("*Get personalized budgeting advice based on your financial situation*")

    # Sidebar: Profile info
    st.sidebar.header("👤 Your Profile")
    with st.sidebar.form("profile_form"):
        income = st.number_input("Monthly Income ($)", min_value=0, step=100, value=3000)
        expenses = st.number_input("Monthly Expenses ($)", min_value=0, step=100, value=2000)
        savings_goal = st.number_input("Savings Goal ($)", min_value=0, step=100, value=10000)
        age = st.number_input("Age", min_value=10, max_value=100, value=25)
        
        if st.form_submit_button("Save Profile"):
            st.session_state.user_profile = {
                "income": income,
                "expenses": expenses,
                "savings_goal": savings_goal,
                "age": age
            }
            st.success("✅ Profile updated!")

    # Chat history
    st.subheader("💬 Chat with your Finance Advisor")
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # --- Suggested Questions ---
    st.subheader("💡 Suggested Questions")
    col1, col2 = st.columns(2)

    suggested_question = None
    with col1:
        if st.button("📊 How can I save more money each month?"):
            suggested_question = "How can I save more money each month?"
        if st.button("💳 How do I manage my credit card debt?"):
            suggested_question = "How do I manage my credit card debt?"

    with col2:
        if st.button("📈 What’s the best way to invest as a beginner?"):
            suggested_question = "What’s the best way to invest as a beginner?"
        if st.button("🏦 How do I plan for retirement in India?"):
            suggested_question = "How do I plan for retirement in India?"

    # Combine chat input + suggestions
    user_input = st.chat_input("Type your financial question...") or suggested_question

    if user_input:
        # User message
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Assistant response
        with st.chat_message("assistant"):
            response = get_financial_advice(user_input, st.session_state.user_profile)
            st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})

if __name__ == "__main__":
    # ✅ Ensure API key exists
    if "OPENAI_API_KEY" not in st.secrets:
        st.error("🔑 Please add your OpenAI API key in `.streamlit/secrets.toml`")
        st.stop()
    main()
