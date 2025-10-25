"""
DemoBuddy - AI Hackathon Demo Generator
Main Streamlit Application

Built at Austin Tech Week 2025 - AITX x NVIDIA x W&B Hackathon
"""

import streamlit as st
import os
from dotenv import load_dotenv
import json

# Import utility modules
from utils.github_fetcher import fetch_readme, clean_markdown
from utils.summarizer import generate_summary, generate_demo_script
from utils.reward_scorer import generate_tagline_variants, score_taglines
from utils.slide_generator import create_slide
from utils.voice_generator import generate_voice_narration
from utils.qa_agent import create_qa_agent

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="DemoBuddy - AI Demo Generator",
    page_icon="🎬",
    layout="wide"
)

# Initialize session state
if 'readme_text' not in st.session_state:
    st.session_state.readme_text = ""
if 'summary_data' not in st.session_state:
    st.session_state.summary_data = None
if 'slide_path' not in st.session_state:
    st.session_state.slide_path = None
if 'audio_path' not in st.session_state:
    st.session_state.audio_path = None
if 'qa_agent' not in st.session_state:
    st.session_state.qa_agent = None
if 'demo_script' not in st.session_state:
    st.session_state.demo_script = None


def main():
    """Main application function"""

    # Header
    st.title("🎬 DemoBuddy")
    st.markdown("### Your instant AI teammate for auto-generating hackathon demos")
    st.markdown("*Powered by NVIDIA Nemotron & ElevenLabs*")

    st.divider()

    # Sidebar for API keys
    with st.sidebar:
        st.header("⚙️ Configuration")

        openrouter_key = st.text_input(
            "OpenRouter API Key",
            type="password",
            value=os.getenv("OPENROUTER_API_KEY", ""),
            help="Required for Nemotron models"
        )

        elevenlabs_key = st.text_input(
            "ElevenLabs API Key",
            type="password",
            value=os.getenv("ELEVENLABS_API_KEY", ""),
            help="Required for voice narration"
        )

        st.divider()

        st.markdown("### About")
        st.markdown("""
        DemoBuddy automates the last step of every hackathon:
        - 60-second narrated demo video
        - One-slide pitch summary
        - Live Q&A agent

        Built with:
        - NVIDIA Nemotron (Instruct + Reward)
        - ElevenLabs TTS
        - Streamlit
        """)

    # Main content
    col1, col2 = st.columns([1, 1])

    with col1:
        st.header("1️⃣ Input Your Project")

        # Input method selection
        input_method = st.radio(
            "Choose input method:",
            ["GitHub Repository URL", "Paste README Text"]
        )

        if input_method == "GitHub Repository URL":
            github_url = st.text_input(
                "GitHub Repository URL",
                placeholder="https://github.com/username/repo",
                help="Enter the URL of your GitHub repository"
            )

            if st.button("Fetch README", type="primary"):
                if github_url:
                    with st.spinner("Fetching README from GitHub..."):
                        result = fetch_readme(github_url)

                        if result["success"]:
                            st.session_state.readme_text = result["content"]
                            st.success("README fetched successfully!")
                        else:
                            st.error(f"Error: {result['error']}")
                else:
                    st.warning("Please enter a GitHub URL")

        else:
            readme_input = st.text_area(
                "Paste your README or project description",
                height=300,
                placeholder="Enter your project documentation here..."
            )

            if st.button("Use This Text", type="primary"):
                if readme_input:
                    st.session_state.readme_text = readme_input
                    st.success("Text loaded!")
                else:
                    st.warning("Please enter some text")

        # Display preview
        if st.session_state.readme_text:
            with st.expander("📄 README Preview", expanded=False):
                st.text_area(
                    "Content",
                    st.session_state.readme_text[:1000] + "..." if len(st.session_state.readme_text) > 1000 else st.session_state.readme_text,
                    height=200,
                    disabled=True
                )

    with col2:
        st.header("2️⃣ Generate Demo")

        if st.session_state.readme_text:
            if st.button("🚀 Generate Complete Demo", type="primary", use_container_width=True):
                if not openrouter_key:
                    st.error("Please provide an OpenRouter API key in the sidebar")
                else:
                    # Clean the README text
                    cleaned_text = clean_markdown(st.session_state.readme_text)

                    # Step 1: Generate summary
                    with st.spinner("Generating summary with Nemotron..."):
                        summary_result = generate_summary(cleaned_text, openrouter_key)

                        if summary_result["success"]:
                            st.session_state.summary_data = summary_result["data"]
                            st.success("✅ Summary generated!")
                        else:
                            st.error(f"Summary generation failed: {summary_result['error']}")
                            return

                    # Step 2: Generate and score tagline variants
                    with st.spinner("Optimizing tagline with Nemotron Reward..."):
                        try:
                            base_tagline = st.session_state.summary_data.get("tagline", "")
                            variants = generate_tagline_variants(base_tagline, openrouter_key)

                            score_result = score_taglines(
                                variants,
                                st.session_state.summary_data.get("elevator", ""),
                                openrouter_key
                            )

                            if score_result["success"]:
                                # Update tagline with best one
                                st.session_state.summary_data["tagline"] = score_result["best"]
                                st.success("✅ Tagline optimized!")
                            else:
                                st.warning("Tagline scoring skipped")
                        except Exception as e:
                            st.warning(f"Tagline optimization skipped: {e}")

                    # Step 3: Generate slide
                    with st.spinner("Creating slide..."):
                        slide_result = create_slide(
                            st.session_state.summary_data,
                            output_path="demo_slide.png"
                        )

                        if slide_result["success"]:
                            st.session_state.slide_path = slide_result["path"]
                            st.success("✅ Slide created!")
                        else:
                            st.error(f"Slide generation failed: {slide_result['error']}")

                    # Step 4: Generate demo script
                    with st.spinner("Writing demo script..."):
                        script_result = generate_demo_script(
                            st.session_state.summary_data,
                            openrouter_key
                        )

                        if script_result["success"]:
                            st.session_state.demo_script = script_result["segments"]
                            st.success("✅ Script generated!")
                        else:
                            st.warning("Script generation skipped")
                            st.session_state.demo_script = None

                    # Step 5: Generate voice narration
                    if elevenlabs_key and st.session_state.demo_script:
                        with st.spinner("Generating voice narration..."):
                            # Combine script segments
                            full_script = " ".join(st.session_state.demo_script)

                            voice_result = generate_voice_narration(
                                full_script,
                                output_path="demo_narration.mp3",
                                api_key=elevenlabs_key
                            )

                            if voice_result["success"]:
                                st.session_state.audio_path = voice_result["path"]
                                st.success("✅ Voice narration generated!")
                            else:
                                st.warning(f"Voice generation skipped: {voice_result['error']}")
                                st.session_state.audio_path = None
                    else:
                        st.info("💡 Add ElevenLabs API key to generate voice narration")

                    # Step 6: Initialize Q&A agent
                    with st.spinner("Initializing Q&A agent..."):
                        try:
                            st.session_state.qa_agent = create_qa_agent(
                                st.session_state.readme_text,
                                st.session_state.summary_data,
                                openrouter_key
                            )
                            st.success("✅ Q&A agent ready!")
                        except Exception as e:
                            st.warning(f"Q&A agent initialization skipped: {e}")
                            st.session_state.qa_agent = None

                    st.balloons()

        else:
            st.info("👆 First, load your project documentation using the input panel")

    # Display outputs
    st.divider()
    st.header("3️⃣ Your Demo Assets")

    if st.session_state.summary_data:
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Summary", "🖼️ Slide", "🎤 Narration", "💬 Q&A Agent"])

        with tab1:
            st.subheader("Project Summary")

            summary = st.session_state.summary_data

            st.markdown(f"### {summary.get('title', '')}")
            st.markdown(f"**{summary.get('tagline', '')}**")

            st.divider()

            st.markdown("#### 30-Second Elevator Pitch")
            st.info(summary.get('elevator', ''))

            st.markdown("#### Key Points")
            for bullet in summary.get('bullets', []):
                st.markdown(f"- {bullet}")

            # Show demo script if available
            if st.session_state.demo_script:
                with st.expander("📝 Full Demo Script (6 segments)"):
                    for i, segment in enumerate(st.session_state.demo_script, 1):
                        st.markdown(f"**Segment {i}:** {segment}")

            # Download summary as JSON
            st.download_button(
                "Download Summary (JSON)",
                data=json.dumps(summary, indent=2),
                file_name="demo_summary.json",
                mime="application/json"
            )

        with tab2:
            st.subheader("Presentation Slide")

            if st.session_state.slide_path:
                st.image(st.session_state.slide_path, use_container_width=True)

                # Download button
                with open(st.session_state.slide_path, "rb") as f:
                    st.download_button(
                        "Download Slide (PNG)",
                        data=f,
                        file_name="demo_slide.png",
                        mime="image/png"
                    )
            else:
                st.info("Slide will appear here after generation")

        with tab3:
            st.subheader("Voice Narration")

            if st.session_state.audio_path:
                st.audio(st.session_state.audio_path)

                # Download button
                with open(st.session_state.audio_path, "rb") as f:
                    st.download_button(
                        "Download Narration (MP3)",
                        data=f,
                        file_name="demo_narration.mp3",
                        mime="audio/mpeg"
                    )
            else:
                st.info("Voice narration will appear here after generation (requires ElevenLabs API key)")

        with tab4:
            st.subheader("Live Q&A Agent")

            if st.session_state.qa_agent:
                st.markdown("Ask questions about this project, and the AI agent will answer based on the documentation.")

                question = st.text_input(
                    "Your question:",
                    placeholder="e.g., What problem does this project solve?",
                    key="qa_question"
                )

                if st.button("Ask Question"):
                    if question:
                        with st.spinner("Thinking..."):
                            answer_result = st.session_state.qa_agent.answer_question(question)

                            if answer_result["success"]:
                                st.markdown("#### Answer:")
                                st.success(answer_result["answer"])
                            else:
                                st.error(f"Error: {answer_result['error']}")
                    else:
                        st.warning("Please enter a question")

                # Sample questions
                with st.expander("💡 Sample Questions"):
                    st.markdown("""
                    - What problem does this project solve?
                    - What makes this project innovative?
                    - How does this project work?
                    - What technologies are used?
                    - Who is this project for?
                    """)

            else:
                st.info("Q&A agent will be available after demo generation")

    else:
        st.info("Generate your demo to see the outputs here!")

    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>Built with ❤️ at Austin Tech Week 2025 | AITX x NVIDIA x W&B Hackathon</p>
        <p>Powered by NVIDIA Nemotron & ElevenLabs</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
