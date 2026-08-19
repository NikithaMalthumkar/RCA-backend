from app.services.monitor_service import MonitorService


monitor = MonitorService()


def collector_node(state):

    evidence = monitor.get_logs(
        resource_type=state["resource"],
        resource_name=state["resource_name"],
        resource_group=state["resource_group"],
        subscription_id=state["subscription"],
        region=state["region"],
        time_window=state.get("time_window"),
    )

    state["collected_evidence"] = evidence

    return state