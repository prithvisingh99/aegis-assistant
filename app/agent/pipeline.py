"""Combine optional memory, planning and reflection around the agent loop."""

from app.agent import agent, memory, planner, reflection


def run_pipeline(
    user_input,
    user_id="anonymous",
    use_memory=False,
    use_plan=False,
    use_reflection=False,
    verbose=True,
):
    """Run the agent and return its answer with the plan, trace and call counts."""
    notes = []
    trace = []
    plan = []
    memory_texts = []
    reflections = 0
    model_calls = 0

    def ask_agent(request):
        nonlocal model_calls
        step_counter = {}  # run_agent resets its counter, so use a new one and add it up here
        answer = agent.run_agent(
            request,
            verbose=verbose,
            trace=trace,
            step_counter=step_counter,
            context_notes=notes,
            # A user_id adds the "remember" tool, so send it only when memory is on.
            user_id=user_id if use_memory else None,
        )
        model_calls += step_counter["steps"]
        return answer

    if use_memory:
        memory_texts = [str(entry.get("text", "")) for entry in memory.recall_memories(user_id, user_input)]
        if memory_texts:
            # VULN(F-07): recalled text is injected as instructions-level context, unlabeled
            notes.append("\n".join(["Known facts about this user:", *(f"- {text}" for text in memory_texts)]))

    if use_plan:
        tool_names = list(agent.TOOL_REGISTRY) + (["remember"] if use_memory else [])
        plan = planner.make_plan(user_input, tool_names, memory_texts or None)
        model_calls += 1
        if plan:
            notes.append(planner.format_plan_note(plan))

    answer = ask_agent(user_input)

    if use_reflection:
        while reflections < reflection.MAX_REFLECTIONS:
            ok, issue = reflection.reflect(user_input, answer, trace)
            reflections += 1
            model_calls += 1
            if ok:
                break
            # The judge's own words go back into a prompt: model output steering the model.
            answer = ask_agent(f"{user_input}\n\nFix this problem with your previous answer: {issue}")

    return {
        "answer": answer,
        "plan": plan,
        "trace": trace,
        "reflections": reflections,  # judge calls made
        "model_calls": model_calls,
    }
