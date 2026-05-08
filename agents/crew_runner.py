import threading
import signal
import re
import time
import queue
import os

# Fix: signal only works in main thread — required for Streamlit
if threading.current_thread() is not threading.main_thread():
    signal.signal = lambda *args, **kwargs: None

from dotenv import load_dotenv
load_dotenv()

import streamlit as st
from crewai import Crew, Process, LLM
from agents.literature_agent import literature_agent
from agents.reference_agent import reference_finder_agent
from agents.validator_agent import reference_validator_agent
from agents.synthesis_agent import synthesis_agent
from agents.data_analyst_agent import data_analyst_agent
from agents.writer_agent import writer_agent
from agents.humanisation_agent import humanisation_agent
from tasks.literature_task import create_literature_task
from tasks.reference_tasks import create_reference_task, create_validation_task
from tasks.writing_tasks import create_synthesis_task, create_writing_task
from tasks.data_analysis_task import create_data_analysis_task
from tasks.humanisation_task import create_humanisation_task, create_burstiness_task
from tools.reference_vault import ReferenceVault
from tools.winston_ai_tool import check_ai_score, check_plagiarism
from utils.logger import get_logger, log_agent_start, log_agent_complete, log_separator, log_error

# Initialize logger
logger = get_logger("crew_runner")

# Shared queue for live agent logs
log_queue = queue.Queue()


def log(msg: str):
    """Add a timestamped log message to the queue and file logger."""
    timestamp = time.strftime("%H:%M:%S")
    formatted_msg = f"[{timestamp}] {msg}"
    log_queue.put(formatted_msg)
    logger.info(msg)


def extract_final_output(result) -> str:
    """
    Robustly extract text from CrewAI's CrewOutput object.
    Tries multiple attributes in order of reliability.
    """
    try:
        if hasattr(result, 'raw') and result.raw:
            return str(result.raw).strip()
        elif hasattr(result, 'output') and result.output:
            return str(result.output).strip()
        elif hasattr(result, 'tasks_output') and result.tasks_output:
            last = result.tasks_output[-1]
            if hasattr(last, 'raw') and last.raw:
                return str(last.raw).strip()
            return str(last).strip()
        else:
            return str(result).strip()
    except Exception as e:
        log(f"Result extraction warning: {e}")
        logger.warning(f"Result extraction warning: {e}")
        return str(result).strip()

def get_llm(agent_key: str, agent_models: dict, global_model: str) -> LLM:
    """
    Return an LLM instance for a given agent.
    Supports OpenAI (default) and Anthropic (Claude).
    """
    model = agent_models.get(agent_key, global_model)
    log(f"  {agent_key}: using {model}")
    logger.debug(f"LLM assignment: {agent_key} -> {model}")

    if model.startswith("anthropic/"):
        return LLM(
            model=model,
            api_key=os.getenv("ANTHROPIC_API_KEY", "")
        )

    # OpenAI default
    return LLM(model=model)



def run_quality_checks(paper_text: str) -> dict:
    """
    Run Winston AI checks (AI detection + plagiarism) on the final paper.
    Both are feature-flagged — silently skipped if WINSTON_API_KEY not configured.
    Results stored in st.session_state for the Health Dashboard UI.
    """
    logger.info("Starting quality checks...")
    log("Running Paper Quality & Integrity checks...")

    # AI Detection (Winston AI)
    log("AI Detection check - Winston AI...")
    ai_result = check_ai_score(paper_text)
    if ai_result["status"] == "pending":
        log("Winston AI: Not configured yet (add WINSTON_API_KEY to activate)")
    elif ai_result["status"] == "ok":
        log(f"Winston AI: {ai_result['score']}% AI score — {ai_result['label']}")
        logger.info(f"Winston AI Detection: {ai_result['score']}% AI ({ai_result['label']})")
    else:
        log(f"Winston AI: {ai_result['message']}")
        logger.warning(f"Winston AI error: {ai_result['message']}")

    # Plagiarism (Winston AI)
    log("Plagiarism check - Winston AI...")
    plagiarism_result = check_plagiarism(paper_text)
    if plagiarism_result["status"] == "pending":
        log("Winston AI Plagiarism: Not configured yet (add WINSTON_API_KEY to activate)")
    elif plagiarism_result["status"] == "ok":
        log(f"Winston AI Plagiarism: {plagiarism_result['score']}% similarity — {plagiarism_result['label']}")
        logger.info(f"Winston AI Plagiarism: {plagiarism_result['score']}% similarity ({plagiarism_result['label']})")
    else:
        log(f"Winston AI Plagiarism: {plagiarism_result['message']}")
        logger.warning(f"Winston AI Plagiarism error: {plagiarism_result['message']}")

    quality_results = {
        "ai_detection": ai_result,
        "plagiarism":   plagiarism_result
    }
    st.session_state["quality_results"] = quality_results
    logger.info("Quality checks completed")
    return quality_results


