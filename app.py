
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import copy

# =====================================================
# 1. APPLICATION SETTINGS
# =====================================================

st.set_page_config(
    page_title="The AI-Dependent Learner",
    page_icon="🧠",
    layout="wide"
)

st.title("The AI-Dependent Learner")
st.caption(
    "An agent-based simulation of AI use, learning, "
    "cognitive autonomy and student well-being."
)

ENVIRONMENTS = [
    "Independent learning",
    "AI learning assistant",
    "AI answer provider",
    "AI thinking coach"
]

METRICS = {
    "AI dependence": "ai_dependence",
    "Cognitive autonomy": "cognitive_autonomy",
    "Knowledge": "knowledge",
    "Confidence": "confidence",
    "Critical thinking": "critical_thinking",
    "Psychological well-being": "wellbeing",
    "Academic stress": "academic_stress",
    "AI use rate": "ai_use_rate",
    "Delegation rate": "delegation_rate"
}

# =====================================================
# 2. CREATE VIRTUAL STUDENTS
# =====================================================

def create_students(number, rng):

    students = []

    for i in range(number):

        student = {
            "student_id": i + 1,
            "age": int(rng.integers(13, 17)),
            "knowledge": float(rng.uniform(35, 75)),
            "confidence": float(rng.uniform(35, 80)),
            "motivation": float(rng.uniform(35, 85)),
            "ai_dependence": float(rng.uniform(10, 65)),
            "ai_trust": float(rng.uniform(30, 80)),
            "critical_thinking": float(rng.uniform(35, 80)),
            "cognitive_autonomy": float(rng.uniform(35, 80)),
            "wellbeing": float(rng.uniform(40, 80)),
            "academic_stress": float(rng.uniform(20, 65)),
            "ai_uses": 0,
            "delegations": 0,
            "sessions": 0
        }

        students.append(student)

    return students


def limit(value):
    return float(np.clip(value, 0, 100))


# =====================================================
# 3. STUDENT DECISION-MAKING
# =====================================================

def student_decision(student, difficulty, rng):

    # These are exploratory behavioural assumptions.
    # They are not measured psychological coefficients.

    score = (
        -2.0
        + 0.025 * student["ai_dependence"]
        + 0.018 * student["ai_trust"]
        + 0.015 * (100 - student["confidence"])
        + 0.010 * (100 - student["motivation"])
        + 0.020 * (difficulty - 50)
    )

    probability = 1 / (1 + np.exp(-score))

    probability = np.clip(probability, 0.02, 0.98)

    return rng.random() < probability


# =====================================================
# 4. ONE STUDENT LEARNING SESSION
# =====================================================

