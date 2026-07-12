import asyncio
import os
import sys

import streamlit as st
from dotenv import load_dotenv
from langchain_community.chat_models import ChatOllama
from langchain_google_genai import ChatGoogleGenerativeAI

from browser_use import Agent, Controller
from courses import parse_courses_to_linked_list, write_courses_to_csv
from visuals import apply_custom_styles

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

load_dotenv()

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:1b")
PORTAL_LOGIN_URL = "https://cudportal.cud.ac.ae/student/login.asp"

TERMS = [
    "FA 2020-21", "SP 2020-21", "SU 1 2020-21", "SU 2 2020-21",
    "FA 2021-22", "SP 2021-22", "SU 1 2021-22", "SU 2 2021-22",
    "FA 2022-23", "SP 2022-23", "SU 1 2022-23", "SU 2 2022-23",
    "FA 2023-24", "SP 2023-24", "SU 1 2023-24", "SU 2 2023-24",
    "FA 2024-25", "SP 2024-25", "SU 1 2024-25",
]

controller = Controller()


def build_task(selected_term: str) -> str:
    # Credentials are referenced by their sensitive_data placeholder names, so
    # the real values never appear in the prompt sent to the LLM.
    return f'''1. Go to CUD portal login page
        2. Log in with username: username and password: password
        3. Select term: {selected_term} from the dropdown menu
        4. Navigate to "Course Offerings"
        5. Click on "Show Filter"
        6. Select "SEAST" from divisions
        7. Click on "Apply filter" and WAIT for full load.
        8. After the filter is applied and courses are visible:
            a. Extract all course details in the "Course Offering List" ONLY
            b. Return data in EXACTLY this format as a JSON array:
               [
                 {{"Course": "...", "Course Name": "...", "Credits": "...", "Instructor": "...", "Room": "...", "Days": "...", "Start Time": "...", "End Time": "...", "Max Enrollment": "...", "Total Enrollment": "..."}},
                 {{...}},
                 ...
               ]
            c. EXTRACT ALL THE PAGES AVAILABLE, IF THERES 8 PAGES, EXTRACT ALL 8 PAGES AND ETC. *FOCUS*
        Important Notes:
        - Must extract all courses on each page. If there are multiple pages, navigate through them and extract all courses.
        - Ensure the term "{selected_term}" is actually selected before proceeding.
        - Return the extracted data as a single JSON array containing all courses.
        '''


def select_llm():
    llm_choice = st.radio(
        "Select an option:",
        ["Cloud (Gemini)", "Local (Ollama)"],
        key="llm_choice_key",
    )
    if llm_choice == "Cloud (Gemini)":
        if not os.getenv("GOOGLE_API_KEY"):
            st.error("❌ GOOGLE_API_KEY is missing. Copy .env.example to .env and fill it in.")
            st.stop()
        st.write("✅ Using Gemini (Cloud)")
        return ChatGoogleGenerativeAI(model=GEMINI_MODEL)
    st.write("✅ Using Local Ollama LLM")
    return ChatOllama(model=OLLAMA_MODEL)


async def run_extraction(llm, username: str, password: str, selected_term: str):
    agent = Agent(
        task=build_task(selected_term),
        llm=llm,
        initial_actions=[{"open_tab": {"url": PORTAL_LOGIN_URL}}],
        sensitive_data={
            "username": username,
            "password": password,
            "selected_term": selected_term,
        },
    )
    history = await agent.run()
    return parse_courses_to_linked_list(history.extracted_content())


async def main():
    st.title("Schedulini")
    apply_custom_styles()

    st.session_state.setdefault("course_linked_list", None)
    st.session_state.setdefault("courses_extracted", False)
    st.session_state.setdefault(
        "messages",
        [{"role": "assistant", "content": "Welcome! Please extract courses first by clicking 'Run Agent'"}],
    )

    llm = select_llm()

    username = st.text_input("Username", value=os.getenv("CUD_USERNAME", ""))
    password = st.text_input("Password", type="password", value="")

    selected_term = st.selectbox("Select a Term", TERMS)
    st.write(f"✅ You selected: {selected_term}")

    if st.button("Run Agent"):
        if not username or not password:
            st.error("❌ Please enter your CUD portal username and password first.")
            st.stop()
        with st.spinner("🧠 Running the agent..."):
            course_list = await run_extraction(llm, username, password, selected_term)

        if course_list.head is not None:
            write_courses_to_csv(course_list)
            st.success(f"✅ {len(course_list)} courses extracted and saved to courses.csv!")
            st.session_state.course_linked_list = course_list
            st.session_state.courses_extracted = True
            st.info(
                "✅ Courses parsed. Here's a preview:\n"
                + course_list.to_text()[:1500]
                + "..."
            )
            st.session_state.messages = [
                {"role": "assistant", "content": "I've loaded the course data. Ask me anything about the courses!"}
            ]
        else:
            st.error("❌ No courses were extracted or parsed. Please check the agent's output and the website.")

    if st.session_state.courses_extracted and st.session_state.course_linked_list:
        st.subheader("📚 Course Query Chat")
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        if prompt := st.chat_input("Ask anything about courses..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            system_prompt = f"""
You are a university course assistant. Below is the extracted course schedule from the university system.
Each course has this format:
Course Code: Course Name
• Instructor: Name
• Schedule: Days Start-End Time
• Room: Location
• Enrollment: Current/Max
{st.session_state.course_linked_list.to_text()}
Now, answer the following user question using ONLY the data above. Be concise and specific.
User question: "{prompt}"
"""
            with st.chat_message("assistant"):
                with st.spinner("🤖 Thinking..."):
                    try:
                        response = await llm.ainvoke(system_prompt)
                        st.markdown(response.content)
                        st.session_state.messages.append(
                            {"role": "assistant", "content": response.content}
                        )
                    except Exception as e:
                        error_msg = f"❌ Error: {e}"
                        st.error(error_msg)
                        st.session_state.messages.append(
                            {"role": "assistant", "content": error_msg}
                        )


if __name__ == "__main__":
    asyncio.run(main())