def run_crew(
    topic: str,
    sections: list,
    autonomy: int,
    model: str,
    agent_models: dict = None
) -> str:
    """
    Main crew orchestrator.
    """
    if agent_models is None:
        agent_models = {}

    log_separator(logger, f"CREW RUN STARTED: {topic[:50]}...")
    logger.info(f"Topic: {topic}")
    logger.info(f"Sections: {sections}")
    logger.info(f"Autonomy Level: {autonomy}")
    logger.info(f"Global Model: {model}")
    logger.info(f"Agent Model Overrides: {agent_models}")

    try:
        # Pull everything from session state
        word_content          = st.session_state.get("word_content", "")
        excel_content         = st.session_state.get("excel_content", "")
        style_profile         = st.session_state.get("style_profile", "")
        audience              = st.session_state.get("audience", "Academic Journal")
        audience_instructions = st.session_state.get("audience_instructions", "")
        paper_length          = st.session_state.get("paper_length", "Medium (5-8 pages)")
        has_data              = bool(excel_content)

        logger.debug(f"Session state loaded - word_content: {len(word_content)} chars, excel_content: {len(excel_content)} chars")

        if style_profile:
            log("Style profile loaded - mimicking reference paper")
            logger.info("Style profile loaded from reference paper")
        if word_content:
            log("Word content loaded - will be incorporated")
            logger.info(f"Word content loaded: {len(word_content)} characters")
        if excel_content:
            log("Excel data loaded - Data Analyst agent will process it")
            logger.info(f"Excel content loaded: {len(excel_content)} characters")
        log(f"Audience: {audience}")
        log(f"Length:   {paper_length}")

        # ── STEP 1: Assign per-agent LLMs ─────────────────────────────────────
        log("Assigning models to agents...")
        logger.info("Step 1: Assigning LLMs to agents")
        literature_agent.llm          = get_llm("literature",       agent_models, model)
        reference_finder_agent.llm    = get_llm("reference_finder", agent_models, model)
        reference_validator_agent.llm = get_llm("validator",        agent_models, model)
        data_analyst_agent.llm        = get_llm("data_analyst",     agent_models, model)
        synthesis_agent.llm           = get_llm("synthesizer",      agent_models, model)
        writer_agent.llm              = get_llm("writer",           agent_models, model)
        # Humanisation always uses Claude when available — cross-model rewriting
        # breaks AI detection patterns far better than same-model humanisation.
        anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")
        if anthropic_key and "humanisation" not in agent_models:
            humanisation_agent.llm = LLM(
                model="anthropic/claude-sonnet-4-5",
                api_key=anthropic_key
            )
            log("  humanisation: using anthropic/claude-sonnet-4-5 (cross-model)")
        else:
            humanisation_agent.llm = get_llm("humanisation", agent_models, model)

        # ── STEP 2: Build verified reference pool ─────────────────────────────
        log("Building verified reference pool - zero hallucination mode...")
        logger.info("Step 2: Building verified reference pool")
        log("Validating every reference via CrossRef - takes 2-3 minutes...")

        vault = ReferenceVault()
        vault.build_pool(topic)

        summary = vault.get_summary()
        log(f"Reference pool complete: {summary['rate']} references validated")
        log(f"Rejected (unverifiable): {summary['rejected']}")
        logger.info(f"Reference pool: {summary['validated']} validated, {summary['rejected']} rejected ({summary['rate']})")

        if summary["validated"] == 0:
            log("No validated references found - writer will use general knowledge")
            logger.warning("No validated references found")
            verified_refs_text = "No pre-validated references available."
            apa_refs = ""
        else:
            verified_refs_text = vault.format_for_agent()
            apa_refs           = vault.format_apa()
            st.session_state["references"] = apa_refs
            log(f"{summary['validated']} verified references ready for writer")

        # ── STEP 3: Create core tasks ──────────────────────────────────────────
        logger.info("Step 3: Creating core tasks")
        
        log("Literature Discovery Agent - Starting")
        log_agent_start(logger, "Literature Discovery", f"Topic: {topic}")
        literature_task = create_literature_task(topic)

        log("Reference Finder Agent - Starting")
        log_agent_start(logger, "Reference Finder", f"Topic: {topic}")
        reference_task = create_reference_task(topic)

        log("Reference Validator Agent - Starting")
        log_agent_start(logger, "Reference Validator", "Validating found references")
        validation_task = create_validation_task(topic)
        validation_task.context = [reference_task]

        log("Synthesis Agent - Starting")
        log_agent_start(logger, "Synthesis Agent", f"Sections: {sections}")
        synthesis_task = create_synthesis_task(topic, sections)
        synthesis_task.context = [literature_task, validation_task]

        # ── STEP 4: Data Analyst task (only if Excel uploaded) ────────────────
        agents_list = [
            literature_agent,
            reference_finder_agent,
            reference_validator_agent,
            synthesis_agent,
        ]
        tasks_list = [
            literature_task,
            reference_task,
            validation_task,
            synthesis_task,
        ]

        if has_data:
            log("Data Analyst Agent - Starting")
            log_agent_start(logger, "Data Analyst", "Processing Excel data")
            data_task = create_data_analysis_task(topic, excel_content)
            data_task.context = [synthesis_task]
            agents_list.append(data_analyst_agent)
            tasks_list.append(data_task)
        else:
            data_task = None
            logger.debug("No Excel data - skipping Data Analyst agent")

        # ── STEP 5: Paper Writer task ──────────────────────────────────────────
        log("Paper Writer Agent - Starting")
        log_agent_start(logger, "Paper Writer", f"Writing {len(sections)} sections")
        writing_task = create_writing_task(
            topic=topic,
            sections=sections,
            style_profile=style_profile,
            audience_instructions=audience_instructions,
            audience=audience,
            paper_length=paper_length,
            has_data=has_data
        )

        writing_task.context = [synthesis_task, validation_task, literature_task]
        if data_task:
            writing_task.context.append(data_task)

        agents_list.append(writer_agent)
        tasks_list.append(writing_task)

        # ── STEP 6: Inject verified reference instructions ────────────────────
        logger.info("Step 6: Injecting verified references into writing task")
        zero_hallucination_instruction = f"""

Reference Instructions:
Please use only the references listed below when citing sources in this paper.
Copy all author names, titles, years, and DOIs exactly as they appear.
The References section should contain only entries from this list.

Verified Reference Pool:
{verified_refs_text}
"""
        writing_task.description += zero_hallucination_instruction

        # ── STEP 7: Inject word content ───────────────────────────────────────
        if word_content:
            logger.info("Step 7: Injecting word content into writing task")
            trimmed_word = word_content[:4000] if len(word_content) > 4000 else word_content
            writing_task.description += (
                "\n\nThe following content has been provided by the research team "
                "and should be incorporated into the paper where relevant.\n\n"
                f"Research Team Content:\n{trimmed_word}\n\n"
            )
            log("Research team content injected into writer")

        # ── STEP 8: Apply autonomy level ──────────────────────────────────────
        logger.info(f"Step 8: Applying autonomy level {autonomy}")
        if autonomy == 1:
            log("Autonomy: Suggest Only")
            writing_task.description += "\nPlease provide a detailed outline only. Do not write full sections."
        elif autonomy == 2:
            log("Autonomy: Draft + Review")
            writing_task.description += "\nWrite a first draft suitable for review and editing."
        elif autonomy == 3:
            log("Autonomy: Auto Write and Cite")
        elif autonomy == 4:
            log("Autonomy: Fully Autonomous")
            writing_task.description += "\nWrite the most complete, publication-ready version possible."

        log(f"Writing sections: {', '.join(sections)}")
        log(f"Pipeline: {len(agents_list)} agents, {len(tasks_list)} tasks")
        logger.info(f"Pipeline configured: {len(agents_list)} agents, {len(tasks_list)} tasks")
        log("Assembling crew...")

        # ── STEP 9: Build and run crew (Agents 1-6) ───────────────────────────
        logger.info("Step 9: Building and running crew")
        crew = Crew(
            agents=agents_list,
            tasks=tasks_list,
            process=Process.sequential,
            verbose=True
        )

        log("Crew running - please wait 3-5 minutes...")
        logger.info("Crew kickoff started...")
        start_time = time.time()
        result = crew.kickoff()
        elapsed = time.time() - start_time
        logger.info(f"Crew kickoff completed in {elapsed:.1f} seconds")
        log("Agents 1-6 completed!")
        log_agent_complete(logger, "Main Crew (Agents 1-6)", True)

        # ── STEP 10: Extract output ────────────────────────────────────────────
        logger.info("Step 10: Extracting output")
        final_output = extract_final_output(result)
        log(f"Output extracted: {len(final_output)} characters")
        logger.info(f"Output extracted: {len(final_output)} characters, {len(final_output.split())} words")

        if not final_output:
            log("Warning: empty output received from crew")
            logger.error("Empty output received from crew")
            return "Error: No output was generated. Please try again."

        # ── STEP 11: Clean markdown wrappers ──────────────────────────────────
        logger.debug("Step 11: Cleaning markdown wrappers")
        if final_output.startswith("```markdown"):
            final_output = final_output[len("```markdown"):].strip()
        elif final_output.startswith("```"):
            final_output = final_output[3:].strip()
        if final_output.endswith("```"):
            final_output = final_output[:-3].strip()

        # ── STEP 12: Strip writer-generated references (may be hallucinated) ──
        logger.debug("Step 12: Stripping potentially hallucinated references")
        final_output = re.sub(
            r'\n#{1,3}\s*(REFERENCES|References|references)\s*\n.*$',
            '',
            final_output,
            flags=re.DOTALL
        )
        
        # ── STEP 13: Append only CrossRef-validated references ────────────────
        if apa_refs:
            logger.info("Step 13: Appending verified references")
            clean_refs = apa_refs.strip()
            clean_refs = re.sub(r'REFERENCES\s*={3,}', '', clean_refs).strip()
            clean_refs = re.sub(r'={3,}', '', clean_refs).strip()

            final_output += f"\n\n---\n\n## References\n\n{clean_refs}"
            log("Verified references appended to paper")

        # ── STEP 14: Agent 7 — Humanisation ───────────────────────────────────
        log("Humanisation Agent - Starting (Agent 7)...")
        log_agent_start(logger, "Humanisation Agent", "Making paper more human-like")
        try:
            MAX_HUMANISATION_WORDS = 6000
            words = final_output.split()
            if len(words) > MAX_HUMANISATION_WORDS:
                log(f"Paper is {len(words)} words — truncating to {MAX_HUMANISATION_WORDS} for humanisation")
                logger.info(f"Truncating paper from {len(words)} to {MAX_HUMANISATION_WORDS} words for humanisation")
                truncated_input = " ".join(words[:MAX_HUMANISATION_WORDS])
                is_truncated = True
            else:
                truncated_input = final_output
                is_truncated = False

            humanisation_task = create_humanisation_task(truncated_input, audience)
            humanisation_crew = Crew(
                agents=[humanisation_agent],
                tasks=[humanisation_task],
                process=Process.sequential,
                verbose=True
            )
            
            h_start = time.time()
            h_result = humanisation_crew.kickoff()
            h_elapsed = time.time() - h_start
            logger.info(f"Humanisation completed in {h_elapsed:.1f} seconds")
            
            humanised_output = extract_final_output(h_result)

            if humanised_output and len(humanised_output.split()) > 300:
                if is_truncated:
                    humanised_words   = humanised_output.split()
                    remaining_tail    = " ".join(words[MAX_HUMANISATION_WORDS:])
                    final_output      = humanised_output + "\n\n" + remaining_tail
                    log(f"Humanisation pass 1 complete (truncated mode): {len(final_output.split())} words total")
                else:
                    final_output = humanised_output
                    log(f"Humanisation pass 1 complete: {len(final_output.split())} words")
                log_agent_complete(logger, "Humanisation Agent", True)

                # ── Pass 2: Burstiness boost ──────────────────────────────────
                log("Humanisation pass 2 — burstiness boost (Agent 7b)...")
                try:
                    burst_words = final_output.split()
                    burst_input = " ".join(burst_words[:MAX_HUMANISATION_WORDS])
                    burstiness_task = create_burstiness_task(burst_input)
                    burst_crew = Crew(
                        agents=[humanisation_agent],
                        tasks=[burstiness_task],
                        process=Process.sequential,
                        verbose=True
                    )
                    b_result = burst_crew.kickoff()
                    burst_output = extract_final_output(b_result)
                    if burst_output and len(burst_output.split()) > 300:
                        if len(burst_words) > MAX_HUMANISATION_WORDS:
                            tail = " ".join(burst_words[MAX_HUMANISATION_WORDS:])
                            final_output = burst_output + "\n\n" + tail
                        else:
                            final_output = burst_output
                        log(f"Humanisation pass 2 complete: {len(final_output.split())} words")
                    else:
                        log("Pass 2 returned short output — keeping pass 1 result")
                except Exception as e:
                    log(f"Humanisation pass 2 warning: {e} — keeping pass 1 result")
                    log_error(logger, e, "Humanisation pass 2")
            else:
                log("Humanisation returned short/empty output — keeping original paper")
                logger.warning("Humanisation returned short/empty output")
                log_agent_complete(logger, "Humanisation Agent", False)

        except Exception as e:
            log(f"Humanisation Agent warning: {e} — keeping original paper")
            log_error(logger, e, "Humanisation Agent")
            log_agent_complete(logger, "Humanisation Agent", False)

        # ── STEP 14b: Re-anchor verified references after humanisation ───────
        # The humanisation LLM frequently drops the References section.
        # Strip whatever reference block remains, then re-append the vault's
        # CrossRef-validated APA list so the count is always accurate.
        if apa_refs:
            final_output = re.sub(
                r'\n+(?:---\n+)?#{1,3}\s*[Rr]eferences\s*\n.*$',
                '',
                final_output,
                flags=re.DOTALL
            )
            clean_refs_final = re.sub(r'REFERENCES\s*={3,}', '', apa_refs.strip()).strip()
            clean_refs_final = re.sub(r'={3,}', '', clean_refs_final).strip()
            final_output += f"\n\n---\n\n## References\n\n{clean_refs_final}"
            st.session_state["references"] = clean_refs_final
            log(f"Verified references re-anchored: {len(vault.validated)} references")
            logger.info(f"Re-anchored {len(vault.validated)} verified references after humanisation")

        # ── STEP 15: Quality & Integrity checks (feature-flagged) ─────────────
        logger.info("Step 15: Running quality checks")
        run_quality_checks(final_output)

        total_words = len(final_output.split())
        log(f"Final paper ready: {total_words} words")
        logger.info(f"CREW RUN COMPLETED: {total_words} words, {len(final_output)} characters")
        log_separator(logger, "CREW RUN COMPLETED SUCCESSFULLY")
        
        return final_output

    except Exception as e:
        log(f"Error: {str(e)}")
        log_error(logger, e, "run_crew")
        log_separator(logger, "CREW RUN FAILED")
        return f"Error during crew execution: {str(e)}"