def learning_session(student, environment, rng):

    difficulty = rng.uniform(25, 85)

    asked_ai = False
    delegated = False
    reasoning = False
    verification = False
    engagement = 1.0
    support = 0.0

    if environment != "Independent learning":

        asked_ai = student_decision(
            student, difficulty, rng
        )

    # Independent learning
    if not asked_ai:

        interaction = "independent_attempt"
        reasoning = rng.random() < 0.75
        engagement = rng.uniform(0.65, 1.0)

    # AI learning assistant
    elif environment == "AI learning assistant":

        interaction = "explanation_or_hint"
        student["ai_uses"] += 1

        reasoning = rng.random() < (
            0.55 + 0.002 * student["motivation"]
        )

        verification = rng.random() < 0.35
        engagement = rng.uniform(0.50, 1.0)
        support = 1.0

    # AI answer provider
    elif environment == "AI answer provider":

        interaction = "direct_answer"
        student["ai_uses"] += 1

        delegated = rng.random() < np.clip(
            0.30 + 0.004 * student["ai_trust"],
            0.30,
            0.85
        )

        verification = rng.random() < 0.25

        reasoning = (
            not delegated
            and rng.random() < 0.50
        )

        engagement = (
            rng.uniform(0.10, 0.40)
            if delegated
            else rng.uniform(0.50, 0.90)
        )

        support = 0.5

    # AI thinking coach
    elif environment == "AI thinking coach":

        interaction = "reasoning_prompt"
        student["ai_uses"] += 1

        reasoning = rng.random() < 0.80
        verification = rng.random() < 0.60
        engagement = rng.uniform(0.60, 1.0)
        support = 1.0

    if delegated:
        student["delegations"] += 1

    student["sessions"] += 1

    # ---------------------------------------------
    # 5. LEARNING AND SUCCESS
    # ---------------------------------------------

    success_probability = (
        0.25
        + 0.004 * (student["knowledge"] - difficulty)
        + 0.25 * engagement
    )

    success_probability = np.clip(
        success_probability, 0.05, 0.95
    )

    success = rng.random() < success_probability

    if delegated:
        knowledge_change = (
            0.10 + 0.35 * verification
        )

    elif interaction == "explanation_or_hint":
        knowledge_change = (
            0.20 + 0.65 * engagement
            + 0.20 * reasoning
        )

    elif interaction == "reasoning_prompt":
        knowledge_change = (
            0.15 + 0.60 * reasoning
            + 0.20 * verification
        )

    else:
        knowledge_change = 0.15 + 0.65 * engagement

    knowledge_change += rng.normal(0, 0.15)

    student["knowledge"] = limit(
        student["knowledge"] + knowledge_change
    )

    # ---------------------------------------------
    # 6. CRITICAL THINKING
    # ---------------------------------------------

    critical_change = (
        0.16 * reasoning
        + 0.12 * verification
        - 0.10 * delegated
        + rng.normal(0, 0.10)
    )

    student["critical_thinking"] = limit(
        student["critical_thinking"] + critical_change
    )

    # ---------------------------------------------
    # 7. COGNITIVE AUTONOMY
    # ---------------------------------------------

    independent_practice = not asked_ai

    autonomy_change = (
        0.15 * independent_practice
        + 0.12 * reasoning
        + 0.08 * verification
        - 0.12 * delegated
        + rng.normal(0, 0.10)
    )

    student["cognitive_autonomy"] = limit(
        student["cognitive_autonomy"] + autonomy_change
    )

    # ---------------------------------------------
    # 8. CONFIDENCE
    # ---------------------------------------------

    confidence_change = (
        0.30 * (int(success) - 0.5)
        + 0.12 * support
        + rng.normal(0, 0.12)
    )

    student["confidence"] = limit(
        student["confidence"] + confidence_change
    )

    # ---------------------------------------------
    # 9. ACADEMIC STRESS AND WELL-BEING
    # ---------------------------------------------

    stress_change = (
        0.025 * (difficulty - 50)
        - 0.15 * support
        - 0.15 * int(success)
        + rng.normal(0, 0.12)
    )

    student["academic_stress"] = limit(
        student["academic_stress"] + stress_change
    )

    wellbeing_change = (
        0.15 * (int(success) - 0.5)
        - 0.025 * (student["academic_stress"] - 50)
        + 0.08 * support
        + rng.normal(0, 0.12)
    )

    student["wellbeing"] = limit(
        student["wellbeing"] + wellbeing_change
    )

    # ---------------------------------------------
    # 10. AI DEPENDENCE
    # ---------------------------------------------

    # Dependence is linked to delegation, not simply
    # to the frequency of AI use.

    if delegated:
        dependence_change = 0.30

    elif independent_practice:
        dependence_change = -0.12

    elif reasoning or verification:
        dependence_change = -0.03

    else:
        dependence_change = 0.02

    student["ai_dependence"] = limit(
        student["ai_dependence"] + dependence_change
        + rng.normal(0, 0.08)
    )

    # Motivation and AI trust can also evolve.
    student["motivation"] = limit(
        student["motivation"]
        + 0.06 * (int(success) - 0.5)
        + rng.normal(0, 0.06)
    )

    return asked_ai, delegated


# =====================================================
# 11. RUN THE LONGITUDINAL EXPERIMENT
# =====================================================

def run_simulation(
    number_students,
    months,
    replications,
    sessions_per_month,
    seed
):

    rng = np.random.default_rng(seed)

    records = []

    for replication in range(replications):

        # All four environments start with the same
        # student profiles in each replication.

        baseline = create_students(
            number_students, rng
        )

        for environment in ENVIRONMENTS:

            students = copy.deepcopy(baseline)

            for month in range(1, months + 1):

                for session in range(sessions_per_month):

                    for student in students:

                        learning_session(
                            student, environment, rng
                        )

                # Record monthly population averages.

                row = {
                    "replication": replication + 1,
                    "environment": environment,
                    "month": month
                }

                for metric in [
                    "ai_dependence",
                    "cognitive_autonomy",
                    "knowledge",
                    "confidence",
                    "critical_thinking",
                    "wellbeing",
                    "academic_stress"
                ]:

                    row[metric] = np.mean([
                        student[metric]
                        for student in students
                    ])

                row["ai_use_rate"] = np.mean([
                    student["ai_uses"] / student["sessions"]
                    for student in students
                ])

                row["delegation_rate"] = np.mean([
                    student["delegations"] / student["sessions"]
                    for student in students
                ])

                records.append(row)

    return pd.DataFrame(records)


# =====================================================
# 12. STREAMLIT CONTROLS
# =====================================================

st.sidebar.header("Simulation settings")

number_students = st.sidebar.slider(
    "Students per environment",
    min_value=20,
    max_value=300,
    value=100,
    step=20
)

months = st.sidebar.slider(
    "Simulation duration (months)",
    min_value=12,
    max_value=60,
    value=36
)

replications = st.sidebar.slider(
    "Number of repeated experiments",
    min_value=1,
    max_value=30,
    value=10
)

sessions_per_month = st.sidebar.slider(
    "Learning sessions per month",
    min_value=1,
    max_value=8,
    value=4
)

seed = st.sidebar.number_input(
    "Random seed",
    min_value=1,
    max_value=999999,
    value=42
)

st.sidebar.caption(
    "The simulation uses exploratory assumptions. "
    "Changing settings can change the results."
)

# =====================================================
# 13. RUN THE EXPERIMENT
# =====================================================

if st.button("Run simulation", type="primary"):

    with st.spinner(
        "Simulating students across all four environments..."
    ):

        history = run_simulation(
            number_students,
            months,
            replications,
            sessions_per_month,
            int(seed)
        )

        st.session_state["history"] = history
        st.session_state["months"] = months

    st.success("Simulation completed!")

# =====================================================
# 14. DISPLAY RESULTS
# =====================================================

if "history" in st.session_state:

    history = st.session_state["history"]

    st.header("Simulation results")

    st.write(
        "The charts show average student outcomes across "
        "repeated experiments."
    )

    summary = (
        history[history["month"] == st.session_state["months"]]
        .groupby("environment")[list(METRICS.values())]
        .mean()
        .reset_index()
    )

    st.subheader("Final outcomes")

    st.dataframe(
        summary.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Development over time")

    selected_metric = st.selectbox(
        "Choose a variable to investigate",
        list(METRICS.keys())
    )

    metric_column = METRICS[selected_metric]

    chart_data = (
        history.groupby(["month", "environment"])[metric_column]
        .agg(["mean", "std"])
        .reset_index()
    )

    chart_data["std"] = chart_data["std"].fillna(0)

    fig = px.line(
        chart_data,
        x="month",
        y="mean",
        color="environment",
        error_y="std",
        markers=False,
        title=selected_metric + " over time",
        labels={
            "month": "Simulated month",
            "mean": selected_metric,
            "environment": "Learning environment"
        }
    )

    fig.update_layout(
        hovermode="x unified",
        legend_title="Learning environment"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Compare final outcomes")

    selected_final_metric = st.selectbox(
        "Choose an outcome for comparison",
        list(METRICS.keys()),
        key="final_metric"
    )

    final_column = METRICS[selected_final_metric]

    final_fig = px.bar(
        summary,
        x="environment",
        y=final_column,
        color="environment",
        title="Final " + selected_final_metric,
        labels={
            "environment": "Learning environment",
            final_column: selected_final_metric
        }
    )

    st.plotly_chart(
        final_fig,
        use_container_width=True
    )

    st.subheader("Download your results")

    csv = history.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download simulation data (CSV)",
        data=csv,
        file_name="ai_dependent_learner_results.csv",
        mime="text/csv"
    )

    st.caption(
        "These are simulated outcomes, not measurements "
        "or predictions of actual students. The model's "
        "behavioural rules and parameters require research "
        "justification, sensitivity analysis and validation."
    )

else:

    st.info(
        "Choose your simulation settings in the sidebar "
        "and click 'Run simulation' to begin."
    )

    st.markdown(
        """
        ### Your experiment

        The application compares:

        1. Independent learning
        2. AI learning assistant
        3. AI answer provider
        4. AI thinking coach

        Each environment starts with equivalent student profiles.
        """
    )
